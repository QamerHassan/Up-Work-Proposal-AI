"""
PIPELINE DIAGNOSTIC SCRIPT
Traces the MERN JD through every stage of the proposal generation pipeline.
Identifies the FIRST point where PostgreSQL / Next.js / FastAPI / Django appears.

Run with: python -X utf8 debug_pipeline.py
"""
import sys
import os
import re
import json
import logging

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Suppress noisy logs
logging.basicConfig(level=logging.WARNING)

FORBIDDEN_TECH = [
    "postgresql", "next.js", "nextjs", "fastapi", "django",
    "vue", "graphql", "redis", "playwright", "cypress",
]

MERN_JD = """Full-Stack MERN Developer Needed for SaaS Dashboard

Build a SaaS dashboard using React.js and TypeScript.

Backend must use Node.js and Express.js with REST APIs.

Authentication must use JWT access tokens and refresh tokens.

Implement Admin/User role-based access control.

MongoDB is the required database.

Create schemas for Users, Customers and Subscriptions.

Dashboard must include charts, tables, search, filtering and pagination.

Testing must use Jest and Supertest.

Deployment must use Docker, GitHub Actions and AWS.

Do not replace MongoDB with PostgreSQL.

Do not introduce Next.js, Vue, Django, FastAPI, GraphQL, Redis, Python, Cypress or Playwright unless explicitly requested."""

JOB_TITLE = "Full-Stack MERN Developer for SaaS Dashboard"

SEP = "-" * 70


def check_contamination(label: str, text: str) -> list:
    """Returns list of forbidden tech found in text."""
    lower = text.lower()
    found = [t for t in FORBIDDEN_TECH if t in lower]
    # Special case: "postgresql" appears in the JD as a negation - still flag it
    # because the JD itself says "do not replace" - we track where it LEAKS in proposals
    return found


def report(step: str, text: str, data=None):
    found = check_contamination(step, text)
    status = "[CLEAN]" if not found else f"[CONTAMINATED: {found}]"
    print(f"\n{SEP}")
    print(f"STEP: {step}  {status}")
    print(SEP)
    if data and isinstance(data, (dict, list)):
        print(json.dumps(data, indent=2, default=str)[:2000])
    elif text:
        print(text[:2000])
    if found:
        print(f"\n*** FIRST CONTAMINATION AT: {step} ***")
        print(f"*** FORBIDDEN TECH FOUND: {found} ***")
    return found


print("=" * 70)
print("UPWORK AI PIPELINE DIAGNOSTIC — MERN JD")
print("=" * 70)

# =============================================================================
# STEP 1: Raw JD
# =============================================================================
report("STEP 1 — RAW JD INPUT", MERN_JD)

# =============================================================================
# STEP 2: JD Analyzer (UniversalJDAnalyzer)
# =============================================================================
from modules.jd_analyzer import UniversalJDAnalyzer, UniversalJobAnalysis

analysis = UniversalJDAnalyzer.analyze(MERN_JD, JOB_TITLE)

analysis_dict = {
    "primary_category":      analysis.primary_category,
    "category_display":      analysis.category_display,
    "is_software_engineering": analysis.is_software_engineering,
    "profession":            analysis.profession,
    "required_skills":       analysis.required_skills,
    "required_tools":        analysis.required_tools,
    "deliverables":          analysis.deliverables,
    "client_business_objective": analysis.client_business_objective,
}

analysis_text = json.dumps(analysis_dict, indent=2, default=str)
found_step2 = report("STEP 2 — JD ANALYZER OUTPUT", analysis_text, analysis_dict)

# =============================================================================
# STEP 3: JobAnalysis (ai_service.analyze_jd)
# =============================================================================
from modules.ai_service import UpworkProposalAI

ai_svc = UpworkProposalAI.__new__(UpworkProposalAI)
# Minimal init to call analyze_jd without full AI setup
ai_svc.profile_mgr = None

