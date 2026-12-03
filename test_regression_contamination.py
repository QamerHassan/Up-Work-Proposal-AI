"""
Regression Test Suite: Technology Contamination & Document Rendering Pipeline
Runs live end-to-end proposal generation through WorkflowGeneratorEngine,
validates every section individually, exports to DOCX, and verifies via validate_rendered_docx:
  1. SaaS Customer Management Dashboard (React, TypeScript, Node, Express, MongoDB, Jest, Supertest, Docker, AWS, GitHub Actions)
  2. WordPress Website Design & WooCommerce (PHP, MySQL, Stripe, WooCommerce)
  3. TradeStation EasyLanguage & Python (TradeStation, EasyLanguage, Python)
  4. React/Node.js AWS DevOps (React, Node.js, AWS, Terraform, Docker, CI/CD)
  5. ServiceNow Development (ServiceNow, ITSM, Flow Designer, IntegrationHub)

Guarantees:
  - Zero duplicate section headings
  - Zero repeated paragraphs
  - Zero raw keyword dumps
  - Zero unsupported claims (automated rollback, 14-day warranty, AWS Secrets Manager, sub-50ms)
  - Zero localhost or blob URLs
  - Physical embedding of architecture and workflow diagram images
"""
import sys
import os
import re
from pathlib import Path

# Allow running from repo root
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.workflow_generator import WorkflowGeneratorEngine
from modules.proposal_validator import validate_proposal_against_requirements, validate_rendered_docx
from modules.requirements_normalizer import normalize_job_requirements
from modules.generate_docx import create_complete_proposal_docx, create_proposal_docx
from docx import Document

PASS = "[PASS]"
FAIL = "[FAIL]"

def check(label: str, condition: bool) -> bool:
    status = PASS if condition else FAIL
    print(f"  {status}  {label}")
    return condition


def run_live_test(
    jd_text: str,
    job_title: str,
    client_name: str,
    required_terms: list,
    forbidden_terms: list,
    test_name: str,
    docx_filename: str,
    expect_diagrams: bool = True,
) -> int:
    """Generates a complete proposal via the real engine and validates output & docx."""
    print(f"\n{'='*70}")
    print(f"RUNNING LIVE TEST: {test_name}")
    print(f"{'='*70}")
    failures = 0

    engine = WorkflowGeneratorEngine()
    prop = engine.generate_complete_proposal(
        job_title=job_title,
        job_description=jd_text,
        client_name=client_name,
    )

    full_text = f"{prop.cover_letter}\n{prop.full_proposal_text}"
    full_lower = full_text.lower()

    # 1. Check Required Technologies
    print("\n  — Required terms check:")
    for term in required_terms:
        present = re.search(r"\b" + re.escape(term.lower()) + r"\b", full_lower) is not None
        if not check(f"'{term}' present", present):
            failures += 1

    # 2. Check Forbidden Technologies
    print("\n  — Forbidden terms check (must NOT appear anywhere):")
    for term in forbidden_terms:
        present = re.search(r"\b" + re.escape(term.lower()) + r"\b", full_lower) is not None
        if not check(f"'{term}' absent", not present):
            print(f"    ❌ CONTAMINATION LEAK: '{term}' found in proposal text!")
            failures += 1

    # 3. Check Placeholder Leaks
    print("\n  — Placeholder & Leak check:")
    placeholders = ["[Your Name]", "[Freelancer Name]", "{fe_label}", "{backend_label}", "{database_label}", "{tech_stack}", "localhost:", "blob:"]
    for p in placeholders:
        present = p.lower() in full_lower
        if not check(f"No placeholder '{p}'", not present):
            print(f"    ❌ LEAK: Placeholder '{p}' found in proposal text!")
            failures += 1

    # 4. Check Raw Tech List Dumps
    print("\n  — Raw Technology String Dump check:")
    dump_patterns = [
        r"React,\s*TypeScript,\s*RESTful API",
        r"Node\.js,\s*Express\.js,\s*Express",
        r"MongoDB,\s*JWT,\s*REST\b",
        r"customers,\s*subscriptions,\s*users\s+queries",
    ]
    for dp in dump_patterns:
        found_dump = re.search(dp, full_text, re.IGNORECASE) is not None
        if not check(f"No raw dump matching '{dp}'", not found_dump):
            failures += 1

    # 5. Section-by-Section Validation
    print("\n  — Section-by-section requirements validation:")
    norm = normalize_job_requirements(jd_text, job_title=job_title)
    sec_val = validate_proposal_against_requirements(prop, norm)
    if not check("All sections pass strict validation", sec_val["valid"]):
        for sf in sec_val.get("section_failures", []):
            print(f"    ❌ Section '{sf['section']}' failed: contains forbidden '{sf['forbidden_tech']}'")
        failures += len(sec_val.get("section_failures", []))

    # 6. Test Real DOCX Generation & validate_rendered_docx Gate
    print("\n  — DOCX file generation & Final Document Validation Gate:")
    try:
        docx_path = create_complete_proposal_docx(prop, docx_filename)
        check(f"DOCX created at {Path(docx_path).name}", Path(docx_path).exists() and Path(docx_path).stat().st_size > 10000)

        # Run Deep DOCX Validation Gate
        docx_val = validate_rendered_docx(
            docx_path=docx_path,
            forbidden_terms=forbidden_terms,
            required_terms=required_terms,
            expect_diagrams=expect_diagrams,
        )
        if not check("Rendered DOCX passes all document validation rules", docx_val["valid"]):
            for err in docx_val["errors"]:
                print(f"    [DOCX ERROR] {err}")
                failures += 1
        else:
            print(f"    [OK] Headings verified: {docx_val['heading_count']} unique sections")
            print(f"    [OK] Embedded diagrams: {docx_val['embedded_shapes']} images verified")
            print(f"    [OK] Total document paragraphs: {docx_val['total_paragraphs']}")
    except Exception as docx_err:
        print(f"    [DOCX ERROR] DOCX generation error: {docx_err}")
        failures += 1

    print(f"\n  Result: {'ALL PASSED' if failures == 0 else f'{failures} FAILURE(S)'}")
    return failures


