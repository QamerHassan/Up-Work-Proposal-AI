"""
Normalized Job Requirements Module.
Parses raw JD extraction into a structured, canonical requirements object.
Prevents raw technology string concatenation, deduplicates aliases,
and separates frontend, backend, api, auth, database, testing, and deployment.
"""
import re
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Set, Tuple


@dataclass
class NormalizedJobRequirements:
    category: str = "fullstack_web"
    is_software: bool = True
    frontend: List[str] = field(default_factory=list)
    backend: List[str] = field(default_factory=list)
    api: List[str] = field(default_factory=list)
    authentication: List[str] = field(default_factory=list)
    authorization: List[str] = field(default_factory=list)
    database: List[str] = field(default_factory=list)
    data_models: List[str] = field(default_factory=list)
    features: List[str] = field(default_factory=list)
    testing: List[str] = field(default_factory=list)
    deployment: List[str] = field(default_factory=list)
    forbidden: List[str] = field(default_factory=list)
    raw_skills: List[str] = field(default_factory=list)
    raw_tools: List[str] = field(default_factory=list)

    @property
    def frontend_summary(self) -> str:
        if not self.frontend:
            return "Responsive Frontend"
        return " and ".join(self.frontend) if len(self.frontend) <= 2 else ", ".join(self.frontend[:-1]) + f", and {self.frontend[-1]}"

    @property
    def backend_summary(self) -> str:
        if not self.backend:
            return "Backend Service"
        return " and ".join(self.backend) if len(self.backend) <= 2 else ", ".join(self.backend[:-1]) + f", and {self.backend[-1]}"

    @property
    def database_summary(self) -> str:
        if not self.database:
            return "Database Layer"
        return " and ".join(self.database) if len(self.database) <= 2 else ", ".join(self.database[:-1]) + f", and {self.database[-1]}"

    @property
    def api_summary(self) -> str:
        if not self.api:
            return "REST APIs"
        return " and ".join(self.api)

    @property
    def auth_summary(self) -> str:
        parts = []
        if self.authentication:
            parts.append(" and ".join(self.authentication))
        if self.authorization:
            parts.append(" and ".join(self.authorization))
        return " with ".join(parts) if parts else "JWT authentication and RBAC"

    @property
    def testing_summary(self) -> str:
        if not self.testing:
            return "Automated Test Suite"
        return " and ".join(self.testing) if len(self.testing) <= 2 else ", ".join(self.testing[:-1]) + f", and {self.testing[-1]}"

    @property
    def deployment_summary(self) -> str:
        if not self.deployment:
            return "Production Deployment"
        return " and ".join(self.deployment) if len(self.deployment) <= 2 else ", ".join(self.deployment[:-1]) + f", and {self.deployment[-1]}"

    def format_for_prompt(self) -> str:
        """Formats normalized requirements cleanly for LLM system/user prompts."""
        lines = ["CURRENT_JOB_REQUIREMENTS:"]
        if self.frontend:
            lines.append("FRONTEND:")
            lines.extend(f"- {item}" for item in self.frontend)
        if self.backend:
            lines.append("BACKEND:")
            lines.extend(f"- {item}" for item in self.backend)
        if self.api:
            lines.append("API:")
            lines.extend(f"- {item}" for item in self.api)
        if self.authentication:
            lines.append("AUTHENTICATION:")
            lines.extend(f"- {item}" for item in self.authentication)
        if self.authorization:
            lines.append("AUTHORIZATION:")
            lines.extend(f"- {item}" for item in self.authorization)
        if self.database:
            lines.append("DATABASE:")
            lines.extend(f"- {item}" for item in self.database)
        if self.data_models:
            lines.append("DATA MODELS:")
            lines.extend(f"- {item}" for item in self.data_models)
        if self.features:
            lines.append("FEATURES:")
            lines.extend(f"- {item}" for item in self.features)
        if self.testing:
            lines.append("TESTING:")
            lines.extend(f"- {item}" for item in self.testing)
        if self.deployment:
            lines.append("DEPLOYMENT:")
            lines.extend(f"- {item}" for item in self.deployment)
        if self.forbidden:
            lines.append("FORBIDDEN TECHNOLOGIES (DO NOT INTRODUCE UNDER ANY CIRCUMSTANCES):")
            lines.extend(f"- {item}" for item in self.forbidden)
        return "\n".join(lines)