try:
    from modules.ai_service import analyze_jd
    job_analysis = analyze_jd(MERN_JD, profile_data=None)
    job_analysis_dict = {
        "category":            job_analysis.category,
        "category_display":    job_analysis.category_display,
        "suggested_opening":   job_analysis.suggested_opening,
        "deliverables":        job_analysis.deliverables,
        "client_goal":         job_analysis.client_goal,
        "forbidden_terms":     job_analysis.forbidden_terms,
    }
    found_step3 = report("STEP 3 — analyze_jd() OUTPUT (ai_service)", json.dumps(job_analysis_dict, indent=2), job_analysis_dict)
except Exception as e:
    print(f"\nSTEP 3 SKIPPED (analyze_jd not directly importable): {e}")
    found_step3 = []

# =============================================================================
# STEP 4: Archetype Detection
# =============================================================================
archetype = analysis.primary_category
archetype_text = f"Detected archetype: {archetype}"
found_step4 = report("STEP 4 — ARCHETYPE DETECTION", archetype_text)

# =============================================================================
# STEP 5: Inspect CATEGORY_PROFILES for this archetype
# =============================================================================
try:
    from modules.jd_analyzer import UniversalJDAnalyzer as UJDA
    # Access the CATEGORY_PROFILES dict
    profiles_src = inspect_profiles = None
    import inspect
    src = inspect.getsource(UJDA)
    # Find the fullstack_web profile data
    fullstack_match = re.search(
        r'"fullstack_web"\s*:\s*\{[^}]*"default_tools"\s*:\s*\[([^\]]*)\]',
        src, re.DOTALL
    )
    if fullstack_match:
        default_tools_raw = fullstack_match.group(1)
    else:
        default_tools_raw = "NOT FOUND"
    profile_text = f"fullstack_web default_tools in source: {default_tools_raw}"
    found_step5 = report("STEP 5 — CATEGORY PROFILE (fullstack_web default_tools)", profile_text)
except Exception as e:
    print(f"\nSTEP 5 ERROR: {e}")
    found_step5 = []

# =============================================================================
# STEP 6: required_tools list that goes into the AI prompt
# =============================================================================
tools_for_prompt = analysis.required_tools
skills_for_prompt = analysis.required_skills
prompt_context_text = (
    f"required_tools sent to AI prompt: {tools_for_prompt}\n"
    f"required_skills sent to AI prompt: {skills_for_prompt}"
)
found_step6 = report("STEP 6 — TECHNOLOGY LIST SENT TO AI PROMPT", prompt_context_text)

# =============================================================================
# STEP 7: Inspect _synthesize_general_proposal - what variables it builds
# =============================================================================
print(f"\n{SEP}")
print("STEP 7 — INSPECTING _synthesize_general_proposal VARIABLE CONSTRUCTION")
print(SEP)

# Replicate the variable extraction logic from _synthesize_general_proposal
skills_lower = [s.lower() for s in (analysis.required_skills or [])]
tools_lower  = [t.lower() for t in (analysis.required_tools  or [])]
all_tech_lower = skills_lower + tools_lower

FRONTEND_KW  = {"react", "next.js", "nextjs", "vue", "angular", "typescript",
                "html", "css", "tailwind", "redux", "vite", "svelte", "nuxt"}
BACKEND_KW   = {"node.js", "nodejs", "express", "fastapi", "django", "flask",
                "python", "java", "spring", "go", "golang", "rust", "php",
                "laravel", "rails", "ruby", "graphql", "rest", "grpc", "jwt",
                "nestjs", "nest.js"}
DATABASE_KW  = {"mongodb", "postgresql", "mysql", "sqlite", "redis", "cassandra",
                "dynamodb", "firestore", "supabase", "prisma", "mongoose"}
TESTING_KW   = {"jest", "supertest", "pytest", "cypress", "playwright",
                "mocha", "chai", "vitest"}
DEVOPS_KW    = {"docker", "kubernetes", "aws", "gcp", "azure", "github actions",
                "gitlab ci", "ci/cd", "terraform", "ansible", "vercel", "netlify"}

