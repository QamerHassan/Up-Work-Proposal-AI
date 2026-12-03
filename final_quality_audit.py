"""
FINAL REAL-OUTPUT QUALITY AUDIT
================================
Generates fresh DOCX proposals for all 5 categories, extracts and inspects
actual document content — not just test results — and reports every issue found.

Checks performed per document:
  A. Duplicate headings
  B. Duplicate substantial paragraphs (>60 chars)
  C. Duplicate clarification questions
  D. Forbidden / cross-category technologies
  E. Invented credentials, performance metrics, guarantees
  F. Internal IDs, debug artifacts, raw code blocks
  G. Placeholder leaks (name, rate, portfolio, availability)
  H. Broken localhost / blob URLs
  I. Diagram physically embedded in DOCX package (zip inspection)
  J. RTM table — each row has a genuinely distinct solution column
  K. Cover letter conciseness (≤ 280 words)
  L. Raw technology string dumps
  M. Internal debug IDs
  N. Document structural completeness
  O. Unfilled bracket tokens
"""

import sys, os, re, zipfile, json
from pathlib import Path
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.workflow_generator import WorkflowGeneratorEngine
from modules.generate_docx import create_complete_proposal_docx
from docx import Document

OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

PASS = "[PASS]"
FAIL = "[FAIL]"
WARN = "[WARN]"

SEP = "=" * 78

TESTS = [
    {
        "id": 1,
        "name": "MERN SaaS Customer Management Dashboard",
        "job_title": "Full-Stack MERN Developer for SaaS Dashboard",
        "client_name": "Alex",
        "jd": """
Full-Stack MERN Developer Needed for SaaS Customer Management Dashboard

Build a SaaS customer management dashboard using React.js and TypeScript.
Backend must use Node.js and Express.js with REST APIs.
Authentication must use JWT access tokens and refresh tokens with Admin and User RBAC.
Database must be MongoDB with schemas for Users, Customers, and Subscriptions.
Features: interactive charts, searchable and filterable data tables, and pagination.
Testing: unit and integration tests using Jest and Supertest.
Deployment: Docker containerization, AWS hosting, and GitHub Actions CI/CD.
Do not introduce Next.js, Django, FastAPI, PostgreSQL, Vue, or Python.
""",
        "required": ["React", "TypeScript", "Node.js", "Express", "MongoDB", "JWT", "RBAC", "Jest", "Supertest", "Docker", "AWS", "GitHub Actions"],
        "forbidden": ["PostgreSQL", "Next.js", "Vue", "FastAPI", "Django", "Python", "GraphQL", "Redis", "Playwright", "Cypress"],
        "docx_file": "audit_1_mern_saas.docx",
    },
    {
        "id": 2,
        "name": "WordPress / WooCommerce E-Commerce",
        "job_title": "WordPress Developer for WooCommerce Store",
        "client_name": "Sarah",
        "jd": """
WordPress Developer Needed for E-Commerce Website

We need an experienced WordPress developer to build a WooCommerce e-commerce store.
Requirements:
- WordPress and WooCommerce
- Elementor page builder
- Custom theme development
- Product catalog and checkout
- Payment integration with Stripe and PayPal
- PHP and MySQL backend customization
- Mobile responsive and performance optimization
""",
        "required": ["WordPress", "WooCommerce", "PHP", "MySQL", "Stripe"],
        "forbidden": ["MongoDB", "Node.js", "Express", "JWT", "RBAC", "Jest", "Supertest", "FastAPI", "Django", "PostgreSQL"],
        "docx_file": "audit_2_wordpress.docx",
    },
    {
        "id": 3,
        "name": "TradeStation EasyLanguage & Python — Algorithmic Trading",
        "job_title": "EasyLanguage & Python Algorithmic Trading Developer",
        "client_name": "James",
        "jd": """
TradeStation EasyLanguage and Python Developer — Algorithmic Trading System

We need an EasyLanguage developer familiar with TradeStation to build an automated
trading system with Python data analysis.
Requirements:
- TradeStation platform
- EasyLanguage strategy development
- Python data models and statistical backtesting
- Broker SIM execution and order acknowledgment
- State reconciliation against broker positions
- Error recovery and risk controls
""",
        "required": ["TradeStation", "EasyLanguage", "Python"],
        "forbidden": ["WordPress", "WooCommerce", "React", "MongoDB", "PostgreSQL", "Express", "Jest", "Supertest", "JWT"],
        "docx_file": "audit_3_tradestation.docx",
    },
    {
        "id": 4,
        "name": "React / Node.js AWS DevOps",
        "job_title": "Senior Full-Stack & AWS DevOps Engineer",
        "client_name": "Michael",
        "jd": """
Senior Full-Stack & AWS DevOps Engineer

Looking for an engineer to build and deploy a React and Node.js microservice
architecture on AWS.
Requirements:
- React frontend with Vite
- Node.js and Express backend API
- Docker containerization
- Terraform Infrastructure as Code
- AWS ECS Fargate, ALB, Route53, and S3
- GitHub Actions automated CI/CD pipeline
""",
        "required": ["React", "Node.js", "AWS", "Docker", "Terraform", "GitHub Actions"],
        "forbidden": ["WordPress", "WooCommerce", "ServiceNow", "EasyLanguage", "Django", "FastAPI"],
        "docx_file": "audit_4_aws_devops.docx",
    },
    {
        "id": 5,
        "name": "ServiceNow Development",
        "job_title": "ServiceNow Developer — ITSM & Flow Designer",
        "client_name": "Rachel",
        "jd": """
ServiceNow Developer — ITSM & Automation

We need an experienced ServiceNow developer to implement ITSM workflows,
automate service operations using Flow Designer, and integrate third-party
systems via IntegrationHub.
Requirements:
- ServiceNow ITSM incident, change, and request workflows
- Flow Designer automation flows
- IntegrationHub spoke configuration
- Script Includes and Business Rules (server-side JavaScript)
- Service Catalog items with client scripts
- Update Set packaging and deployment
""",
        "required": ["ServiceNow", "ITSM", "Flow Designer", "IntegrationHub"],
        "forbidden": ["WordPress", "WooCommerce", "React", "MongoDB", "EasyLanguage", "TradeStation", "Jest"],
        "docx_file": "audit_5_servicenow.docx",
    },
]

