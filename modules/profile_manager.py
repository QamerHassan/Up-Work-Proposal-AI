"""
Profile Manager module for Upwork Proposal AI.
Encapsulates freelancer credentials, skills, portfolio links, and formatting for prompt injection.

ANTI-FABRICATION DESIGN:
- Every empty field is marked UNKNOWN in the prompt so the AI never invents values.
- Hourly rate, availability, and platform access must be user-confirmed before the AI uses them.
- detect_fabrication_risks() scans any generated proposal for unsupported claims.
"""
import re
import json
from typing import Dict, Any, Optional, List, Tuple
from database.db_manager import DatabaseManager

# Sentinel string used in prompts for unset fields
_UNKNOWN = "UNKNOWN"

# Fields where fabrication is most dangerous
_STRICTLY_VERIFIED_FIELDS = [
    "hourly_rate",
    "availability",
    "platform_access",
    "certifications",
    "portfolio_links",
]

# Placeholder domain fragments and mock handles indicating fake/unverified URLs
_PLACEHOLDER_DOMAINS = [
    "example.com",
    "example.org",
    "example.net",
    "example-profile",
    "github.com/example",
    "github.com/your-real-profile",
    "github.com/your-github",
    "github.com/username",
    "github.com/yourname",
    "linkedin.com/in/example",
    "linkedin.com/in/yourname",
    "your-portfolio",
    "yourportfolio",
]


def is_placeholder_url(url: str) -> bool:
    """Returns True if the URL contains known placeholder/example domains or mock patterns."""
    if not url or not url.strip():
        return True
    u = url.lower().strip()
    return any(p in u for p in _PLACEHOLDER_DOMAINS)


def is_valid_portfolio_url(url: str) -> bool:
    """Validates that a URL is non-empty, well-formed, and not a placeholder."""
    if not url or not url.strip():
        return False
    if is_placeholder_url(url):
        return False
    url_pattern = re.compile(
        r'^(?:https?://)?(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}(?:/[^\s]*)?$',
        re.IGNORECASE
    )
    return bool(url_pattern.match(url.strip()))


def _is_set(value: Any) -> bool:
    """Returns True if a profile field has a real, non-empty, non-zero value."""
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (int, float)):
        return float(value) > 0
    return bool(value)


