"""
Upwork Profile Importer Module.
Permitted backend retriever and parser for public Upwork freelancer profiles.
Supports public HTML extraction, anti-bot / login wall detection, and pasted text/HTML fallback.
Strictly adheres to truthfulness: never fabricates missing skills, rates, or projects.
"""
import re
import json
import urllib.request
import urllib.error
import urllib.parse
import ssl
from typing import Dict, Any, Tuple, Optional, List


UPWORK_DOMAINS = ["upwork.com", "www.upwork.com"]

# Regular expressions for URL validation
UPWORK_PROFILE_URL_PATTERN = re.compile(
    r'^https?://(?:www\.)?upwork\.com/(?:freelancers/|fl/|o/profiles/users/)(?:~[a-zA-Z0-9]+|[a-zA-Z0-9_\-\.]+)/?.*$',
    re.IGNORECASE
)


class UpworkProfileImporter:
    """
    Handles validation, retrieval, parsing, and normalization of Upwork freelancer profiles.
    Never bypasses CAPTCHA, bot protection, or authentication controls.
    """

    @staticmethod
    def validate_url(url: str) -> Tuple[bool, str]:
        """
        Validates if the URL is a syntactically valid Upwork freelancer profile URL.
        Returns (is_valid, error_message).
        """
        if not url or not isinstance(url, str):
            return False, "Profile URL cannot be empty."

        clean_url = url.strip()
        if not clean_url:
            return False, "Profile URL cannot be empty."

        if not clean_url.startswith(("http://", "https://")):
            clean_url = "https://" + clean_url

        try:
            parsed = urllib.parse.urlparse(clean_url)
        except Exception as e:
            return False, f"Malformed URL: {e}"

        hostname = (parsed.hostname or "").lower()
        if not any(hostname == d or hostname.endswith("." + d) for d in UPWORK_DOMAINS):
            return False, (
                f"Domain '{hostname}' is not Upwork. "
                "Please enter a valid Upwork freelancer URL (e.g., https://www.upwork.com/freelancers/~...)."
            )

        path = parsed.path.lower()
        valid_prefixes = ["/freelancers/", "/fl/", "/o/profiles/users/"]
        if not any(path.startswith(prefix) for prefix in valid_prefixes):
            return False, (
                "URL path must point to an Upwork freelancer profile "
                "(e.g., https://www.upwork.com/freelancers/~01abcdef... or https://www.upwork.com/fl/username)."
            )

        return True, ""

    @staticmethod
    def fetch_profile_url(url: str, timeout: int = 10) -> Dict[str, Any]:
        """
        Attempts to retrieve public profile HTML using a backend-only, permitted HTTP GET.
        Gracefully handles anti-bot, login walls, and access restrictions without attempting to bypass them.
        """
        is_valid, err_msg = UpworkProfileImporter.validate_url(url)
        if not is_valid:
            return {
                "success": False,
                "status": "invalid_url",
                "error_message": err_msg,
                "html": None,
                "profile_data": None,
            }

        clean_url = url.strip()
        if not clean_url.startswith(("http://", "https://")):
            clean_url = "https://" + clean_url

        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        }

        req = urllib.request.Request(clean_url, headers=headers)
        ctx = ssl.create_default_context()

        try:
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as response:
                final_url = response.geturl().lower()
                status_code = response.getcode()

                # Check if redirected to login
                if "login" in final_url or "account-security" in final_url:
                    return {
                        "success": False,
                        "status": "login_required",
                        "error_message": (
                            "Upwork redirected this request to a login wall. "
                            "This profile requires user authentication or is set to private."
                        ),
                        "html": None,
                        "profile_data": None,
                    }

                raw_bytes = response.read()
                html = raw_bytes.decode("utf-8", errors="replace")

                # Check for Cloudflare / PerimeterX / bot challenge signatures
                if any(sig in html for sig in [
                    "Attention Required! | Cloudflare",
                    "challenge-platform",
                    "cf-chl-",
                    "<title>Just a moment...</title>",
                    "data-translate=\"blocked_why_headline\""
                ]):
                    return {
                        "success": False,
                        "status": "bot_protection",
                        "error_message": (
                            "Upwork's automated protection (Cloudflare challenge) was triggered. "
                            "Automated backend retrieval is restricted."
                        ),
                        "html": None,
                        "profile_data": None,
                    }

                # Successfully retrieved public HTML
                parsed_data = UpworkProfileImporter.parse_profile_html(html, source_url=clean_url)
                return {
                    "success": True,
                    "status": "accessible",
                    "error_message": None,
                    "html": html,
                    "profile_data": parsed_data,
                }

        except urllib.error.HTTPError as e:
            if e.code == 403:
                return {
                    "success": False,
                    "status": "access_restricted",
                    "error_message": (
                        "Upwork returned HTTP 403 Forbidden. Upwork restricts automated backend scraping "
                        "on public profile pages via anti-bot firewalls."
                    ),
                    "html": None,
                    "profile_data": None,
                }
            elif e.code == 401:
                return {
                    "success": False,
                    "status": "login_required",
                    "error_message": "Upwork requires authentication to view this profile (HTTP 401).",
                    "html": None,
                    "profile_data": None,
                }
            elif e.code == 404:
                return {
                    "success": False,
                    "status": "not_found",
                    "error_message": "Profile not found (HTTP 404). Please verify that the profile URL is correct.",
                    "html": None,
                    "profile_data": None,
                }
            elif e.code == 429:
                return {
                    "success": False,
                    "status": "rate_limited",
                    "error_message": "Upwork rate limit exceeded (HTTP 429). Please try again later.",
                    "html": None,
                    "profile_data": None,
                }
            else:
                return {
                    "success": False,
                    "status": f"http_error_{e.code}",
                    "error_message": f"Upwork server responded with HTTP {e.code} ({e.reason}).",
                    "html": None,
                    "profile_data": None,
                }
        except urllib.error.URLError as e:
            return {
                "success": False,
                "status": "network_error",
                "error_message": f"Network connection failed: {e.reason}",
                "html": None,
                "profile_data": None,
            }
        except Exception as e:
            return {
                "success": False,
                "status": "error",
                "error_message": f"Unexpected error during profile fetch: {str(e)}",
                "html": None,
                "profile_data": None,
            }

    @staticmethod
    def parse_profile_html(html: str, source_url: str = "") -> Dict[str, Any]:
        """
        Parses accessible Upwork profile HTML into structured profile fields.
        Extracts JSON-LD, meta tags, and markup.
        Never invents missing information.
        """
        extracted: Dict[str, Any] = {
            "name": "",
            "title": "",
            "overview": "",
            "skills": "",
            "hourly_rate": "",
            "portfolio_links": "",
            "previous_projects": "",
            "certifications": "",
            "work_experience": "",
            "client_feedback": "",
            "verified_achievements": "",
            "upwork_profile_url": source_url,
            "years_experience": 0.0,
        }

        # 1. Inspect JSON-LD Structured Data
        json_ld_matches = re.findall(
            r'<script[^>]*type=[\'"]application/ld\+json[\'"][^>]*>(.*?)</script>',
            html,
            re.DOTALL | re.IGNORECASE
        )
        for block in json_ld_matches:
            try:
                data = json.loads(block.strip())
                if isinstance(data, list):
                    items = data
                else:
                    items = [data]

                for item in items:
                    if not isinstance(item, dict):
                        continue
                    item_type = item.get("@type", "")
                    if item_type in ["Person", "ProfilePage", "Organization"]:
                        person = item if item_type == "Person" else item.get("mainEntity", {})
                        if isinstance(person, dict):
                            if person.get("name") and not extracted["name"]:
                                extracted["name"] = str(person["name"]).strip()
                            if person.get("jobTitle") and not extracted["title"]:
                                extracted["title"] = str(person["jobTitle"]).strip()
                            if person.get("description") and not extracted["overview"]:
                                extracted["overview"] = str(person["description"]).strip()
                            if person.get("knowsAbout"):
                                ka = person["knowsAbout"]
                                if isinstance(ka, list):
                                    extracted["skills"] = ", ".join(str(s).strip() for s in ka if s)
                                elif isinstance(ka, str) and ka.strip():
                                    extracted["skills"] = ka.strip()
            except Exception:
                pass

        # 2. OpenGraph Meta Tags
        if not extracted["name"] or not extracted["title"]:
            og_title = re.search(r'<meta[^>]*property=[\'"]og:title[\'"][^>]*content=[\'"](.*?)[\'"]', html, re.I)
            if og_title:
                t_val = og_title.group(1).strip()
                # Typical format: "Jane S. - Full Stack Developer - Upwork" or "Jane Doe | Python Developer"
                parts = re.split(r'\s*[\-\|]\s*', t_val)
                if len(parts) >= 2:
                    if not extracted["name"]:
                        extracted["name"] = parts[0].strip()
                    if not extracted["title"]:
                        extracted["title"] = parts[1].replace("Upwork", "").strip()

        if not extracted["overview"]:
            og_desc = re.search(r'<meta[^>]*property=[\'"]og:description[\'"][^>]*content=[\'"](.*?)[\'"]', html, re.I)
            if og_desc:
                extracted["overview"] = og_desc.group(1).strip()

        # 3. HTML DOM Fallback: Name & Title
        if not extracted["name"]:
            name_m = re.search(r'<h1[^>]*itemprop=[\'"]name[\'"][^>]*>(.*?)</h1>', html, re.I | re.DOTALL)
            if not name_m:
                name_m = re.search(r'<h1[^>]*class=[\'"][^\'"]*freelancer-title[^\'"]*[\'"][^>]*>(.*?)</h1>', html, re.I | re.DOTALL)
            if not name_m:
                name_m = re.search(r'<h1\b[^>]*>(.*?)</h1>', html, re.I | re.DOTALL)
            if name_m:
                cand_name = re.sub(r'<[^>]+>', '', name_m.group(1)).strip()
                if cand_name and len(cand_name) < 50 and not any(w in cand_name.lower() for w in ["upwork", "just a moment", "404", "error"]):
                    extracted["name"] = cand_name

        if not extracted["title"]:
            title_m = re.search(r'<h2[^>]*class=[\'"][^\'"]*(?:title|headline)[^\'"]*[\'"][^>]*>(.*?)</h2>', html, re.I | re.DOTALL)
            if not title_m:
                title_m = re.search(r'<h2\b[^>]*>(.*?)</h2>', html, re.I | re.DOTALL)
            if title_m:
                cand_title = re.sub(r'<[^>]+>', '', title_m.group(1)).strip()
                if cand_title and len(cand_title) < 100:
                    extracted["title"] = cand_title

        # 4. Hourly Rate: e.g. "$45.00/hr" or "$50/hr"
        rate_m = re.search(r'\$(\d+(?:\.\d+)?)\s*(?:/\s*hr|per hour|hr\b)', html, re.I)
        if rate_m:
            extracted["hourly_rate"] = f"${rate_m.group(1)}/hr"

        # 5. Skills Tags
        if not extracted["skills"]:
            skills_found = re.findall(
                r'<(?:span|a|button)[^>]*class=[\'"][^\'"]*(?:skill|badge|chip)[^\'"]*[\'"][^>]*>(.*?)</(?:span|a|button)>',
                html,
                re.I | re.DOTALL
            )
            cleaned_skills = []
            for s in skills_found:
                clean_s = re.sub(r'<[^>]+>', '', s).strip()
                if clean_s and len(clean_s) < 40 and clean_s.lower() not in [cs.lower() for cs in cleaned_skills]:
                    cleaned_skills.append(clean_s)
            if cleaned_skills:
                extracted["skills"] = ", ".join(cleaned_skills[:20])

        # 6. Certifications
        cert_matches = re.findall(r'<li[^>]*class=[\'"][^\'"]*certif[^\'"]*[\'"][^>]*>(.*?)</li>', html, re.I | re.DOTALL)
        if cert_matches:
            certs = [re.sub(r'<[^>]+>', '', c).strip() for c in cert_matches]
            extracted["certifications"] = "; ".join(c for c in certs if c)

        # 7. Completed Projects / Portfolio
        portfolio_links = []
        for match in re.finditer(r'href=[\'"](https?://(?:github\.com|gitlab\.com|bitbucket\.org|behance\.net|dribbble\.com)/[^\'"]+)[\'"]', html, re.I):
            url_found = match.group(1)
            if url_found not in portfolio_links:
                portfolio_links.append(url_found)
        if portfolio_links:
            extracted["portfolio_links"] = ", ".join(portfolio_links)

        # 8. Feedback & Ratings: e.g. "5.0 of 5 stars", "Top Rated"
        social_proof = []
        if re.search(r'\b(top rated plus|top rated)\b', html, re.I):
            social_proof.append("Top Rated Freelancer on Upwork")
        jss_m = re.search(r'(\d{2,3})%\s*Job Success', html, re.I)
        if jss_m:
            social_proof.append(f"{jss_m.group(1)}% Job Success Score")
        rating_m = re.search(r'(\d\.\d+)\s*(?:of\s*5|stars|\/5)', html, re.I)
        if rating_m:
            social_proof.append(f"{rating_m.group(1)}/5.0 Client Rating")
        if social_proof:
            extracted["verified_achievements"] = ", ".join(social_proof)

        # Set overview as technical expertise if empty
        if extracted["overview"] and not extracted.get("technical_expertise"):
            # First 200 chars or summary
            extracted["technical_expertise"] = extracted["overview"][:300].strip()

        return extracted

    @staticmethod
    def parse_profile_text(text: str, source_url: str = "") -> Dict[str, Any]:
        """
        Parses pasted plain text or raw HTML from an Upwork profile.
        Used as the 100% reliable fallback when Upwork's anti-bot system prevents automated HTTP scraping.
        Extracts available fields truthfully without inventing missing data.
        """
        extracted: Dict[str, Any] = {
            "name": "",
            "title": "",
            "overview": "",
            "skills": "",
            "hourly_rate": "",
            "portfolio_links": "",
            "previous_projects": "",
            "certifications": "",
            "work_experience": "",
            "client_feedback": "",
            "verified_achievements": "",
            "upwork_profile_url": source_url,
            "years_experience": 0.0,
            "technical_expertise": "",
        }

        if not text or not text.strip():
            return extracted

        # If user pasted raw HTML instead of text, clean HTML tags first or parse
        if "<html" in text.lower() or "<div" in text.lower() or "<meta" in text.lower():
            html_parsed = UpworkProfileImporter.parse_profile_html(text, source_url=source_url)
            # If html parser extracted at least name or title, return it
            if html_parsed.get("name") or html_parsed.get("title") or html_parsed.get("skills"):
                return html_parsed

        lines = [line.strip() for line in text.splitlines() if line.strip()]

        # 1. Hourly rate: e.g. "$45.00/hr", "$50/hr"
        rate_match = re.search(r'\$(\d+(?:\.\d+)?)\s*(?:/\s*hr|per hour|hr\b)', text, re.IGNORECASE)
        if rate_match:
            extracted["hourly_rate"] = f"${rate_match.group(1)}/hr"

        # 2. Achievements: Top Rated, 100% Job Success, earnings
        achievements = []
        if re.search(r'\b(top rated plus|top rated)\b', text, re.IGNORECASE):
            achievements.append("Top Rated on Upwork")
        jss_match = re.search(r'(\d{2,3})%\s*Job Success', text, re.IGNORECASE)
        if jss_match:
            achievements.append(f"{jss_match.group(1)}% Job Success Score")
        rating_match = re.search(r'(\d\.\d+)\s*(?:of\s*5|stars|\/5)', text, re.IGNORECASE)
        if rating_match:
            achievements.append(f"{rating_match.group(1)}/5.0 Client Rating")
        if achievements:
            extracted["verified_achievements"] = ", ".join(achievements)

        # 3. Portfolio links (GitHub, external portfolios)
        urls = re.findall(r'https?://[^\s<>"]+', text)
        portfolio_candidates = []
        for u in urls:
            clean_u = u.rstrip(".,;)")
            if any(domain in clean_u.lower() for domain in ["github.com", "gitlab.com", "behance.net", "dribbble.com", "portfolio", "vercel.app"]):
                if clean_u not in portfolio_candidates:
                    portfolio_candidates.append(clean_u)
            elif "upwork.com" in clean_u.lower() and not extracted["upwork_profile_url"]:
                extracted["upwork_profile_url"] = clean_u

        if portfolio_candidates:
            extracted["portfolio_links"] = ", ".join(portfolio_candidates)

        # 4. Section detection: Skills, Overview, Employment, Work History, Feedback, Certifications
        sections: Dict[str, List[str]] = {
            "header": [],
            "overview": [],
            "skills": [],
            "employment": [],
            "projects": [],
            "feedback": [],
            "certifications": [],
        }
        current_sec = "header"

        def is_section_heading(line_str: str, keywords: List[str]) -> bool:
            clean = line_str.strip().lower().rstrip(":#-–— ")
            if len(clean) > 35:
                return False
            return any(clean == k or clean.startswith(k + " ") for k in keywords)

        for line in lines:
            if is_section_heading(line, ["skills", "skills & expertise", "top skills"]):
                current_sec = "skills"
                continue
            elif is_section_heading(line, ["overview", "about me", "summary", "about the freelancer"]):
                current_sec = "overview"
                continue
            elif is_section_heading(line, ["work history", "completed jobs", "work history and feedback", "client feedback", "feedback", "reviews"]):
                current_sec = "feedback"
                continue
            elif is_section_heading(line, ["employment history", "employment", "experience", "past experience"]):
                current_sec = "employment"
                continue
            elif is_section_heading(line, ["portfolio", "projects", "featured projects", "completed projects"]):
                current_sec = "projects"
                continue
            elif is_section_heading(line, ["certifications", "licenses & certifications", "certificates"]):
                current_sec = "certifications"
                continue

            sections[current_sec].append(line)

        # Header parsing (Name and Title)
        header_lines = sections["header"]
        for hl in header_lines:
            clean_hl = re.sub(r'<[^>]+>', '', hl).strip()
            if not clean_hl or clean_hl.startswith(("<", "$")):
                continue
            if not extracted["name"] and len(clean_hl) < 40 and not any(kw in clean_hl.lower() for kw in ["hourly", "rate", "upwork", "job success", "earned", "hours"]):
                extracted["name"] = clean_hl
                continue
            if extracted["name"] and not extracted["title"] and len(clean_hl) < 80:
                extracted["title"] = clean_hl
                break

        # Overview
        if sections["overview"]:
            extracted["overview"] = "\n".join(sections["overview"])
        elif current_sec == "header" and len(header_lines) > 2:
            # If no section headings, remaining header lines form the overview
            extracted["overview"] = "\n".join(header_lines[2:])

        # Skills
        if sections["skills"]:
            raw_s = " ".join(sections["skills"])
            # Split by comma, bullets, or pipe
            items = re.split(r'[,•\|\n]', raw_s)
            cleaned_s = [i.strip() for i in items if i.strip() and len(i.strip()) < 40]
            extracted["skills"] = ", ".join(cleaned_s)
        else:
            # Extract common technical skills if listed inline
            tech_keywords = [
                "Python", "FastAPI", "Django", "Flask", "JavaScript", "TypeScript", "React",
                "Next.js", "Node.js", "Express", "Vue", "Angular", "WordPress", "WooCommerce",
                "Shopify", "PostgreSQL", "MySQL", "MongoDB", "Redis", "Docker", "Kubernetes",
                "AWS", "GCP", "Azure", "Git", "REST API", "GraphQL", "TailwindCSS", "Pandas",
                "Selenium", "EasyLanguage", "TradeStation", "BeautifulSoup", "PyTorch"
            ]
            found = [tk for tk in tech_keywords if re.search(rf'\b{re.escape(tk)}\b', text, re.I)]
            if found:
                extracted["skills"] = ", ".join(found)

        # Employment / Work history
        if sections["employment"]:
            extracted["work_experience"] = "\n".join(sections["employment"])

        # Completed Projects
        if sections["projects"]:
            extracted["previous_projects"] = "\n".join(sections["projects"])

        # Client Feedback
        if sections["feedback"]:
            extracted["client_feedback"] = "\n".join(sections["feedback"])

        # Certifications
        if sections["certifications"]:
            extracted["certifications"] = "; ".join(sections["certifications"])

        # Technical Expertise summary
        if extracted["overview"]:
            extracted["technical_expertise"] = extracted["overview"][:300].strip()

        return extracted