# ─────────────────────────────────────────────────────────────────────────────
# Test JDs
# ─────────────────────────────────────────────────────────────────────────────

# 1. SaaS Dashboard JD
SAAS_MERN_JD = """
Full-Stack MERN Developer Needed for SaaS Dashboard

Build a SaaS customer management dashboard using React.js and TypeScript.
Backend must use Node.js and Express.js with REST APIs.
Authentication must use JWT access tokens and refresh tokens with Admin and User RBAC.
Database must be MongoDB with schemas for Users, Customers, and Subscriptions.
Features: interactive charts, searchable and filterable data tables, and pagination.
Testing: unit and integration tests using Jest and Supertest.
Deployment: Docker containerization, AWS hosting, and GitHub Actions CI/CD.
Do not introduce Next.js, Django, FastAPI, PostgreSQL, Vue, or Python.
"""

SAAS_MERN_REQUIRED = [
    "React", "TypeScript", "Node.js", "Express",
    "MongoDB", "JWT", "RBAC", "Jest", "Supertest",
    "Docker", "AWS", "GitHub Actions",
]

SAAS_MERN_FORBIDDEN = [
    "PostgreSQL", "Next.js", "Vue", "FastAPI", "Django",
    "Python", "GraphQL", "Redis", "Playwright", "Cypress",
]

# 2. WordPress JD
WORDPRESS_JD = """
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
"""

WORDPRESS_REQUIRED = [
    "WordPress", "WooCommerce", "PHP", "MySQL", "Stripe",
]

WORDPRESS_FORBIDDEN = [
    "MongoDB", "Node.js", "Express", "JWT", "RBAC",
    "Jest", "Supertest", "FastAPI", "Django", "PostgreSQL",
]

# 3. TradeStation JD
TRADESTATION_JD = """
TradeStation EasyLanguage and Python Developer — Algorithmic Trading System

We need an EasyLanguage developer familiar with TradeStation to build an automated trading system with Python data analysis.
Requirements:
- TradeStation platform
- EasyLanguage strategy development
- Python data models and statistical backtesting
- Broker SIM execution and order acknowledgment
- State reconciliation against broker positions
- Error recovery and risk controls
"""

TRADESTATION_REQUIRED = [
    "TradeStation", "EasyLanguage", "Python",
]

TRADESTATION_FORBIDDEN = [
    "WordPress", "WooCommerce", "React", "MongoDB",
    "PostgreSQL", "Express", "Jest", "Supertest", "JWT",
]

# 4. React/Node.js AWS DevOps JD
AWS_DEVOPS_JD = """
Senior Full-Stack & AWS DevOps Engineer

Looking for an engineer to build and deploy a React and Node.js microservice architecture on AWS.
Requirements:
- React frontend with Vite
- Node.js and Express backend API
- Docker containerization
- Terraform Infrastructure as Code
- AWS ECS Fargate, ALB, Route53, and S3
- GitHub Actions automated CI/CD pipeline
"""