class ProfileManager:
    """Manages freelancer profile data stored in SQLite."""

    def __init__(self, db: Optional[DatabaseManager] = None):
        self.db = db or DatabaseManager()

    # ------------------------------------------------------------------
    # Core profile I/O
    # ------------------------------------------------------------------

    def get_profile(self) -> Dict[str, Any]:
        """Loads freelancer profile from database or returns a fully blank fallback."""
        profile = self.db.get_profile()
        if not profile:
            return {
                "name": "",
                "title": "",
                "skills": "",
                "years_experience": 0.0,
                "technical_expertise": "",
                "previous_projects": "",
                "portfolio_links": "",
                "verified_achievements": "",
                "preferred_style": "Professional and concise",
                "hourly_rate": "",
                "availability": "",
                "platform_access": "",
                "certifications": "",
                "work_experience": "",
                "technologies_cannot_use": "",
                "timezone": "",
                "communication_prefs": "",
                "verification_status": "{}",
                "upwork_profile_url": "",
                "client_feedback": "",
            }
        return profile

    def update_profile(self, data: Dict[str, Any]) -> None:
        """Saves profile updates to database."""
        self.db.save_profile(data)

    save_profile = update_profile

    def import_upwork_profile(self, imported_data: Dict[str, Any], overwrite_blank_only: bool = False) -> Dict[str, Any]:
        """
        Merges imported Upwork profile data into the stored profile.
        If overwrite_blank_only is True, only fills in fields currently empty.
        Otherwise updates with all provided non-empty fields.
        """
        current = self.get_profile()
        updated = dict(current)
        for key, val in imported_data.items():
            if val is None or val == "":
                continue
            if overwrite_blank_only:
                if not current.get(key):
                    updated[key] = val
            else:
                updated[key] = val
        self.update_profile(updated)
        return updated

    def is_profile_empty(self) -> bool:
        """Returns True if the profile has no meaningful data entered yet."""
        p = self.get_profile()
        return not _is_set(p.get("name")) and not _is_set(p.get("skills"))

    # ------------------------------------------------------------------
    # Verification status helpers
    # ------------------------------------------------------------------

    def get_verification_status(self) -> Dict[str, str]:
        """Returns per-field verification status dict (VERIFIED/UNVERIFIED/NOT_PROVIDED)."""
        raw = self.get_profile().get("verification_status", "{}")
        try:
            return json.loads(raw) if raw else {}
        except (json.JSONDecodeError, TypeError):
            return {}

    def set_field_status(self, field: str, status: str) -> None:
        """
        Sets verification status for a specific profile field.
        status must be one of: VERIFIED, UNVERIFIED, NOT_PROVIDED
        """
        valid = {"VERIFIED", "UNVERIFIED", "NOT_PROVIDED"}
        if status not in valid:
            raise ValueError(f"status must be one of {valid}")
        current = self.get_verification_status()
        current[field] = status
        self.db.save_profile({**self.get_profile(), "verification_status": json.dumps(current)})

    def is_field_verified(self, field: str) -> bool:
        """Returns True only when a field is explicitly marked VERIFIED."""
        return self.get_verification_status().get(field) == "VERIFIED"

    def get_excluded_technologies(self) -> List[str]:
        """Returns list of technologies the freelancer explicitly cannot use."""
        raw = self.get_profile().get("technologies_cannot_use", "")
        if not raw or not raw.strip():
            return []
        return [t.strip().lower() for t in raw.split(",") if t.strip()]

    # ------------------------------------------------------------------
    # Prompt formatting
    # ------------------------------------------------------------------

    def _safe_val(self, profile: Dict[str, Any], field: str, fallback: str = _UNKNOWN) -> str:
        """Returns field value or a clear UNKNOWN marker if empty."""
        v = profile.get(field, "")
        return str(v).strip() if _is_set(v) else fallback

    def format_for_prompt(self, category: Optional[str] = None) -> str:
        """
        Builds a strictly factual, domain-filtered profile context block.
        Every unset field is replaced with an UNKNOWN marker so the AI
        cannot invent values for rate, availability, platform access, etc.
        If a category is provided, only domain-relevant skills and projects are included.
        """
        profile = self.get_profile()
        sv = lambda f, fb=_UNKNOWN: self._safe_val(profile, f, fb)  # noqa: E731

        name = sv("name", "Freelancer")
        title = sv("title")
        years = profile.get("years_experience", 0.0)
        years_str = f"{years} years" if _is_set(years) else "UNKNOWN – do NOT estimate or invent"
        skills_raw = profile.get("skills", "").strip()
        hourly_rate = sv("hourly_rate", "UNKNOWN – must be confirmed by user; do NOT invent or estimate")
        availability = sv("availability", "UNKNOWN – must be confirmed by user; do NOT invent or estimate")
        platform_access = sv(
            "platform_access",
            "UNKNOWN – do NOT claim access to any platform, desktop version, SIM account, or broker"
        )
        certifications = sv("certifications", "None on record")
        achievements = sv("verified_achievements")

        # Portfolio validation: never pass placeholder URLs to the model
        raw_portfolio = profile.get("portfolio_links", "").strip()
        if raw_portfolio and not is_placeholder_url(raw_portfolio):
            portfolio = raw_portfolio
        else:
            portfolio = "NONE ON RECORD — do NOT invent any portfolio URLs, website links, or GitHub profiles. If client asks, output: [NEEDS USER CONFIRMATION: portfolio link / GitHub URL]"

        if not category:
            projects = sv("previous_projects")
            work_exp_raw = profile.get("work_experience", "").strip()
            work_exp_str = work_exp_raw if work_exp_raw else "UNKNOWN — do NOT invent employer names, roles, or tenures."
            excluded_techs = profile.get("technologies_cannot_use", "").strip()
            excluded_block = (
                "--- FORBIDDEN TECHNOLOGIES (DO NOT CLAIM EXPERIENCE WITH THESE) ---\n"
                f"The freelancer has explicitly stated they CANNOT or do NOT work with: {excluded_techs}\n"
                "NEVER claim expertise, experience, or willingness to work with these in the proposal.\n"
            ) if excluded_techs else ""
            timezone_str = profile.get("timezone", "").strip() or "UNKNOWN"
            comm_str = profile.get("communication_prefs", "").strip() or "Not specified"
            upwork_url = profile.get("upwork_profile_url", "").strip()
            upwork_url_line = f"Upwork Profile URL: {upwork_url}\n" if upwork_url else ""
            client_feedback = profile.get("client_feedback", "").strip()
            feedback_line = f"Verified Client Feedback / Work History:\n{client_feedback}\n" if client_feedback else ""
            return (
                f"--- FREELANCER VERIFIED PROFILE ---\n"
                f"Name: {name}\n"
                f"Title: {title}\n"
                f"Years of Experience: {years_str}\n"
                f"Verified Skills: {skills_raw if skills_raw else _UNKNOWN}\n"
                f"Technical Expertise: {sv('technical_expertise')}\n"
                f"Work Experience: {work_exp_str}\n"
                f"Key Previous Projects:\n{projects}\n"
                f"Portfolio / GitHub Links: {portfolio}\n"
                f"Verified Achievements: {achievements}\n"
                f"Certifications: {certifications}\n"
                f"{feedback_line}"
                f"Hourly Rate: {hourly_rate}\n"
                f"Availability: {availability}\n"
                f"Timezone: {timezone_str}\n"
                f"Communication Preferences: {comm_str}\n"
                f"Platform / Software / Account Access: {platform_access}\n"
                f"{upwork_url_line}"
                f"Preferred Proposal Style: {sv('preferred_style', 'Professional and concise')}\n"
                f"{excluded_block}"
                "--- ANTI-FABRICATION MANDATE ---\n"
                "Fields marked UNKNOWN must NEVER be invented, estimated, or inferred.\n"
                "Never claim TradeStation desktop / SIM / broker / market-data access unless explicitly listed under Platform Access.\n"
                "Never invent PageSpeed scores, load times, Core Web Vitals numbers, user counts, scraping volumes, or performance guarantees.\n"
                "Never invent previous clients, projects, certifications, client feedback/ratings, portfolio URLs, or GitHub links.\n"
                "A technology mentioned in the job description is NOT evidence that the freelancer knows that technology.\n"
                "A suggested implementation plan must NEVER be written as if it were completed past experience.\n"
                "Distinguish proposed approach from past experience: describe what you WOULD implement using the specific technologies mentioned in the JD, but NEVER claim you previously built or implemented a system unless explicitly listed in Key Previous Projects above.\n"
                "If a client question requires an UNKNOWN field, write: [NEEDS USER CONFIRMATION: <question>]\n"
                "--- END FREELANCER PROFILE ---"
            )

        matched_skills, matched_project = self.get_relevant_skills_and_project(category)
        if matched_skills:
            skills_str = ", ".join(matched_skills)
        else:
            skills_str = skills_raw if skills_raw else _UNKNOWN

        project_str = (
            matched_project if matched_project
            else "No verified domain-specific project exists — do NOT fabricate a project, result, client, or achievement. Focus entirely on your proposed technical architecture."
        )

        # Work experience block
        work_exp_raw = profile.get("work_experience", "").strip()
        work_exp_str = work_exp_raw if work_exp_raw else "UNKNOWN — do NOT invent employer names, roles, or tenures."

        # Technologies the freelancer cannot use
        excluded_techs = profile.get("technologies_cannot_use", "").strip()
        excluded_block = (
            f"--- FORBIDDEN TECHNOLOGIES (DO NOT CLAIM EXPERIENCE WITH THESE) ---\n"
            f"The freelancer has explicitly stated they CANNOT or do NOT work with: {excluded_techs}\n"
            f"NEVER claim expertise, experience, or willingness to work with these technologies in the proposal.\n"
        ) if excluded_techs else ""

        # Timezone and communication
        timezone_str = profile.get("timezone", "").strip() or "UNKNOWN"
        comm_str = profile.get("communication_prefs", "").strip() or "Not specified"

        return (
            f"--- FREELANCER VERIFIED PROFILE (DOMAIN: {category.upper()}) ---\n"
            f"Name: {name}\n"
            f"Title: {title}\n"
            f"Years of Experience: {years_str}\n"
            f"Verified Relevant Skills: {skills_str}\n"
            f"Relevant Verified Project: {project_str}\n"
            f"Work Experience: {work_exp_str}\n"
            f"Portfolio / GitHub Links: {portfolio}\n"
            f"Verified Achievements: {achievements}\n"
            f"Certifications: {certifications}\n"
            f"Hourly Rate: {hourly_rate}\n"
            f"Availability: {availability}\n"
            f"Timezone: {timezone_str}\n"
            f"Communication: {comm_str}\n"
            f"Platform / Software / Account Access: {platform_access}\n"
            f"{excluded_block}"
            f"--- ANTI-FABRICATION MANDATE ---\n"
            f"Fields marked UNKNOWN must NEVER be invented, estimated, or inferred.\n"
            f"Never claim TradeStation desktop / SIM / broker / market-data access unless explicitly listed under Platform Access.\n"
            f"Never invent PageSpeed scores, load times, Core Web Vitals numbers, user counts, scraping volumes, or performance guarantees.\n"
            f"Never invent previous clients, projects, certifications, portfolio URLs, or GitHub links.\n"
            f"Distinguish proposed approach from past experience: describe what you WOULD implement using the specific technologies from the JD, but NEVER claim you previously built or implemented a system unless explicitly listed in Relevant Verified Project above.\n"
            f"A technology mentioned in the job description is NOT evidence that the freelancer knows that technology.\n"
            f"A suggested implementation plan must NEVER be written as if it were completed past experience.\n"
            f"If a client question requires an UNKNOWN field, write: [NEEDS USER CONFIRMATION: <question>]\n"
            f"--- END FREELANCER PROFILE ---"
        )

    # ------------------------------------------------------------------
    # Skill / project filtering
    # ------------------------------------------------------------------

    def get_relevant_skills_and_project(self, category: str) -> tuple:
        """
        Extracts only skills and projects relevant to the given category.
        Strictly prevents unrelated technologies from leaking into proposals.
        Returns (matched_skills: list[str], matched_project: str | None).
        """
        profile = self.get_profile()
        all_skills = [s.strip() for s in profile.get("skills", "").split(",") if s.strip()]
        projects_text = profile.get("previous_projects", "")
        project_lines = [p.strip().lstrip("1234567890. ") for p in projects_text.splitlines() if p.strip()]

        cat_lower = (category or "").lower()

        domain_keywords: Dict[str, List[str]] = {
            "fullstack": ["react", "next.js", "node", "express", "javascript", "typescript", "postgresql", "sql", "database", "mongodb", "rest api", "full stack", "full-stack", "testing", "jest", "auth", "jwt"],
            "wordpress": ["wordpress", "web design", "html/css", "css", "html", "javascript", "react", "ui/ux", "core web vitals", "gutenberg", "elementor", "site speed"],
            "web_design": ["web design", "ui/ux", "html/css", "css", "html", "javascript", "react", "responsive", "frontend", "figma"],
            "ecommerce": ["woocommerce", "shopify", "wordpress", "e-commerce", "payment", "stripe", "product", "web design"],
            "ai_rag": ["ai", "rag", "langchain", "openai", "embeddings", "vector", "fastapi", "python", "pytorch"],
            "ai_chatbot": ["ai", "chatbot", "openai", "langchain", "python", "nlp", "llm", "conversational", "fastapi"],
            "tradestation": ["tradestation", "easylanguage", "python", "trading", "execution", "broker", "reconciliation", "socket", "multiprocessing", "powershell", "asyncio", "automation"],
            "trading": ["tradestation", "easylanguage", "python", "trading", "execution", "broker", "reconciliation", "socket", "multiprocessing", "powershell", "asyncio", "automation"],
            "python_automation": ["python", "automation", "excel", "data cleaning", "script", "cron", "playwright", "scraping", "pandas"],
            "scraping": ["python", "playwright", "scrapy", "scraping", "beautifulsoup", "selenium", "postgresql", "automation"],
            "database_sql": ["sql", "postgresql", "mysql", "database", "sqlite", "query optimization", "indexing"],
            "frontend": ["react", "javascript", "next.js", "html/css", "frontend", "ui/ux", "responsive"],
            "servicenow": ["servicenow", "itsm", "flow designer", "business rules", "client scripts", "service catalog", "rest api", "update sets", "cmdb"],
            "content_creation": ["content", "copywriting", "scriptwriting", "social media", "blog", "reels", "tiktok", "editing", "canva", "storytelling", "publishing"],
            "graphic_design": ["graphic design", "branding", "logo", "typography", "figma", "illustrator", "photoshop", "visual", "art direction", "moodboard", "vector"],
            "video_editing": ["video editing", "premiere", "after effects", "capcut", "da vinci", "reels", "tiktok", "youtube", "motion graphics", "sound design", "color grading"],
            "seo": ["seo", "keyword research", "on-page", "technical seo", "backlinks", "ahrefs", "semrush", "google search console", "analytics", "auditing"],
            "virtual_assistant": ["virtual assistant", "data entry", "scheduling", "email management", "customer support", "admin", "executive assistant", "coordination", "calendar"],
            "finance": ["accounting", "bookkeeping", "quickbooks", "financial analysis", "excel", "reconciliation", "tax", "payroll", "invoicing"],
            "customer_support": ["customer support", "help desk", "zendesk", "ticketing", "client communication", "live chat", "email support"],
            "general_creative": ["creative", "design", "writing", "branding", "visual", "art direction"],
        }

        # Find matching keywords for this category
        target_kws: List[str] = []
        for key, kws in domain_keywords.items():
            if key in cat_lower:
                target_kws = kws
                break

        if not target_kws:
            # If category looks non-software, do NOT fall back to software skills
            software_indicators = ["code", "software", "developer", "engineering", "fullstack", "backend", "frontend", "sql", "api"]
            if not any(si in cat_lower for si in software_indicators):
                return [], None
            return all_skills[:6], project_lines[0] if project_lines else None

        # Filter skills strictly by domain keywords
        matched_skills = [
            skill for skill in all_skills
            if any(kw in skill.lower() for kw in target_kws)
        ]

        # Find first matching project that mentions domain keywords
        matched_project = None
        for proj in project_lines:
            proj_lower = proj.lower()
            if any(kw in proj_lower for kw in target_kws):
                matched_project = proj
                break

        return matched_skills, matched_project

    # ------------------------------------------------------------------
    # Missing profile fields checker
    # ------------------------------------------------------------------

    def get_missing_profile_fields_for_jd(
        self,
        jd_text: str,
        category: Optional[str] = None,
        client_questions: Optional[List[str]] = None,
        client_budget: Optional[Dict[str, Any]] = None,
    ) -> List[str]:
        """Convenience method to check missing profile fields for a specific JD text."""
        return self.check_missing_profile_fields(
            category=category,
            client_questions=client_questions,
            raw_jd=jd_text,
            client_budget=client_budget,
        )

    def check_missing_profile_fields(
        self,
        category: Optional[str] = None,
        client_questions: Optional[List[str]] = None,
        raw_jd: str = "",
        client_budget: Optional[Dict[str, Any]] = None,
    ) -> List[str]:
        """
        Inspects the current profile against the job category, JD text, and client questions.
        Returns a list of human-readable warnings for fields that are not set.
        """
        profile = self.get_profile()
        combined_text = " ".join([
            profile.get("skills", ""),
            profile.get("technical_expertise", ""),
            profile.get("previous_projects", ""),
            profile.get("verified_achievements", ""),
            profile.get("platform_access", ""),
        ]).lower()

        missing: List[str] = []
        cat_lower = (category or "").lower()
        q_text = " ".join(client_questions or []).lower() + " " + raw_jd.lower()

        # --- Universal: empty profile ---
        if not _is_set(profile.get("name")) or not _is_set(profile.get("skills")):
            missing.append(
                "⚠️ PROFILE IS EMPTY — go to 'My Profile' and enter your real name, skills, "
                "and experience. The AI will not fabricate credentials."
            )

        # --- Rate ---
        rate_asked = any(w in q_text for w in ["rate", "hourly", "cost", "price", "budget"])
        if not _is_set(profile.get("hourly_rate")):
            if rate_asked or "tradestation" in cat_lower or "trading" in cat_lower:
                missing.append(
                    "Hourly rate is not set in your profile — "
                    "add it in My Profile so the AI quotes your real rate (or requests confirmation)."
                )

        # --- Availability ---
        avail_asked = any(w in q_text for w in ["availability", "hours", "start", "available", "schedule", "hrs/week"])
        if not _is_set(profile.get("availability")):
            if avail_asked or "tradestation" in cat_lower or "trading" in cat_lower:
                missing.append(
                    "Weekly availability / start date is not set in your profile — "
                    "add it in My Profile (or requests confirmation)."
                )

        # --- Portfolio / GitHub links ---
        portfolio_asked = any(w in q_text for w in ["portfolio", "github", "sample", "live link", "links", "url", "code"])
        port_val = profile.get("portfolio_links", "").strip()
        if portfolio_asked and (not _is_set(port_val) or is_placeholder_url(port_val)):
            missing.append(
                "Portfolio / GitHub links requested by client but not verified in your profile — "
                "add your real URL in My Profile (or proposal will flag [NEEDS USER CONFIRMATION: portfolio link])."
            )

        # --- Budget Mismatch ---
        if client_budget and client_budget.get("type") == "hourly":
            c_max = client_budget.get("max")
            p_rate_str = profile.get("hourly_rate", "")
            m = re.search(r'\$?(\d+(?:\.\d+)?)', p_rate_str)
            if m and c_max is not None:
                p_rate_num = float(m.group(1))
                if p_rate_num > c_max:
                    missing.append(
                        f"Budget Mismatch: Your rate (${p_rate_num:.0f}/hr) exceeds client's stated budget ({client_budget.get('raw')}). "
                        "Confirm whether to proceed."
                    )

        # --- TradeStation-specific ---
        if "tradestation" in cat_lower or "trading" in cat_lower:
            platform = profile.get("platform_access", "").lower()
            if "tradestation" not in platform and "easylanguage" not in combined_text:
                missing.append(
                    "TradeStation desktop version and EasyLanguage compile/run ability — "
                    "not listed in Profile > Platform Access. "
                    "The AI will NOT claim access unless you add it."
                )
            if "sim" not in platform and "sim" not in combined_text:
                missing.append(
                    "TradeStation SIM environment and market data feed — "
                    "not listed in Platform Access. The AI will NOT claim SIM access unless you add it."
                )

        # --- WordPress-specific ---
        if "wordpress" in cat_lower or "wordpress" in raw_jd.lower():
            if "wordpress" not in combined_text:
                missing.append(
                    "WordPress is not listed in your verified skills — "
                    "add it only if you genuinely have WordPress experience."
                )

        # --- Certifications asked ---
        cert_asked = any(w in q_text for w in ["certif", "qualified", "licensed", "accredited"])
        if cert_asked and not _is_set(profile.get("certifications")):
            missing.append(
                "Client mentions certifications — none listed in your profile. "
                "The AI will flag this as [NEEDS USER CONFIRMATION]."
            )

        return missing

    # ------------------------------------------------------------------
    # Fabrication-risk scanner (used by the QC panel)
    # ------------------------------------------------------------------

    def detect_fabrication_risks(
        self,
        proposal_text: str,
        profile: Optional[Dict[str, Any]] = None,
        jd_category: Optional[str] = None,
        client_budget: Optional[Dict[str, Any]] = None,
    ) -> List[str]:
        """
        Scans a generated proposal for common AI fabrication patterns.
        Returns a list of actionable warning strings.
        Called by the QC panel before the user copies or downloads the proposal.
        """
        risks: List[str] = []
        lower = proposal_text.lower()
        profile = profile or self.get_profile()

        # 1. Invented PageSpeed / Core Web Vitals / load-time numbers
        perf_re = re.compile(
            r'\b(\d{2,3})\s*(?:\+|\/100)?\s*(?:on|in|score)?\s*'
            r'(?:google\s+)?(?:pagespeed|core\s+web\s+vitals|lighthouse|load\s+time|page\s+speed)',
            re.IGNORECASE,
        )
        for m in perf_re.finditer(proposal_text):
            risks.append(
                f"Unverified performance number: '{m.group().strip()}' — "
                "Replace with a description of your optimization approach (no scores without measurement)."
            )

        # 2. Invented years of experience when profile has none set
        if not _is_set(profile.get("years_experience")):
            years_re = re.compile(
                r'\b(\d+)\+?\s+years?\s+(?:of\s+)?(?:experience|expertise|background)',
                re.IGNORECASE,
            )
            if years_re.search(proposal_text):
                risks.append(
                    "Years of experience claimed but not set in your profile — "
                    "set your actual years in My Profile to use the correct figure."
                )

        # 3. Invented hourly rate when profile has none
        rate_in_profile = profile.get("hourly_rate", "").strip()
        rate_re = re.compile(r'\$\s*(\d+(?:\.\d+)?)\s*(?:\/\s*hr|\/\s*hour|\s*hourly|\s*per\s*hour)?\b', re.IGNORECASE)
        for m in rate_re.finditer(proposal_text):
            quoted_val = m.group(1)
            if not _is_set(rate_in_profile):
                risks.append(
                    f"Hourly rate (${quoted_val}/hr) quoted but not set in your profile — "
                    "set your real rate in My Profile or request confirmation."
                )
                break
            else:
                pm = re.search(r'\$?(\d+(?:\.\d+)?)', rate_in_profile)
                if pm and float(quoted_val) != float(pm.group(1)):
                    risks.append(
                        f"Hourly rate mismatch: proposal quotes ${quoted_val}/hr but profile rate is {rate_in_profile}."
                    )
                    break

        # 3b. Invented availability when profile has none
        avail_in_profile = profile.get("availability", "").strip()
        avail_matches = re.findall(r'\b(\d+)\s*(?:hrs?|hours?)(?:\s*(?:\/|per)\s*week|\s*weekly)?\b', proposal_text, re.IGNORECASE)
        if not _is_set(avail_in_profile) and avail_matches:
            risks.append(
                f"Weekly availability ({avail_matches[0]} hrs/week) claimed but not set in your profile — "
                "set your real availability in My Profile or request confirmation."
            )

        # 4. Platform / software access claims without profile entry
        platform = profile.get("platform_access", "").lower()
        ts_claims = [
            ("tradestation desktop", "TradeStation desktop"),
            ("tradestation sim", "TradeStation SIM"),
            ("tradestation license", "TradeStation license"),
            ("live broker", "live broker account"),
            ("sim account", "SIM account"),
            ("market data feed", "market data feed"),
        ]
        for phrase, label in ts_claims:
            if phrase in lower and phrase not in platform and "tradestation" not in platform:
                risks.append(
                    f"Platform claim '{label}' found but not listed in Profile > Platform Access — "
                    "add it only if you actually have this access."
                )

        # 5. URL verification & Placeholder URL detection
        profile_urls_raw = profile.get("portfolio_links", "").strip()
        verified_urls = [u.strip().lower() for u in profile_urls_raw.split() if is_valid_portfolio_url(u)]

        raw_urls = re.findall(r'(?:https?://[^\s\)\]\>,"\'`]+|github\.com/[^\s\)\]\>,"\'`]+)', proposal_text)
        for u in raw_urls:
            clean_u = u.rstrip(".,;:")
            if is_placeholder_url(clean_u):
                risks.append(
                    f"Placeholder/example URL detected in proposal: '{clean_u}' — "
                    "never use placeholder or example URLs in proposals."
                )
            elif verified_urls:
                if not any(clean_u.lower() in vu or vu in clean_u.lower() for vu in verified_urls):
                    risks.append(
                        f"Unverified URL detected in proposal: '{clean_u}' — "
                        "only URLs explicitly saved in your verified profile may be used."
                    )
            else:
                risks.append(
                    f"Unverified URL detected in proposal: '{clean_u}' — "
                    "no portfolio URLs are saved in your verified profile."
                )

        # 6. Unverified scraping volumes / metrics / user counts
        prev_projects_text = str(profile.get("previous_projects", "")).lower()
        achievements_text = str(profile.get("verified_achievements", "")).lower()

        metric_pattern = re.compile(
            r'\b(\d+(?:,\d{3})*|\d+[kKmMbB]?)\+?\s*(?:items|products|records|users|requests|skus|listings|rows|queries|documents|pages)\b',
            re.IGNORECASE
        )
        for m in metric_pattern.finditer(proposal_text):
            matched_metric = m.group().lower()
            if matched_metric not in prev_projects_text and matched_metric not in achievements_text:
                risks.append(
                    f"Unverified metric/volume claim in proposal: '{m.group()}' — "
                    "only metrics explicitly documented in your verified profile may be claimed."
                )

        # 7. Unverified specific past project claims (e.g. price-intelligence platform)
        if "price-intelligence" in lower and "price-intelligence" not in prev_projects_text:
            risks.append(
                "Unverified project claim: 'price-intelligence platform' — not found in your verified previous projects."
            )

        # Past-tense unverified project claims
        past_claim_re = re.compile(
            r'\b(?:in (?:my|a) recent project[,\s]+(?:i\s+(?:built|developed|created|implemented|delivered|worked on)\s+)?|'
            r'i recently (?:built|developed|created|implemented|delivered)\s+|'
            r'i have previously (?:built|developed|created|implemented|delivered)\s+)([^\.\n]{5,80})',
            re.IGNORECASE
        )
        for m in past_claim_re.finditer(proposal_text):
            claim_snip = m.group().strip()
            claim_target = m.group(1).lower().strip()
            # If not in previous projects, flag it
            if not any(word in prev_projects_text for word in claim_target.split() if len(word) > 4):
                risks.append(
                    f"Unverified past project claim: '{claim_snip}' — rephrase as a forward-looking proposed approach ('I would use...') or add to verified projects."
                )

        # 8. Budget Mismatch False Claims
        if client_budget and client_budget.get("type") == "hourly":
            c_max = client_budget.get("max")
            p_rate_num = None
            if rate_in_profile:
                pm = re.search(r'\$?(\d+(?:\.\d+)?)', rate_in_profile)
                if pm:
                    p_rate_num = float(pm.group(1))
            if p_rate_num and c_max and p_rate_num > c_max:
                if any(phrase in lower for phrase in ["within your budget", "fits your budget", "matches your budget", "fits within your budget"]):
                    risks.append(
                        f"Falsely claims rate is within budget: your rate (${p_rate_num:.0f}/hr) exceeds the client's stated budget max (${c_max:.0f}/hr)."
                    )

        # 9. Generic fabrication / cliché phrases
        fabrication_phrases = [
            ("i guarantee", "Performance guarantee detected — remove absolute guarantees."),
            ("100% guaranteed", "'100% guaranteed' detected — remove absolute guarantees."),
            ("extensive experience", "'Extensive experience' without verified backing."),
            ("vast expertise", "'Vast expertise' without verified backing."),
            ("i am excited to apply", "Clichéd opener detected."),
            ("i am the perfect", "Clichéd 'perfect candidate' claim detected."),
            ("with my vast", "Clichéd 'vast' phrase detected."),
        ]
        for phrase, warning in fabrication_phrases:
            if phrase in lower:
                risks.append(warning)

        # 10. Excluded / forbidden technologies claimed
        excluded_raw = profile.get("technologies_cannot_use", "")
        if excluded_raw:
            for tech in [t.strip().lower() for t in excluded_raw.split(",") if t.strip()]:
                if tech and re.search(r'\b' + re.escape(tech) + r'\b', lower):
                    risks.append(
                        f"Forbidden technology '{tech}' found in proposal — "
                        f"your profile explicitly lists this in 'technologies you cannot use'."
                    )

        # 11. Past-tense unverified experience claims
        past_exp_re = re.compile(
            r'\b(?:i\'ve|i have)\s+(?:worked with|used|built|deployed|implemented|developed)\s+([a-zA-Z0-9_\-\.\s]{3,30}?)(?=[,\.\n]|\band\b)',
            re.IGNORECASE
        )
        combined_verified = (
            str(profile.get("skills", "")) + " " +
            str(profile.get("verified_skills", "")) + " " +
            str(profile.get("technical_expertise", "")) + " " +
            str(profile.get("previous_projects", "")) + " " +
            str(profile.get("work_experience", ""))
        ).lower()

        for m in past_exp_re.finditer(proposal_text):
            tech_claimed = m.group(1).strip().lower()
            if tech_claimed and len(tech_claimed) > 2 and tech_claimed not in combined_verified:
                if not any(gen in tech_claimed for gen in ["several", "various", "many", "multiple", "different", "a wide range"]):
                    risks.append(
                        f"Unverified past experience claim: '{m.group().strip()}' — '{tech_claimed}' is not in your verified profile skills or projects."
                    )

        return risks