def classify(kw_set, all_tech):
    return [t for t in all_tech if any(k in t.lower() for k in kw_set)]

fe_detected  = classify(FRONTEND_KW,  analysis.required_tools + analysis.required_skills)
be_detected  = classify(BACKEND_KW,   analysis.required_tools + analysis.required_skills)
db_detected  = classify(DATABASE_KW,  analysis.required_tools + analysis.required_skills)
test_detected= classify(TESTING_KW,   analysis.required_tools + analysis.required_skills)
do_detected  = classify(DEVOPS_KW,    analysis.required_tools + analysis.required_skills)

requirements_obj = {
    "frontend":    fe_detected,
    "backend":     be_detected,
    "database":    db_detected,
    "testing":     test_detected,
    "devops":      do_detected,
    "all_tools":   analysis.required_tools,
    "all_skills":  analysis.required_skills,
}

req_text = json.dumps(requirements_obj, indent=2)
found_step7 = report("STEP 7 — STRUCTURED REQUIREMENTS OBJECT", req_text, requirements_obj)

# =============================================================================
# STEP 8: Inspect what fe_label / be_label / db_label fallbacks produce
# =============================================================================
fe_label   = ", ".join(fe_detected[:3])   if fe_detected  else "Frontend Framework"
be_label   = ", ".join(be_detected[:2])   if be_detected  else "Backend API"
db_label   = ", ".join(db_detected[:2])   if db_detected  else "Database"
test_label = ", ".join(test_detected[:2]) if test_detected else "Testing Framework"
do_label   = ", ".join(do_detected[:3])   if do_detected  else "Deployment"

labels_text = (
    f"fe_label   = '{fe_label}'\n"
    f"be_label   = '{be_label}'\n"
    f"db_label   = '{db_label}'\n"
    f"test_label = '{test_label}'\n"
    f"do_label   = '{do_label}'\n"
)
found_step8 = report("STEP 8 — COMPUTED LABELS (fe/be/db/test/do)", labels_text)

# =============================================================================
# STEP 9: Check retrieval.py for RAG contamination
# =============================================================================
print(f"\n{SEP}")
print("STEP 9 — CHECKING RAG / RETRIEVAL LAYER")
print(SEP)
try:
    import inspect as _inspect
    from modules.retrieval import retrieve_context
    retrieval_src = _inspect.getsource(retrieve_context)
    print(retrieval_src[:1500])
    found_step9 = check_contamination("STEP 9 retrieval source", retrieval_src)
    if found_step9:
        print(f"*** RAG source code contains forbidden tech: {found_step9} ***")
    else:
        print("[CLEAN] Retrieval source code has no hardcoded forbidden tech")
except Exception as e:
    print(f"retrieval.py inspect failed: {e}")
    found_step9 = []

# =============================================================================
# STEP 10: Check prompt_builder.py
# =============================================================================
print(f"\n{SEP}")
print("STEP 10 — CHECKING prompt_builder.py")
print(SEP)
try:
    import inspect as _inspect
    import modules.prompt_builder as pb
    pb_src = _inspect.getsource(pb)
    found_step10 = check_contamination("prompt_builder source", pb_src)
    # Show the relevant lines
    for i, line in enumerate(pb_src.split('\n'), 1):
        lower = line.lower()
        if any(t in lower for t in FORBIDDEN_TECH):
            print(f"  Line {i}: {line.strip()}")
    if not found_step10:
        print("[CLEAN] prompt_builder has no hardcoded forbidden tech")
    else:
        print(f"*** CONTAMINATION IN prompt_builder: {found_step10} ***")
except Exception as e:
    print(f"prompt_builder inspect failed: {e}")
    found_step10 = []

# =============================================================================
# STEP 11: Full grep of workflow_generator.py for fallback injections
# =============================================================================
print(f"\n{SEP}")
print("STEP 11 — SCANNING workflow_generator.py FOR HARDCODED FALLBACK TECH")
print(SEP)

