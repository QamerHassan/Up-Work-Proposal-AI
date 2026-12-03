"""
Unit and integration tests for the Upwork Profile Importer.
Validates URL formatting, HTML parsing, anti-bot detection, text fallback parsing,
anti-fabrication guarantees, database persistence, and prompt injection.
"""
import pytest
import json
from unittest.mock import patch, MagicMock
import urllib.error

from modules.upwork_importer import UpworkProfileImporter
from modules.profile_manager import ProfileManager
from database.db_manager import DatabaseManager


# ==============================================================================
# 1. URL VALIDATION TESTS
# ==============================================================================

class TestUpworkUrlValidation:
    """Tests for UpworkProfileImporter.validate_url."""

    def test_valid_urls(self):
        valid_urls = [
            "https://www.upwork.com/freelancers/~0123456789abcdef",
            "http://www.upwork.com/freelancers/~0123456789abcdef",
            "https://upwork.com/freelancers/~01a2b3c4d5",
            "https://www.upwork.com/fl/janesmith",
            "https://www.upwork.com/o/profiles/users/~01987654321",
            "www.upwork.com/freelancers/~0123456789abcdef",
            "upwork.com/fl/janesmith-dev",
        ]
        for url in valid_urls:
            is_valid, msg = UpworkProfileImporter.validate_url(url)
            assert is_valid is True, f"Expected {url} to be valid, got error: {msg}"
            assert msg == ""

    def test_empty_or_none_url(self):
        for empty in ["", None, "   "]:
            is_valid, msg = UpworkProfileImporter.validate_url(empty)
            assert is_valid is False
            assert "empty" in msg.lower()

    def test_non_upwork_domain(self):
        invalid_domains = [
            "https://www.linkedin.com/in/janesmith",
            "https://github.com/janesmith",
            "https://fiverr.com/janesmith",
            "https://example.com/freelancers/~0123",
        ]
        for url in invalid_domains:
            is_valid, msg = UpworkProfileImporter.validate_url(url)
            assert is_valid is False
            assert "not upwork" in msg.lower()

    def test_invalid_path(self):
        invalid_paths = [
            "https://www.upwork.com/jobs/some-job_~012345",
            "https://www.upwork.com/search/freelancers/?q=python",
            "https://www.upwork.com/about",
            "https://www.upwork.com/ab/find-work/",
        ]
        for url in invalid_paths:
            is_valid, msg = UpworkProfileImporter.validate_url(url)
            assert is_valid is False
            assert "freelancer profile" in msg.lower()


# ==============================================================================
# 2. HTML EXTRACTION & PARSING TESTS
# ==============================================================================