# Canonical mappings for deduplication
CANONICAL_ALIASES: Dict[str, Tuple[str, str]] = {
    # alias_lower: (canonical_name, category_bucket)
    # Frontend
    "react": ("React.js", "frontend"),
    "react.js": ("React.js", "frontend"),
    "reactjs": ("React.js", "frontend"),
    "typescript": ("TypeScript", "frontend"),
    "ts": ("TypeScript", "frontend"),
    "next.js": ("Next.js", "frontend"),
    "nextjs": ("Next.js", "frontend"),
    "vue": ("Vue.js", "frontend"),
    "vue.js": ("Vue.js", "frontend"),
    "angular": ("Angular", "frontend"),
    "tailwind": ("Tailwind CSS", "frontend"),
    "tailwind css": ("Tailwind CSS", "frontend"),
    "css": ("CSS3", "frontend"),
    "html": ("HTML5", "frontend"),
    "redux": ("Redux", "frontend"),

    # Backend
    "node": ("Node.js", "backend"),
    "node.js": ("Node.js", "backend"),
    "nodejs": ("Node.js", "backend"),
    "express": ("Express.js", "backend"),
    "express.js": ("Express.js", "backend"),
    "expressjs": ("Express.js", "backend"),
    "fastapi": ("FastAPI", "backend"),
    "django": ("Django", "backend"),
    "flask": ("Flask", "backend"),
    "python": ("Python", "backend"),
    "laravel": ("Laravel", "backend"),
    "php": ("PHP", "backend"),
    "spring": ("Spring Boot", "backend"),
    "spring boot": ("Spring Boot", "backend"),
    "go": ("Golang", "backend"),
    "golang": ("Golang", "backend"),

    # API
    "rest": ("REST APIs", "api"),
    "rest api": ("REST APIs", "api"),
    "restful": ("REST APIs", "api"),
    "restful api": ("REST APIs", "api"),
    "rest apis": ("REST APIs", "api"),
    "graphql": ("GraphQL", "api"),
    "grpc": ("gRPC", "api"),

    # Auth & Permissions
    "jwt": ("JWT", "authentication"),
    "jwt authentication": ("JWT", "authentication"),
    "jwt auth": ("JWT", "authentication"),
    "json web token": ("JWT", "authentication"),
    "refresh token": ("Refresh Tokens", "authentication"),
    "refresh tokens": ("Refresh Tokens", "authentication"),
    "oauth": ("OAuth2", "authentication"),
    "oauth2": ("OAuth2", "authentication"),
    "rbac": ("Admin/User RBAC", "authorization"),
    "role-based access control": ("Admin/User RBAC", "authorization"),
    "admin and user role-based access control": ("Admin/User RBAC", "authorization"),
    "admin and user rbac": ("Admin/User RBAC", "authorization"),

    # Database
    "mongodb": ("MongoDB", "database"),
    "mongo": ("MongoDB", "database"),
    "mongoose": ("Mongoose", "database"),
    "postgresql": ("PostgreSQL", "database"),
    "postgres": ("PostgreSQL", "database"),
    "mysql": ("MySQL", "database"),
    "sqlite": ("SQLite", "database"),
    "redis": ("Redis", "database"),
    "dynamodb": ("DynamoDB", "database"),
    "supabase": ("Supabase", "database"),
    "prisma": ("Prisma", "database"),

    # Testing
    "jest": ("Jest", "testing"),
    "supertest": ("Supertest", "testing"),
    "pytest": ("Pytest", "testing"),
    "cypress": ("Cypress", "testing"),
    "playwright": ("Playwright", "testing"),
    "vitest": ("Vitest", "testing"),

    # Deployment
    "docker": ("Docker", "deployment"),
    "aws": ("AWS", "deployment"),
    "github actions": ("GitHub Actions", "deployment"),
    "ci/cd": ("CI/CD", "deployment"),
    "kubernetes": ("Kubernetes", "deployment"),
    "terraform": ("Terraform", "deployment"),
}


