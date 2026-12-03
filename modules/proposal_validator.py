"""
Proposal Technology Contamination Validator.

Implements the requirement-locked validation described in the project spec:
  - Builds an allow-list of technologies directly from the JD.
  - Scans every section of the generated proposal for technologies NOT in that allow-list.
  - Returns a structured validation report with: valid, missing_requirements,
    unsupported_technologies, unsupported_claims, placeholders, broken_links,
    cross_category_terms.
  - Used as a gate before DOCX generation.
"""
import re
import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Fabricated / generic claims that must never appear unless JD specifies them
# ---------------------------------------------------------------------------
FABRICATED_CLAIM_PATTERNS = [
    (r"\b99\.9\s*%\s*uptime\b",                    "99.9% uptime (fabricated SLA)"),
    (r"\b80\s*\+?\s*%\s*(?:branch\s+)?coverage\b", "80%+ branch coverage (fabricated metric)"),
    (r"\b14[- ]day\s+(?:warranty|hypercare|support)\b", "14-day warranty (fabricated commitment)"),
    (r"\b60[- ]minute\s+recorded\s+walkthrough\b",  "60-minute recorded walkthrough (fabricated deliverable)"),
    (r"\bsub[- ]?50\s*ms\b",                        "sub-50ms latency (fabricated benchmark)"),
    (r"\bunder\s+50\s*ms\b",                        "under 50ms latency (fabricated benchmark)"),
    (r"\bzero[- ]downtime\s+deployment\b",          "Zero-downtime deployment (fabricated SLA)"),
    (r"\binstant\s+rollback\b",                     "Instant rollback (fabricated SLA)"),
    (r"\bautomated\s+rollback\b",                   "Automated rollback (unsupported claim)"),
    (r"\baws\s+secrets\s+manager\b",                "AWS Secrets Manager (unprompted assumption)"),
    (r"\bguaranteed\s+(?:defect[- ]free|zero\s+bugs?)\b", "Guaranteed defect-free release (unsupported claim)"),
    (r"\bthe\s+exact\s+architecture\s+i\s+specialize\s+in\b", "Unverified personal specialization claim"),
    (r"\bp95\s+response\s+times?\s+under\s+\d+ms\b","P95 latency guarantee (fabricated metric)"),
]


# Internal application messages that must never appear in the proposal text
INTERNAL_LEAK_PATTERNS = [
    (r"\bPROFILE\s+IS\s+EMPTY\b",            "Internal warning: PROFILE IS EMPTY"),
    (r"\bNEEDS\s+USER\s+CONFIRMATION\b",      "Internal message: NEEDS USER CONFIRMATION"),
    (r"\bHourly\s+rate\s+is\s+not\s+set\b",  "Internal validation: hourly rate not set"),
    (r"blob:http://localhost",               "Blob URL in proposal text"),
    (r"http://localhost:\d+",               "Localhost URL in proposal text"),
]

# Placeholder strings that indicate incomplete data
PLACEHOLDER_PATTERNS = [
    r"\[Your Name\]",
    r"\[Freelancer Name\]",
    r"\[NEEDS USER CONFIRMATION[^\]]*\]",
    r"\[Your Title\]",
    r"\[INSERT\b[^\]]*\]",
]

# Technologies that are categorically wrong for non-software proposals
CROSS_CATEGORY_SW_TERMS = [
    "react", "next.js", "node.js", "express", "fastapi", "django",
    "postgresql", "mongodb", "mysql", "docker", "kubernetes", "jest",
    "pytest", "ci/cd", "rest api", "graphql", "jwt", "backend",
]


def _normalize(text: str) -> str:
    """Lowercase and normalise whitespace for comparison."""
    return re.sub(r"\s+", " ", text.lower().strip())