AWS_DEVOPS_REQUIRED = [
    "React", "Node.js", "AWS", "Docker", "Terraform", "GitHub Actions",
]

AWS_DEVOPS_FORBIDDEN = [
    "WordPress", "WooCommerce", "ServiceNow", "EasyLanguage", "Django", "FastAPI",
]

# 5. ServiceNow JD
SERVICENOW_JD = """
ServiceNow Developer Needed for ITSM & IntegrationHub

Looking for a certified ServiceNow developer to implement custom workflows in our Washington DC instance.
Requirements:
- ServiceNow ITSM (Incident, Change, Service Catalog)
- Flow Designer automated workflows
- Script Includes and Business Rules (JavaScript)
- IntegrationHub REST API integrations with third-party monitoring
- Tested Update Sets and deployment documentation
"""

SERVICENOW_REQUIRED = [
    "ServiceNow", "ITSM", "Flow Designer", "IntegrationHub",
]

SERVICENOW_FORBIDDEN = [
    "WordPress", "WooCommerce", "React", "MongoDB", "EasyLanguage", "TradeStation", "Jest",
]


if __name__ == "__main__":
    print("\n" + "="*70)
    print("UPWORK PROPOSAL AI — FULL 5-CATEGORY REGRESSION SUITE")
    print("="*70)

    total_failures = 0

    # Test 1: SaaS Customer Management Dashboard
    total_failures += run_live_test(
        jd_text=SAAS_MERN_JD,
        job_title="Full-Stack MERN Developer Needed for SaaS Dashboard",
        client_name="Sarah",
        required_terms=SAAS_MERN_REQUIRED,
        forbidden_terms=SAAS_MERN_FORBIDDEN,
        test_name="TEST 1 — SaaS Customer Management Dashboard (MERN)",
        docx_filename="live_test_saas_mern.docx",
        expect_diagrams=True,
    )

    # Test 2: WordPress Website Design & WooCommerce
    total_failures += run_live_test(
        jd_text=WORDPRESS_JD,
        job_title="WordPress Developer Needed for E-Commerce Website",
        client_name="Alex",
        required_terms=WORDPRESS_REQUIRED,
        forbidden_terms=WORDPRESS_FORBIDDEN,
        test_name="TEST 2 — WordPress Website Design & WooCommerce",
        docx_filename="live_test_wordpress.docx",
        expect_diagrams=True,
    )

    # Test 3: TradeStation EasyLanguage & Python
    total_failures += run_live_test(
        jd_text=TRADESTATION_JD,
        job_title="TradeStation EasyLanguage and Python Developer",
        client_name="Marcus",
        required_terms=TRADESTATION_REQUIRED,
        forbidden_terms=TRADESTATION_FORBIDDEN,
        test_name="TEST 3 — TradeStation EasyLanguage & Python",
        docx_filename="live_test_tradestation.docx",
        expect_diagrams=True,
    )

    # Test 4: React/Node.js AWS DevOps
    total_failures += run_live_test(
        jd_text=AWS_DEVOPS_JD,
        job_title="Senior Full-Stack & AWS DevOps Engineer",
        client_name="Jordan",
        required_terms=AWS_DEVOPS_REQUIRED,
        forbidden_terms=AWS_DEVOPS_FORBIDDEN,
        test_name="TEST 4 — React/Node.js AWS DevOps",
        docx_filename="live_test_aws_devops.docx",
        expect_diagrams=True,
    )

    # Test 5: ServiceNow Development
    total_failures += run_live_test(
        jd_text=SERVICENOW_JD,
        job_title="ServiceNow Developer Needed for ITSM & IntegrationHub",
        client_name="Rachel",
        required_terms=SERVICENOW_REQUIRED,
        forbidden_terms=SERVICENOW_FORBIDDEN,
        test_name="TEST 5 — ServiceNow Development",
        docx_filename="live_test_servicenow.docx",
        expect_diagrams=True,
    )

    print("\n" + "="*70)
    if total_failures == 0:
        print("[ALL PASSED] ALL 5 LIVE REGRESSION TESTS PASSED WITH ZERO FAILURES!")
    else:
        print(f"[FAILURES] {total_failures} TOTAL FAILURE(S) DETECTED")
    print("="*70 + "\n")
    sys.exit(0 if total_failures == 0 else 1)