class TestUpworkHtmlParsing:
    """Tests for UpworkProfileImporter.parse_profile_html."""

    def test_parse_json_ld_person(self):
        sample_html = """
        <!DOCTYPE html>
        <html>
        <head>
            <script type="application/ld+json">
            {
                "@context": "https://schema.org",
                "@type": "Person",
                "name": "Jane Smith",
                "jobTitle": "Lead Python & Cloud Architect",
                "description": "Full stack Python engineer with 7+ years developing scalable SaaS backends and APIs.",
                "knowsAbout": ["Python", "FastAPI", "Docker", "PostgreSQL", "AWS"]
            }
            </script>
        </head>
        <body>
            <div class="rate">$75.00/hr</div>
            <div class="rating">5.0 of 5 stars</div>
            <div>Top Rated Plus</div>
            <div>100% Job Success</div>
            <a href="https://github.com/janesmith">GitHub</a>
        </body>
        </html>
        """
        parsed = UpworkProfileImporter.parse_profile_html(
            sample_html, source_url="https://www.upwork.com/freelancers/~0123"
        )
        assert parsed["name"] == "Jane Smith"
        assert parsed["title"] == "Lead Python & Cloud Architect"
        assert "Full stack Python engineer" in parsed["overview"]
        assert "FastAPI" in parsed["skills"]
        assert "PostgreSQL" in parsed["skills"]
        assert parsed["hourly_rate"] == "$75.00/hr"
        assert "Top Rated" in parsed["verified_achievements"]
        assert "100% Job Success" in parsed["verified_achievements"]
        assert "https://github.com/janesmith" in parsed["portfolio_links"]
        assert parsed["upwork_profile_url"] == "https://www.upwork.com/freelancers/~0123"

    def test_parse_opengraph_fallback(self):
        sample_html = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta property="og:title" content="Alex Rivera - Senior React & TypeScript Developer - Upwork" />
            <meta property="og:description" content="Front-end specialist with expertise in Next.js, Redux, and TailwindCSS." />
        </head>
        <body>
            <h1>Alex Rivera</h1>
            <span class="skill">React</span>
            <span class="skill">TypeScript</span>
            <span class="skill">Next.js</span>
            <div>$60/hr</div>
        </body>
        </html>
        """
        parsed = UpworkProfileImporter.parse_profile_html(sample_html)
        assert parsed["name"] == "Alex Rivera"
        assert "React" in parsed["title"] or "TypeScript" in parsed["title"]
        assert "Front-end specialist" in parsed["overview"]
        assert "React" in parsed["skills"]
        assert "TypeScript" in parsed["skills"]
        assert parsed["hourly_rate"] == "$60/hr"

    def test_never_invents_missing_fields(self):
        minimal_html = "<html><body><h1>John Doe</h1></body></html>"
        parsed = UpworkProfileImporter.parse_profile_html(minimal_html)
        assert parsed["name"] == "John Doe"
        # Missing fields must remain empty strings or 0.0 - strictly never invented
        assert parsed["hourly_rate"] == ""
        assert parsed["skills"] == ""
        assert parsed["portfolio_links"] == ""
        assert parsed["certifications"] == ""
        assert parsed["verified_achievements"] == ""
        assert parsed["work_experience"] == ""
        assert parsed["previous_projects"] == ""
        assert parsed["years_experience"] == 0.0


# ==============================================================================
# 3. ANTI-BOT & ACCESS RESTRICTION DETECTION TESTS
# ==============================================================================

class TestUpworkBotDetection:
    """Tests that automated bot challenges and login walls are detected gracefully."""

    @patch("urllib.request.urlopen")
    def test_cloudflare_challenge_detected(self, mock_urlopen):
        mock_response = MagicMock()
        mock_response.geturl.return_value = "https://www.upwork.com/freelancers/~0123"
        mock_response.getcode.return_value = 200
        mock_response.read.return_value = b"""
        <html>
            <head><title>Just a moment...</title></head>
            <body>
                <div class="cf-chl-widget">Attention Required! | Cloudflare</div>
            </body>
        </html>
        """
        mock_urlopen.return_value.__enter__.return_value = mock_response

        res = UpworkProfileImporter.fetch_profile_url("https://www.upwork.com/freelancers/~0123")
        assert res["success"] is False
        assert res["status"] == "bot_protection"
        assert "Cloudflare challenge" in res["error_message"]
        assert res["profile_data"] is None

    @patch("urllib.request.urlopen")
    def test_redirect_to_login_detected(self, mock_urlopen):
        mock_response = MagicMock()
        mock_response.geturl.return_value = "https://www.upwork.com/ab/account-security/login"
        mock_response.getcode.return_value = 200
        mock_urlopen.return_value.__enter__.return_value = mock_response

        res = UpworkProfileImporter.fetch_profile_url("https://www.upwork.com/freelancers/~0123")
        assert res["success"] is False
        assert res["status"] == "login_required"
        assert "login wall" in res["error_message"].lower() or "requires" in res["error_message"].lower()

    @patch("urllib.request.urlopen")
    def test_http_403_forbidden_handled(self, mock_urlopen):
        err = urllib.error.HTTPError(
            url="https://www.upwork.com/freelancers/~0123",
            code=403,
            msg="Forbidden",
            hdrs={},
            fp=None
        )
        mock_urlopen.side_effect = err

        res = UpworkProfileImporter.fetch_profile_url("https://www.upwork.com/freelancers/~0123")
        assert res["success"] is False
        assert res["status"] == "access_restricted"
        assert "403" in res["error_message"]

    @patch("urllib.request.urlopen")
    def test_http_404_not_found(self, mock_urlopen):
        err = urllib.error.HTTPError(
            url="https://www.upwork.com/freelancers/~9999",
            code=404,
            msg="Not Found",
            hdrs={},
            fp=None
        )
        mock_urlopen.side_effect = err

        res = UpworkProfileImporter.fetch_profile_url("https://www.upwork.com/freelancers/~9999")
        assert res["success"] is False
        assert res["status"] == "not_found"


# ==============================================================================
# 4. MANUAL FALLBACK (PASTED TEXT / HTML) TESTS
# ==============================================================================

class TestPastedProfileParsing:
    """Tests for UpworkProfileImporter.parse_profile_text."""

    def test_parse_structured_pasted_text(self):
        sample_text = """
        Sarah Connor
        Senior Python & Machine Learning Engineer
        $85.00/hr
        Top Rated Plus
        100% Job Success

        Overview
        Experienced ML practitioner specializing in PyTorch, NLP pipelines, and production REST APIs.
        Over 6 years building distributed systems for startups and enterprise clients.

        Skills
        Python, PyTorch, FastAPI, Docker, PostgreSQL, Redis, Scikit-learn, Git

        Employment History
        Senior ML Engineer at TechCorp (2021 - 2024)
        Built LLM search and semantic retrieval pipelines.

        Portfolio
        https://github.com/sarahconnor-ml
        https://huggingface.co/sarahconnor

        Certifications
        AWS Certified Machine Learning - Specialty

        Client Feedback
        "Outstanding work! Sarah delivered the model evaluation in record time with 99% accuracy." - 5.0 Star
        """
        parsed = UpworkProfileImporter.parse_profile_text(sample_text, source_url="https://www.upwork.com/fl/sarahconnor")

        assert parsed["name"] == "Sarah Connor"
        assert "Machine Learning" in parsed["title"]
        assert parsed["hourly_rate"] == "$85.00/hr"
        assert "Top Rated" in parsed["verified_achievements"]
        assert "100% Job Success" in parsed["verified_achievements"]
        assert "PyTorch" in parsed["overview"]
        assert "FastAPI" in parsed["skills"]
        assert "Docker" in parsed["skills"]
        assert "TechCorp" in parsed["work_experience"]
        assert "AWS Certified" in parsed["certifications"]
        assert "https://github.com/sarahconnor-ml" in parsed["portfolio_links"]
        assert "Outstanding work" in parsed["client_feedback"]
        assert parsed["upwork_profile_url"] == "https://www.upwork.com/fl/sarahconnor"

    def test_parse_pasted_html_string(self):
        pasted_html = """
        <div>
            <h1>Marcus Brody</h1>
            <h2>Full Stack Django & React Developer</h2>
            <span>$55/hr</span>
            <div>Top Rated</div>
            <p>I build robust web applications with Django and React.</p>
        </div>
        """
        parsed = UpworkProfileImporter.parse_profile_text(pasted_html)
        assert parsed["name"] == "Marcus Brody"
        assert "Django" in parsed["title"] or "React" in parsed["title"]
        assert parsed["hourly_rate"] == "$55/hr"

    def test_empty_pasted_text(self):
        parsed = UpworkProfileImporter.parse_profile_text("")
        assert parsed["name"] == ""
        assert parsed["title"] == ""
        assert parsed["skills"] == ""
        assert parsed["hourly_rate"] == ""
        assert parsed["years_experience"] == 0.0


# ==============================================================================
# 5. DATABASE INTEGRATION & PROMPT INJECTION TESTS
# ==============================================================================

class TestProfileIntegrationAndPrompt:
    """Tests saving imported profile data into SQLite and formatting into prompt."""

    def test_save_and_retrieve_imported_profile(self, tmp_path):
        db = DatabaseManager(db_path=tmp_path / "test_isolated.db")
        pm = ProfileManager(db)

        imported_data = {
            "name": "David Miller",
            "title": "Senior Data Engineer",
            "skills": "Python, SQL, Apache Spark, Airflow, Snowflake",
            "hourly_rate": "$70/hr",
            "portfolio_links": "https://github.com/davidmiller-data",
            "verified_achievements": "Top Rated, 100% Job Success",
            "certifications": "Databricks Certified Associate",
            "work_experience": "Lead Data Engineer at DataFlow Inc (2020-2023)",
            "client_feedback": "5.0 Stars: 'David migrated our pipeline seamlessly.'",
            "upwork_profile_url": "https://www.upwork.com/freelancers/~01davidmiller",
            "years_experience": 5.0,
            "technical_expertise": "Building ETL pipelines and lakehouses",
            "previous_projects": "1. Migrated 10TB Postgres to Snowflake with Airflow.",
        }

        # Import via ProfileManager
        updated = pm.import_upwork_profile(imported_data)
        assert updated["name"] == "David Miller"
        assert updated["hourly_rate"] == "$70/hr"
        assert updated["upwork_profile_url"] == "https://www.upwork.com/freelancers/~01davidmiller"

        # Verify from database
        stored = pm.get_profile()
        assert stored["name"] == "David Miller"
        assert stored["title"] == "Senior Data Engineer"
        assert "Snowflake" in stored["skills"]
        assert stored["hourly_rate"] == "$70/hr"
        assert stored["upwork_profile_url"] == "https://www.upwork.com/freelancers/~01davidmiller"
        assert "David migrated our pipeline" in stored["client_feedback"]

        # Verify prompt formatting
        prompt_context = pm.format_for_prompt()
        assert "David Miller" in prompt_context
        assert "Senior Data Engineer" in prompt_context
        assert "$70/hr" in prompt_context
        assert "https://github.com/davidmiller-data" in prompt_context
        assert "https://www.upwork.com/freelancers/~01davidmiller" in prompt_context
        assert "David migrated our pipeline" in prompt_context
        assert "--- ANTI-FABRICATION MANDATE ---" in prompt_context