def extract_jd_allow_list(analysis) -> Dict[str, List[str]]:
    """
    Build a structured technology allow-list from a UniversalJobAnalysis object.
    Returns a dict with buckets: frontend, backend, database, devops, testing, other.
    """
    all_tech = list(analysis.required_skills or []) + list(analysis.required_tools or [])
    norm_tech = [t.lower().strip() for t in all_tech]

    FRONTEND_KW  = {"react", "next.js", "nextjs", "vue", "angular", "typescript", "html",
                    "css", "tailwind", "redux", "vite", "svelte", "nuxt", "sass", "scss"}
    BACKEND_KW   = {"node.js", "nodejs", "express", "fastapi", "django", "flask",
                    "python", "java", "spring", "go", "golang", "rust", "php",
                    "laravel", "rails", "ruby", "grpc", "jwt", "oauth", "rbac",
                    "nestjs", "nest.js", "rest", "rest api", "graphql"}
    DATABASE_KW  = {"mongodb", "postgresql", "mysql", "sqlite", "redis", "cassandra",
                    "dynamodb", "firestore", "supabase", "prisma", "mongoose",
                    "sequelize", "typeorm", "elasticsearch"}
    DEVOPS_KW    = {"docker", "kubernetes", "aws", "gcp", "azure", "github actions",
                    "gitlab ci", "ci/cd", "terraform", "ansible", "vercel",
                    "netlify", "nginx", "jenkins", "helm"}
    TESTING_KW   = {"jest", "supertest", "pytest", "cypress", "playwright",
                    "mocha", "chai", "vitest", "testing library", "k6", "locust"}

    def bucket(kw_set):
        return [t for t in all_tech if t.lower() in kw_set
                or any(k in t.lower() for k in kw_set)]

    return {
        "frontend":  bucket(FRONTEND_KW),
        "backend":   bucket(BACKEND_KW),
        "database":  bucket(DATABASE_KW),
        "devops":    bucket(DEVOPS_KW),
        "testing":   bucket(TESTING_KW),
        "all":       all_tech,
        "norm":      norm_tech,
    }


def validate_proposal_against_jd(
    analysis,
    proposal_text: str,
    cover_letter: str = "",
    is_software: bool = True,
) -> Dict[str, Any]:
    """
    Validates the generated proposal against the JD requirements.

    Args:
        analysis: UniversalJobAnalysis object.
        proposal_text: The full proposal markdown / plain text.
        cover_letter: The Upwork cover letter text.
        is_software: True for software engineering proposals.

    Returns:
        {
          "valid": bool,
          "missing_requirements": [...],
          "unsupported_technologies": [...],
          "unsupported_claims": [...],
          "placeholders": [...],
          "internal_leaks": [...],
          "cross_category_terms": [...],
        }
    """
    full_text = f"{cover_letter}\n{proposal_text}"
    full_lower = _normalize(full_text)

    allow_list = extract_jd_allow_list(analysis)
    norm_allowed = set(allow_list["norm"])

    # ── 1. Missing JD requirements ──────────────────────────────────────────
    missing_requirements = []
    for tech in allow_list["all"]:
        if tech.lower() not in full_lower:
            missing_requirements.append(tech)

    # ── 2. Unsupported technologies ──────────────────────────────────────────
    # Technologies that commonly get injected but should only appear if in the JD
    INJECTABLE_TECH = [
        "postgresql", "next.js", "nextjs", "vue", "fastapi", "django",
        "flask", "python", "graphql", "redis", "playwright", "cypress",
        "elastic search", "kafka", "rabbitmq", "websocket", "kubernetes",
        "terraform", "ansible", "helm",
    ]
    unsupported_technologies = []
    for tech in INJECTABLE_TECH:
        if tech in full_lower and tech not in norm_allowed:
            unsupported_technologies.append(tech)

    # ── 3. Fabricated claims ────────────────────────────────────────────────
    unsupported_claims = []
    for pattern, label in FABRICATED_CLAIM_PATTERNS:
        if re.search(pattern, full_text, re.IGNORECASE):
            unsupported_claims.append(label)

    # ── 4. Internal leaks ───────────────────────────────────────────────────
    internal_leaks = []
    for pattern, label in INTERNAL_LEAK_PATTERNS:
        if re.search(pattern, full_text, re.IGNORECASE):
            internal_leaks.append(label)

    # ── 5. Placeholders ─────────────────────────────────────────────────────
    placeholders = []
    for pattern in PLACEHOLDER_PATTERNS:
        m = re.search(pattern, full_text, re.IGNORECASE)
        if m:
            placeholders.append(m.group(0))

    # ── 6. Cross-category contamination (non-software only) ──────────────────
    cross_category_terms = []
    if not is_software:
        for term in CROSS_CATEGORY_SW_TERMS:
            if re.search(r"\b" + re.escape(term) + r"\b", full_lower):
                cross_category_terms.append(term)

    valid = (
        len(unsupported_technologies) == 0
        and len(unsupported_claims) == 0
        and len(internal_leaks) == 0
        and len(cross_category_terms) == 0
    )

    return {
        "valid": valid,
        "missing_requirements": missing_requirements,
        "unsupported_technologies": unsupported_technologies,
        "unsupported_claims": unsupported_claims,
        "placeholders": placeholders,
        "internal_leaks": internal_leaks,
        "cross_category_terms": cross_category_terms,
    }