INVENTED_CLAIM_PATTERNS = [
    (r"\b99\.?\d*%\s*(?:uptime|availability|sla)\b", "SLA/uptime guarantee"),
    (r"\b(?:14|30|60|90)[- ]day\s*(?:money[\s-]back|guarantee|warranty)\b", "warranty guarantee"),
    (r"\bsub[- ]?50\s*ms\b", "sub-50ms latency claim"),
    (r"\bautomated\s+rollback\b", "automated rollback claim"),
    (r"\bzero[- ]downtime\s+deploy", "zero-downtime deploy claim"),
    (r"github\.com/[a-z0-9_-]+/[a-z0-9_-]+", "invented GitHub repo URL"),
    (r"\$\d+(?:,\d{3})*(?:\.\d{2})?\s*(?:per\s+hour|\/hr|\/hour|hourly)", "hardcoded hourly rate"),
    (r"aws\s+secrets\s+manager\b", "AWS Secrets Manager (not in JD)"),
]

PLACEHOLDER_PATTERNS = [
    (r"\[your name\]", "[Your Name]"),
    (r"\[freelancer name\]", "[Freelancer Name]"),
    (r"\[your title\]", "[Your Title]"),
    (r"\[portfolio\]", "[Portfolio]"),
    (r"\[github\]", "[GitHub]"),
    (r"\[hourly rate\]", "[Hourly Rate]"),
    (r"\[your rate\]", "[Your Rate]"),
    (r"\[availability\]", "[Availability]"),
    (r"\{fe_label\}", "{fe_label}"),
    (r"\{backend_label\}", "{backend_label}"),
    (r"\{database_label\}", "{database_label}"),
    (r"\{tech_stack\}", "{tech_stack}"),
    (r"\bdavid miller\b", "david miller (test placeholder name)"),
]

RAW_DUMP_PATTERNS = [
    (r"React,\s*TypeScript,\s*RESTful API", "React,TypeScript,RESTful API dump"),
    (r"Node\.js,\s*Express\.js,\s*Express", "Node.js,Express.js,Express dump"),
    (r"MongoDB,\s*JWT,\s*REST\b", "MongoDB,JWT,REST dump"),
    (r"customers,\s*subscriptions,\s*users\s+queries", "customers,subscriptions,users queries dump"),
]


def extract_docx_content(docx_path):
    doc = Document(str(docx_path))
    paragraphs, headings, tables_text = [], [], []

    for p in doc.paragraphs:
        t = p.text.strip()
        if not t:
            continue
        paragraphs.append(t)
        is_h = (
            p.style.name.startswith("Heading") or
            (p.runs and p.runs[0].bold and len(t) < 80 and not t.startswith(("*", "-", "•", "|")))
        )
        if is_h:
            headings.append(t)

    for tbl in doc.tables:
        for row in tbl.rows:
            row_data = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if row_data:
                tables_text.append(" | ".join(row_data))
                for cell in row.cells:
                    ct = cell.text.strip()
                    if ct:
                        paragraphs.append(ct)

    full_text = "\n".join(paragraphs)
    return paragraphs, tables_text, headings, full_text, doc