with open("modules/workflow_generator.py", "r", encoding="utf-8") as f:
    wg_lines = f.readlines()

print("Lines containing forbidden tech in workflow_generator.py:")
hits = []
for i, line in enumerate(wg_lines, 1):
    lower = line.lower()
    for t in FORBIDDEN_TECH:
        if t in lower:
            hits.append((i, t, line.rstrip()))
            break

if hits:
    for lineno, tech, content in hits:
        print(f"  L{lineno} [{tech}]: {content.strip()[:120]}")
else:
    print("[CLEAN] No forbidden tech found in workflow_generator.py")

# =============================================================================
# STEP 12: Full grep of domain_synthesizers.py
# =============================================================================
print(f"\n{SEP}")
print("STEP 12 — SCANNING domain_synthesizers.py FOR HARDCODED TECH")
print(SEP)

try:
    with open("modules/domain_synthesizers.py", "r", encoding="utf-8") as f:
        ds_lines = f.readlines()

    hits_ds = []
    for i, line in enumerate(ds_lines, 1):
        lower = line.lower()
        for t in FORBIDDEN_TECH:
            if t in lower:
                hits_ds.append((i, t, line.rstrip()))
                break

    if hits_ds:
        print(f"Found {len(hits_ds)} contaminated lines in domain_synthesizers.py:")
        for lineno, tech, content in hits_ds[:30]:
            print(f"  L{lineno} [{tech}]: {content.strip()[:120]}")
    else:
        print("[CLEAN] domain_synthesizers.py is clean")
except Exception as e:
    print(f"domain_synthesizers.py scan failed: {e}")

# =============================================================================
# STEP 13: Check ai_service.py for ALL hardcoded tech injections
# =============================================================================
print(f"\n{SEP}")
print("STEP 13 — SCANNING ai_service.py FOR ALL REMAINING HARDCODED TECH")
print(SEP)

with open("modules/ai_service.py", "r", encoding="utf-8") as f:
    ai_lines = f.readlines()

hits_ai = []
for i, line in enumerate(ai_lines, 1):
    lower = line.lower()
    for t in FORBIDDEN_TECH:
        if t in lower:
            hits_ai.append((i, t, line.rstrip()))
            break

if hits_ai:
    print(f"Found {len(hits_ai)} contaminated lines in ai_service.py:")
    for lineno, tech, content in hits_ai:
        print(f"  L{lineno} [{tech}]: {content.strip()[:120]}")
else:
    print("[CLEAN] ai_service.py has no hardcoded forbidden tech")

# =============================================================================
# FINAL SUMMARY
# =============================================================================
print(f"\n{'=' * 70}")
print("DIAGNOSTIC SUMMARY")
print("=" * 70)

all_contaminations = {
    "STEP 2 - JD Analyzer":        found_step2,
    "STEP 3 - analyze_jd":         found_step3,
    "STEP 5 - Category Profile":   found_step5,
    "STEP 6 - AI Prompt Tech List":found_step6,
    "STEP 7 - Requirements Object":found_step7,
    "STEP 8 - Computed Labels":    found_step8,
    "STEP 9 - RAG Layer":          found_step9,
    "STEP 10 - prompt_builder":    found_step10,
}

first_contamination = None
for step, found in all_contaminations.items():
    if found and not first_contamination:
        first_contamination = (step, found)
    status = f"[CONTAMINATED: {found}]" if found else "[CLEAN]"
    print(f"  {status}  {step}")

print()
if first_contamination:
    print(f"ROOT CAUSE: First contamination at -> {first_contamination[0]}")
    print(f"Technologies injected: {first_contamination[1]}")
else:
    print("All pre-LLM stages are CLEAN.")
    print("If contamination still appears in output -> problem is in the LLM prompt or LLM response.")
    print("Check workflow_generator.py and ai_service.py lines flagged in STEP 11/13.")

print()
print("Structured Requirements Object for MERN JD:")
print(json.dumps(requirements_obj, indent=2))