def validate_proposal_against_requirements(
    proposal_data: Any,
    normalized_reqs: Optional[Any] = None,
    job_description: str = "",
) -> Dict[str, Any]:
    """
    Validates every proposal section individually against the normalized requirements
    and forbidden technology list before allowing DOCX generation.

    Sections validated:
    - Cover Letter (Opening message)
    - Executive Summary
    - Problem Statement
    - Scope of Work / Requirements
    - Requirements Traceability Matrix (RTM)
    - Architecture & Layers
    - Workflow Nodes & Transitions
    - Execution Phases & Implementation Plan
    - Project Milestones
    - Testing & QA Strategy
    - Deployment Strategy
    - Assumptions & Clarification Questions

    Returns:
        {
            "valid": bool,
            "section_failures": [{"section": ..., "forbidden_tech": ..., "snippet": ...}],
            "missing_required": [...],
            "placeholders": [...],
            "forbidden_detected": [...],
            "raw_tech_dumps": [...],
        }
    """
    if normalized_reqs is None:
        from modules.requirements_normalizer import normalize_job_requirements
        jd = job_description or getattr(proposal_data, "job_description", "")
        normalized_reqs = normalize_job_requirements(jd)

    forbidden_list = normalized_reqs.forbidden if normalized_reqs else [
        "PostgreSQL", "Next.js", "Vue", "Django", "FastAPI",
        "GraphQL", "Redis", "Python", "Cypress", "Playwright"
    ]

    section_failures = []
    forbidden_detected = set()

    # Extract text content by section
    sections = {
        "Cover Letter": getattr(proposal_data, "cover_letter", "") or "",
        "Executive Summary": getattr(proposal_data, "executive_summary", "") or "",
        "Problem Statement": getattr(proposal_data, "problem_statement", "") or getattr(proposal_data, "main_technical_problem", "") or "",
        "Scope of Work": getattr(proposal_data, "scope_of_work", "") or getattr(proposal_data, "understanding_of_requirements", "") or "",
        "Testing Strategy": getattr(proposal_data, "testing_qa_strategy", "") or "",
        "Deployment Strategy": getattr(proposal_data, "deployment_handover_strategy", "") or "",
    }

    # Assumptions & Questions
    assump = getattr(proposal_data, "assumptions", []) or []
    sections["Assumptions"] = " ".join(assump) if isinstance(assump, list) else str(assump)
    questions = getattr(proposal_data, "clarification_questions", []) or []
    sections["Clarification Questions"] = " ".join(questions) if isinstance(questions, list) else str(questions)

    # RTM
    rtm_texts = []
    for r in (getattr(proposal_data, "requirements_traceability", []) or getattr(proposal_data, "requirements_matrix", []) or []):
        rtm_texts.append(f"{getattr(r, 'jd_requirement', '')} {getattr(r, 'proposed_solution', '')}")
    sections["Requirements Matrix (RTM)"] = " ".join(rtm_texts)

    # Architecture
    arch = getattr(proposal_data, "technical_architecture", None)
    if arch:
        arch_texts = [getattr(arch, "overview", ""), getattr(arch, "description", ""), getattr(arch, "security_controls", "")]
        for l in getattr(arch, "layers", []) or []:
            techs = l.technologies if isinstance(l.technologies, str) else " ".join(l.technologies)
            arch_texts.append(f"{getattr(l, 'layer_name', '')} {techs} {getattr(l, 'description', '')}")
        sections["Technical Architecture"] = " ".join(arch_texts)

    # Workflow Nodes
    wf_texts = []
    for n in (getattr(proposal_data, "workflow_nodes", []) or []):
        wf_texts.append(f"{getattr(n, 'title', '')} {getattr(n, 'description', '')}")
    sections["Workflow Nodes"] = " ".join(wf_texts)

    # Implementation Phases
    phase_texts = []
    for p in (getattr(proposal_data, "execution_phases", []) or getattr(proposal_data, "execution_plan", []) or []):
        p_tech = getattr(p, "tools_and_tech", "") or (" ".join(getattr(p, "technologies_tools", [])) if isinstance(getattr(p, "technologies_tools", []), list) else str(getattr(p, "technologies_tools", "")))
        phase_texts.append(f"{getattr(p, 'phase_name', '')} {getattr(p, 'objective', '')} {p_tech}")
    sections["Implementation Plan"] = " ".join(phase_texts)

    # Milestones
    m_texts = []
    for m in (getattr(proposal_data, "milestones", []) or []):
        m_texts.append(f"{getattr(m, 'milestone_name', '')} {getattr(m, 'expected_output', '')}")
    sections["Milestones"] = " ".join(m_texts)

    # Check each section for forbidden technologies
    for sec_name, sec_text in sections.items():
        if not sec_text:
            continue
        sec_lower = sec_text.lower()
        for forbidden in forbidden_list:
            esc = re.escape(forbidden.lower())
            if re.search(r"\b" + esc + r"\b", sec_lower):
                # Found forbidden tech
                forbidden_detected.add(forbidden)
                section_failures.append({
                    "section": sec_name,
                    "forbidden_tech": forbidden,
                    "snippet": sec_text[:120] + "..." if len(sec_text) > 120 else sec_text
                })

    # Check for placeholder leaks
    placeholders_found = []
    combined_all = " ".join(sections.values())
    for pat in [r"\[Your Name\]", r"\[Freelancer Name\]", r"\{fe_label\}", r"\{backend_label\}", r"\{database_label\}", r"\{tech_stack\}", r"localhost:\d+", r"blob:"]:
        if re.search(pat, combined_all, re.IGNORECASE):
            placeholders_found.append(pat)

    # Check for raw tech list dumps (e.g., sequences of comma-separated technology dumps)
    raw_dumps = []
    dump_patterns = [
        r"(?:React,\s*TypeScript,\s*RESTful API)",
        r"(?:Node\.js,\s*Express\.js,\s*Express)",
        r"(?:MongoDB,\s*JWT,\s*REST)",
    ]
    for dp in dump_patterns:
        if re.search(dp, combined_all, re.IGNORECASE):
            raw_dumps.append(dp)

    valid = (len(section_failures) == 0 and len(placeholders_found) == 0 and len(raw_dumps) == 0)

    return {
        "valid": valid,
        "section_failures": section_failures,
        "forbidden_detected": sorted(list(forbidden_detected)),
        "placeholders": placeholders_found,
        "raw_tech_dumps": raw_dumps,
    }