def check_diagram_embedded(docx_path):
    try:
        with zipfile.ZipFile(str(docx_path), "r") as z:
            media_files = [n for n in z.namelist() if n.startswith("word/media/")]
        return len(media_files), media_files
    except Exception as e:
        return 0, [f"ERROR: {e}"]


def rtm_rows_from_tables(tables_text):
    rtm = []
    for row in tables_text:
        parts = [p.strip() for p in row.split("|") if p.strip()]
        if len(parts) >= 3:
            first = parts[0].lower()
            # Skip header rows
            if any(h in first for h in ["client req", "requirement", "proposed", "phase", "deliverable", "acceptance"]):
                continue
            rtm.append(parts)
    return rtm


def audit_document(test, cpd, docx_path):
    results = []
    issues = []

    def record(label, status, detail=""):
        results.append({"label": label, "status": status, "detail": detail})
        if status == FAIL:
            issues.append(f"{label}: {detail}")

    paragraphs, tables_text, headings, full_text, doc = extract_docx_content(docx_path)
    full_lower = full_text.lower()
    cover_letter = getattr(cpd, "cover_letter", "")
    cl_words = len(cover_letter.split())

    # A. Duplicate headings
    norm_headings = [re.sub(r"^\d+[\.\)]\s*", "", h).strip().lower() for h in headings]
    dup_heads = [h for h, c in Counter(norm_headings).items() if c > 1]
    if dup_heads:
        record("A. Duplicate headings", FAIL, f"Found: {dup_heads}")
    else:
        record("A. Duplicate headings", PASS, f"{len(headings)} unique headings")

    # B. Duplicate substantial paragraphs
    long_paras = [p for p in paragraphs if len(p) > 70 and not p.startswith(("*", "-", "•", "|"))]
    norm_paras = [re.sub(r"\s+", " ", p.lower()) for p in long_paras]
    dup_paras = [p for p, c in Counter(norm_paras).items() if c > 1]
    if dup_paras:
        record("B. Duplicate paragraphs", FAIL, f"{len(dup_paras)} duplicate(s). First: '{dup_paras[0][:80]}...'")
    else:
        record("B. Duplicate paragraphs", PASS, f"{len(long_paras)} substantial paragraphs, all unique")

    # C. Duplicate clarification questions
    questions = [p for p in paragraphs if "?" in p and len(p) > 20]
    norm_q = [re.sub(r"\s+", " ", q.lower()) for q in questions]
    dup_q = [q for q, c in Counter(norm_q).items() if c > 1]
    if dup_q:
        record("C. Duplicate questions", FAIL, f"{len(dup_q)} dupes: '{dup_q[0][:70]}...'")
    else:
        record("C. Duplicate questions", PASS, f"{len(questions)} questions, all unique")

    # D. Required technologies present
    missing = [t for t in test["required"] if not re.search(r"\b" + re.escape(t.lower()) + r"\b", full_lower)]
    if missing:
        record("D. Required technologies", FAIL, f"Missing: {missing}")
    else:
        record("D. Required technologies", PASS, f"All {len(test['required'])} required terms present")

    # E. Forbidden technologies
    leaked = [t for t in test["forbidden"] if re.search(r"\b" + re.escape(t.lower()) + r"\b", full_lower)]
    if leaked:
        record("E. Forbidden technologies", FAIL, f"Leaked: {leaked}")
    else:
        record("E. Forbidden technologies", PASS, f"All {len(test['forbidden'])} forbidden terms absent")

    # F. Invented claims
    bad_claims = []
    for pat, label in INVENTED_CLAIM_PATTERNS:
        if re.search(pat, full_text, re.IGNORECASE):
            bad_claims.append(label)
    if bad_claims:
        record("F. Invented claims/metrics", WARN, f"Possible: {bad_claims}")
    else:
        record("F. Invented claims/metrics", PASS, "No fabricated guarantees or metrics")

    # G. Placeholder leaks
    found_ph = []
    for pat, label in PLACEHOLDER_PATTERNS:
        if re.search(pat, full_text, re.IGNORECASE):
            found_ph.append(label)
    if found_ph:
        record("G. Placeholder leaks", FAIL, f"Found: {found_ph}")
    else:
        record("G. Placeholder leaks", PASS, "No unfilled placeholders")

    # H. Localhost/Blob URLs
    url_issues = []
    if re.search(r"localhost:\d+", full_text):
        url_issues.append("localhost URL in text")
    if re.search(r"blob:", full_text, re.IGNORECASE):
        url_issues.append("blob: URL in text")
    xml_raw = doc._element.xml.lower()
    if "localhost:8501" in xml_raw:
        url_issues.append("localhost:8501 in XML")
    if "blob:http" in xml_raw:
        url_issues.append("blob:http in XML")
    if url_issues:
        record("H. Localhost/Blob URLs", FAIL, f"Found: {url_issues}")
    else:
        record("H. Localhost/Blob URLs", PASS, "No localhost or blob URLs")

    # I. Diagram embedding
    media_count, media_files = check_diagram_embedded(docx_path)
    inline_count = len(doc.inline_shapes)
    if media_count >= 2 and inline_count >= 2:
        record("I. Diagrams embedded", PASS, f"{media_count} image files in package, {inline_count} inline shapes")
    elif media_count >= 1:
        record("I. Diagrams embedded", WARN, f"{media_count} media file(s) but only {inline_count} inline shapes")
    else:
        record("I. Diagrams embedded", FAIL, "No image files in DOCX package")

    # J. RTM row uniqueness
    rtm_rows = rtm_rows_from_tables(tables_text)
    if rtm_rows:
        solutions = [r[1] if len(r) > 1 else r[0] for r in rtm_rows]
        norm_sol = [re.sub(r"\s+", " ", s.lower()) for s in solutions]
        dup_sol = [s for s, c in Counter(norm_sol).items() if c > 1]
        if dup_sol:
            record("J. RTM row uniqueness", FAIL, f"{len(dup_sol)} duplicate solution(s): '{dup_sol[0][:70]}...'")
        else:
            record("J. RTM row uniqueness", PASS, f"{len(rtm_rows)} RTM rows, all solution cells distinct")
    else:
        record("J. RTM row uniqueness", WARN, "No RTM rows parsed from tables")

    # K. Cover letter conciseness
    if cl_words == 0:
        record("K. Cover letter length", FAIL, "Cover letter is empty")
    elif cl_words <= 280:
        record("K. Cover letter length", PASS, f"{cl_words} words — within limit")
    else:
        record("K. Cover letter length", WARN, f"{cl_words} words — exceeds 280 word guideline")

    # L. Raw tech dumps
    dumps = []
    for pat, label in RAW_DUMP_PATTERNS:
        if re.search(pat, full_text, re.IGNORECASE):
            dumps.append(label)
    if dumps:
        record("L. Raw tech string dumps", FAIL, f"Found: {dumps}")
    else:
        record("L. Raw tech string dumps", PASS, "No raw comma-separated tech dumps")

    # M. Internal debug IDs
    if re.search(r"\bgen_[a-z0-9]+\b", full_text):
        record("M. Internal debug IDs", FAIL, "gen_xxx IDs in document text")
    elif re.search(r"\b(?:uni_\d|step_\d|node_\d)\b", full_text):
        record("M. Internal debug IDs", FAIL, "Internal node IDs in document text")
    else:
        record("M. Internal debug IDs", PASS, "No internal debug IDs")

    # N. Structural completeness
    expected_sections = ["understanding", "solution", "deliverable", "mileston", "assumption"]
    found_sections = [s for s in expected_sections if s in full_lower]
    if len(found_sections) >= 4:
        record("N. Structural completeness", PASS, f"{len(headings)} sections; core sections present")
    else:
        missing_secs = [s for s in expected_sections if s not in full_lower]
        record("N. Structural completeness", WARN, f"Possibly missing: {missing_secs}")

    # O. Unfilled bracket tokens
    bracket_tokens = re.findall(r"\[[A-Z][A-Z\s]{3,}\]", full_text)
    if bracket_tokens:
        record("O. Unfilled bracket tokens", FAIL, f"Found: {list(set(bracket_tokens))[:5]}")
    else:
        record("O. Unfilled bracket tokens", PASS, "No unfilled [BRACKET] tokens")

    pass_c = sum(1 for r in results if r["status"] == PASS)
    warn_c = sum(1 for r in results if r["status"] == WARN)
    fail_c = sum(1 for r in results if r["status"] == FAIL)

    return {
        "checks": results,
        "pass": pass_c,
        "warn": warn_c,
        "fail": fail_c,
        "issues": issues,
        "cover_letter": cover_letter,
        "total_paragraphs": len(paragraphs),
        "headings": headings,
        "rtm_rows": rtm_rows,
        "media_files": media_files,
    }