def normalize_job_requirements(
    job_description: str,
    analysis: Optional[Any] = None,
    job_title: str = "",
) -> NormalizedJobRequirements:
    """
    Normalizes extracted requirements into a single structured object.
    Deduplicates technology names, sorts into buckets, and identifies forbidden items.
    """
    norm = NormalizedJobRequirements()
    jd_lower = job_description.lower()

    if analysis:
        norm.category = getattr(analysis, "primary_category", "fullstack_web")
        norm.is_software = getattr(analysis, "is_software_engineering", True)
        norm.raw_skills = list(getattr(analysis, "required_skills", []) or [])
        norm.raw_tools = list(getattr(analysis, "required_tools", []) or [])

    # Collect all candidate terms from analysis and JD scan
    candidate_terms: Set[str] = set()
    for s in norm.raw_skills:
        candidate_terms.add(s.strip().lower())
    for t in norm.raw_tools:
        candidate_terms.add(t.strip().lower())

    # Identify negated tools using sentence-level context
    sentences = [s.strip() for s in re.split(r'(?:\.\s+|\n+|;\s*)', jd_lower) if s.strip()]
    NEGATION_WORDS = {"not", "don't", "do not", "avoid", "without", "never", "exclude", "instead", "forbidden", "unless"}

    def is_tool_negated(term: str) -> bool:
        escaped = re.escape(term.lower())
        term_sentences = [s for s in sentences if re.search(r'\b' + escaped + r'\b', s)]
        if not term_sentences:
            return False
        # If every sentence mentioning the term contains a negation word, it is negated
        return all(any(nw in s for nw in NEGATION_WORDS) for s in term_sentences)

    # Standard default forbidden list for fullstack MERN if not in JD
    all_known_techs = {
        "PostgreSQL", "Next.js", "Vue", "Django", "FastAPI",
        "GraphQL", "Redis", "Python", "Cypress", "Playwright",
        "Angular", "Laravel", "Ruby", "Flask", "Kubernetes"
    }

    # Bucket tracking sets
    fe_set: Set[str] = set()
    be_set: Set[str] = set()
    api_set: Set[str] = set()
    auth_set: Set[str] = set()
    perm_set: Set[str] = set()
    db_set: Set[str] = set()
    test_set: Set[str] = set()
    dep_set: Set[str] = set()
    explicit_forbidden: Set[str] = set()

    # Match aliases in JD
    for alias, (canon, b_cat) in CANONICAL_ALIASES.items():
        if re.search(r"\b" + re.escape(alias) + r"\b", jd_lower):
            if is_tool_negated(alias):
                explicit_forbidden.add(canon)
                continue
            if b_cat == "frontend":
                fe_set.add(canon)
            elif b_cat == "backend":
                be_set.add(canon)
            elif b_cat == "api":
                api_set.add(canon)
            elif b_cat == "authentication":
                auth_set.add(canon)
            elif b_cat == "authorization":
                perm_set.add(canon)
            elif b_cat == "database":
                db_set.add(canon)
            elif b_cat == "testing":
                test_set.add(canon)
            elif b_cat == "deployment":
                dep_set.add(canon)

    # Check for refresh tokens
    if re.search(r"\brefresh\s+tokens?\b", jd_lower):
        auth_set.add("Refresh Tokens")

    # Check for RBAC
    if re.search(r"\b(?:admin\s+(?:and|&)\s+user\s+)?rbac\b|\brole[- ]based\s+access\b", jd_lower):
        perm_set.add("Admin/User RBAC")

    # Extract data models if mentioned
    model_patterns = [
        r"\b(?:user|customer|subscription|product|order|invoice|account|role|payment)s?\b"
    ]
    found_models: Set[str] = set()
    for m in ["User", "Customer", "Subscription", "Product", "Order", "Account", "Invoice"]:
        if re.search(r"\b" + m.lower() + r"s?\b", jd_lower):
            found_models.add(f"{m}s")
    if not found_models and "fullstack" in norm.category:
        found_models = {"Users", "Customers", "Subscriptions"}

    # Extract features mentioned
    feature_kws = [
        ("SaaS dashboard", r"\bsaas\s+dashboard\b"),
        ("Interactive charts", r"\bcharts?\b"),
        ("Data tables", r"\btables?\b"),
        ("Search", r"\bsearch\b"),
        ("Filtering", r"\bfilters?|filtering\b"),
        ("Pagination", r"\bpagination\b"),
        ("Customer management", r"\bcustomer\s+management\b"),
        ("Subscription management", r"\bsubscription\s+management\b"),
        ("User management", r"\buser\s+management\b"),
        ("Responsive UI", r"\bresponsive\b"),
    ]
    found_features: List[str] = []
    for feat_name, feat_pat in feature_kws:
        if re.search(feat_pat, jd_lower):
            found_features.append(feat_name)

    # Populate forbidden list
    # Anything in all_known_techs that is NOT detected as requested is forbidden
    detected_allowed = (
        fe_set | be_set | api_set | auth_set | perm_set | db_set | test_set | dep_set
    )
    forbidden_list = list(explicit_forbidden)
    for forbidden_candidate in all_known_techs:
        if forbidden_candidate not in detected_allowed and forbidden_candidate not in forbidden_list:
            # Only add to forbidden if not mentioned positively in JD
            if not re.search(r"\b" + re.escape(forbidden_candidate.lower()) + r"\b", jd_lower):
                forbidden_list.append(forbidden_candidate)

    # Order and clean lists
    norm.frontend = sorted(list(fe_set))
    norm.backend = sorted(list(be_set))
    norm.api = sorted(list(api_set))
    norm.authentication = sorted(list(auth_set))
    norm.authorization = sorted(list(perm_set))
    norm.database = sorted(list(db_set))
    norm.testing = sorted(list(test_set))
    norm.deployment = sorted(list(dep_set))
    norm.data_models = sorted(list(found_models))
    norm.features = found_features or ["Core Application Workflows", "Responsive UI", "Secure API Endpoints"]
    norm.forbidden = sorted(forbidden_list)

    return norm