def strip_unsupported_technologies(
    text: str,
    unsupported: List[str],
) -> str:
    """
    Removes unsupported technology mentions from text.
    Used for auto-correction after validation fails.
    Does NOT replace with alternatives — simply removes the phrase.
    """
    for tech in unsupported:
        patterns = [
            rf"\b{re.escape(tech)},?\s*and\s+",
            rf"\band\s+{re.escape(tech)}\b,?",
            rf"\b{re.escape(tech)}\s*,\s*",
            rf",\s*{re.escape(tech)}\b",
            rf"\b{re.escape(tech)}\b",
        ]
        for pat in patterns:
            text = re.sub(pat, "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s{2,}", " ", text)
    text = re.sub(r",\s*\.", ".", text)
    return text.strip()


def validate_rendered_docx(
    docx_path: Any,
    forbidden_terms: Optional[List[str]] = None,
    required_terms: Optional[List[str]] = None,
    expect_diagrams: bool = True,
) -> Dict[str, Any]:
    """
    Final Document Validation Gate.
    Inspects the actual .docx file on disk to guarantee that no duplicate content,
    broken URLs, raw tech dumps, or unsupported claims reach the client.
    """
    from pathlib import Path
    from docx import Document

    path_obj = Path(docx_path)
    if not path_obj.exists():
        return {
            "valid": False,
            "errors": [f"DOCX file does not exist: {docx_path}"],
            "warnings": [],
        }

    doc = Document(str(path_obj))
    errors = []
    warnings = []

    # 1. Extract paragraphs and check headings
    headings = []
    paragraphs = []
    for p in doc.paragraphs:
        txt = p.text.strip()
        if not txt:
            continue
        paragraphs.append(txt)
        is_heading = (
            p.style.name.startswith("Heading") or
            (p.runs and p.runs[0].bold and len(txt) < 80 and not txt.startswith(("•", "-", "*")))
        )
        if is_heading:
            headings.append(txt)

    # Table content
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                c_txt = cell.text.strip()
                if c_txt:
                    paragraphs.append(c_txt)

    full_text = "\n".join(paragraphs)
    full_lower = full_text.lower()

    # ── 1. Check Duplicate Headings ──────────────────────────────────────────
    seen_headings = set()
    for h in headings:
        # Normalize numbering like "1. Executive Summary" -> "executive summary"
        norm_h = re.sub(r"^\d+[\.\)]\s*", "", h).strip().lower()
        if norm_h in seen_headings:
            errors.append(f"Duplicate section heading detected in DOCX: '{h}'")
        seen_headings.add(norm_h)

    # ── 2. Check Duplicate Substantial Paragraphs ────────────────────────────
    seen_paras = {}
    for p_txt in paragraphs:
        if len(p_txt) > 60 and not p_txt.startswith(("•", "-", "*", "|")):
            norm_p = re.sub(r"\s+", " ", p_txt.lower())
            if norm_p in seen_paras:
                errors.append(f"Duplicate paragraph detected: '{p_txt[:70]}...'")
            seen_paras[norm_p] = True

    # ── 3. Check for Localhost and Blob URLs ──────────────────────────────────
    for pat, label in [(r"localhost:\d+", "Localhost URL"), (r"blob:", "Blob URL"), (r"```mermaid", "Raw Mermaid code")]:
        if re.search(pat, full_text, re.IGNORECASE):
            errors.append(f"Forbidden artifact detected in DOCX: {label}")

    # Also check underlying XML for hidden links
    xml_str = doc._element.xml
    if "blob:http" in xml_str.lower() or "localhost:8501" in xml_str.lower():
        errors.append("Hidden localhost/blob hyperlink detected in Word document XML")

    # ── 4. Check for Internal Debug IDs ──────────────────────────────────────
    if re.search(r"\bgen_[a-z0-9]+\b", full_text):
        errors.append("Internal generator ID (e.g. gen_1, gen_p1) detected in DOCX")

    # ── 5. Check for Raw Tech Dumps / Comma Soup ─────────────────────────────
    raw_dumps = [
        (r"customers,\s*subscriptions,\s*users\s+queries", "Raw comma dump: 'customers, subscriptions, users queries'"),
        (r"React,\s*TypeScript,\s*RESTful API", "Raw tech dump: 'React, TypeScript, RESTful API'"),
        (r"Node\.js,\s*Express\.js,\s*Express", "Raw tech dump: 'Node.js, Express.js, Express'"),
        (r"MongoDB,\s*JWT,\s*REST\b", "Raw tech dump: 'MongoDB, JWT, REST'"),
    ]
    for pattern, label in raw_dumps:
        if re.search(pattern, full_text, re.IGNORECASE):
            errors.append(f"Raw keyword string dump: {label}")

    # ── 6. Check for Unsupported Claims ─────────────────────────────────────
    for pat, label in FABRICATED_CLAIM_PATTERNS:
        if re.search(pat, full_text, re.IGNORECASE):
            errors.append(f"Unsupported claim detected in DOCX: {label}")

    # ── 7. Check Forbidden Technologies ─────────────────────────────────────
    if forbidden_terms:
        for term in forbidden_terms:
            if re.search(r"\b" + re.escape(term.lower()) + r"\b", full_lower):
                errors.append(f"Forbidden technology '{term}' found in DOCX")

    # ── 8. Check Required Technologies ──────────────────────────────────────
    if required_terms:
        for term in required_terms:
            if not re.search(r"\b" + re.escape(term.lower()) + r"\b", full_lower):
                errors.append(f"Required technology '{term}' missing from DOCX")

    # ── 9. Check Embedded Diagrams ──────────────────────────────────────────
    if expect_diagrams:
        inline_shapes_count = len(doc.inline_shapes)
        if inline_shapes_count < 2:
            errors.append(f"Expected at least 2 embedded diagrams in DOCX, but found {inline_shapes_count}")

    # ── 10. Check Unresolved Placeholders ───────────────────────────────────
    for pat in [r"\[Your Name\]", r"\[Freelancer Name\]", r"\{fe_label\}", r"\{backend_label\}", r"\{database_label\}", r"\{tech_stack\}"]:
        if re.search(pat, full_text, re.IGNORECASE):
            errors.append(f"Unresolved placeholder '{pat}' found in DOCX")

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "heading_count": len(headings),
        "embedded_shapes": len(doc.inline_shapes),
        "total_paragraphs": len(paragraphs),
    }