def run_audit():
    print(SEP)
    print("  FINAL REAL-OUTPUT QUALITY AUDIT — Upwork Proposal Generator")
    print(SEP)

    engine = WorkflowGeneratorEngine()
    all_results = []

    for test in TESTS:
        print(f"\n{SEP}")
        print(f"  CATEGORY {test['id']}: {test['name']}")
        print(SEP)

        print("  Generating proposal...", end="", flush=True)
        cpd = engine.generate_complete_proposal(
            job_title=test["job_title"],
            job_description=test["jd"],
            client_name=test["client_name"],
        )
        print(" done.")

        docx_path = OUTPUT_DIR / test["docx_file"]
        print(f"  Writing DOCX...", end="", flush=True)
        actual_path = create_complete_proposal_docx(cpd, str(docx_path))
        docx_path = Path(actual_path)
        size_kb = docx_path.stat().st_size // 1024
        print(f" done ({size_kb} KB)")

        print("  Auditing document...")
        result = audit_document(test, cpd, docx_path)
        result["docx_path"] = docx_path
        result["test"] = test
        all_results.append(result)

        for chk in result["checks"]:
            detail = f" — {chk['detail']}" if chk["detail"] else ""
            print(f"    {chk['status']}  {chk['label']}{detail}")

        print(f"\n  --> {result['pass']} PASS  {result['warn']} WARN  {result['fail']} FAIL")
        print(f"  --> {result['total_paragraphs']} paragraphs, {len(result['headings'])} headings, {len(result['media_files'])} embedded images")

    # Final summary
    print(f"\n\n{SEP}")
    print("  FINAL AUDIT REPORT")
    print(SEP)

    all_clean = True
    for r in all_results:
        status_str = "ALL PASS" if r["fail"] == 0 else f"{r['fail']} FAILURE(S)"
        print(f"\n  Category {r['test']['id']}: {r['test']['name']}")
        print(f"    Status   : {status_str}  ({r['warn']} warnings)")
        print(f"    DOCX Path: {r['docx_path']}")
        print(f"    Diagrams : {len(r['media_files'])} image files in package ({', '.join(r['media_files'][:3])})")
        if r["fail"] > 0:
            all_clean = False
            for iss in r["issues"]:
                print(f"    ISSUE    : {iss}")

    print(f"\n{SEP}")
    print("  COVER LETTERS")
    print(SEP)
    for r in all_results:
        print(f"\n  --- Category {r['test']['id']}: {r['test']['name']} ---")
        cl = r["cover_letter"].strip()
        print(cl[:900] + ("\n  [...truncated...]" if len(cl) > 900 else ""))

    print(f"\n{SEP}")
    print("  RTM TABLE — SOLUTION COLUMN (should be unique & deliverable-specific)")
    print(SEP)
    for r in all_results:
        print(f"\n  Category {r['test']['id']}: {r['test']['name']}")
        if r["rtm_rows"]:
            for i, row in enumerate(r["rtm_rows"], 1):
                sol = row[1] if len(row) > 1 else row[0]
                req = row[0] if row else ""
                print(f"    Row {i} | Req: {req[:50]}")
                print(f"         | Sol: {sol[:90]}")
        else:
            print("    (no RTM rows parsed)")

    print(f"\n{SEP}")
    if all_clean:
        print("  ALL 5 CATEGORIES PASSED FULL QUALITY AUDIT WITH ZERO FAILURES")
    else:
        failed = [r for r in all_results if r["fail"] > 0]
        print(f"  {len(failed)} CATEGORY(IES) HAD FAILURES")
    print(SEP)

    # JSON summary
    summary_path = OUTPUT_DIR / "audit_summary.json"
    summary_data = []
    for r in all_results:
        summary_data.append({
            "id": r["test"]["id"],
            "name": r["test"]["name"],
            "docx": str(r["docx_path"]),
            "pass": r["pass"],
            "warn": r["warn"],
            "fail": r["fail"],
            "issues": r["issues"],
            "media_count": len(r["media_files"]),
            "media_files": r["media_files"],
            "headings": r["headings"],
            "total_paragraphs": r["total_paragraphs"],
        })
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary_data, f, indent=2, ensure_ascii=False)
    print(f"\n  JSON report: {summary_path}")

    return all_results


if __name__ == "__main__":
    run_audit()
