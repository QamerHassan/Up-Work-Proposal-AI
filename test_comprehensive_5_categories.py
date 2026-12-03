"""
Comprehensive verification test for Upwork AI Proposal Generator across 5 categories:
1. Content Creator & Social Media Content Specialist (Non-software)
2. Full-Stack Web Application Developer (Software)
3. ServiceNow Technical Architect / Developer (Enterprise Software)
4. Graphic Designer & Brand Identity Specialist (Creative Non-software)
5. Cloud DevOps & Infrastructure Engineer (DevOps Software)
"""
import sys
import re
from pathlib import Path

from modules.jd_analyzer import UniversalJDAnalyzer
from modules.workflow_generator import WorkflowGeneratorEngine
from modules.workflow_models import CompleteProposalData, ProposalCompletenessValidator
from modules.generate_docx import create_complete_proposal_docx, create_proposal_docx

test_cases = [
    {
        "category": "Content Creator & Social Media Specialist",
        "title": "Short-Form Video Content Creator & Social Media Specialist",
        "jd": """
        We are seeking a creative Content Creator and Social Media Specialist to produce engaging short-form video content
        for TikTok, Instagram Reels, and YouTube Shorts.
        Responsibilities:
        - Develop a monthly 30-day content calendar with high-performing hooks and topic pillars.
        - Script, shoot, and edit 15-20 short-form videos per month in CapCut or Premiere Pro.
        - Add high-contrast animated subtitles, sound effects, and platform-compliant vertical (9:16) formatting.
        - Maintain visual brand consistency, analyze weekly audience engagement metrics, and optimize hooks.
        Requirements:
        - Proven portfolio of short-form vertical videos with high retention rates.
        - Expertise in CapCut, Adobe Premiere, Canva, and social platform algorithms.
        - Strong copywriting skills for video scripts, captions, and hashtag strategies.
        """,
        "is_software": False,
        "forbidden_terms": ["react", "next.js", "docker", "kubernetes", "api contract", "ci/cd", "postgresql", "backend architecture"]
    },
    {
        "category": "Full-Stack Web Developer",
        "title": "Senior Full-Stack Next.js & Python Developer",
        "jd": """
        Looking for an experienced Full-Stack Engineer to build a SaaS dashboard using Next.js 14, React, FastAPI,
        and PostgreSQL. You will design RESTful API contracts, implement JWT authentication, and deploy via Docker
        to AWS ECS with a CI/CD pipeline.
        Must have:
        - 5+ years with React, TypeScript, Next.js App Router.
        - Solid Python FastAPI backend experience.
        - PostgreSQL database modeling and alembic migrations.
        - Unit testing with Jest and PyTest.
        """,
        "is_software": True,
        "forbidden_terms": []
    },
    {
        "category": "ServiceNow Specialist",
        "title": "ServiceNow ITSM & Service Portal Lead Architect",
        "jd": """
        Need a ServiceNow certified specialist to implement Incident, Change, and Service Catalog workflows.
        Requires configuration of Business Rules, Client Scripts, Script Includes, and Flow Designer actions.
        Integration with Jira and Slack using IntegrationHub REST spokes.
        Deliver comprehensive Update Sets, ATF automated test suites, and admin runbooks.
        """,
        "is_software": True,
        "forbidden_terms": []
    },
    {
        "category": "Graphic Designer & Brand Identity",
        "title": "Brand Identity Designer - Logo, Typography & Brand Guidelines",
        "jd": """
        We need a top-tier Brand Identity Designer to create a complete visual identity for our healthcare startup.
        Deliverables include:
        - Primary and secondary vector logo variations.
        - Color palette calibration with HEX, RGB, CMYK, and Pantone specifications.
        - Typographical hierarchy pairing and licensed font recommendations.
        - Comprehensive Brand Style Guide PDF (15+ pages).
        - Social media kit and business stationery templates in Adobe Illustrator, InDesign, and Canva.
        """,
        "is_software": False,
        "forbidden_terms": ["react", "next.js", "docker", "kubernetes", "ci/cd", "database schema", "api contract"]
    },
    {
        "category": "Cloud DevOps Engineer",
        "title": "DevOps Engineer - AWS EKS, Terraform & GitHub Actions CI/CD",
        "jd": """
        We are seeking a senior DevOps Engineer to build automated infrastructure on AWS using Terraform.
        Key tasks:
        - Provision multi-region EKS cluster with VPC, subnets, and IAM roles.
        - Design GitHub Actions CI/CD pipelines building Docker containers and deploying via Helm.
        - Implement Prometheus, Grafana, and Alertmanager monitoring.
        - Establish zero-downtime rolling deployment strategies and disaster recovery plans.
        """,
        "is_software": True,
        "forbidden_terms": []
    }
]

def run_tests():
    print("=" * 80)
    print("RUNNING 5-CATEGORY END-TO-END VERIFICATION")
    print("=" * 80)

    engine = WorkflowGeneratorEngine()
    dummy_profile = {
        "name": "",
        "title": "",
        "skills": "",
        "portfolio_links": "https://www.upwork.com/freelancers/~01940c40b475e7d338",
        "upwork_profile_url": "https://www.upwork.com/freelancers/~01940c40b475e7d338"
    }

    all_passed = True

    for i, tc in enumerate(test_cases, 1):
        print(f"\n[{i}/5] Testing Category: {tc['category']}")
        print(f"Title: {tc['title']}")

        # 1. Analyze JD
        analysis = UniversalJDAnalyzer.analyze(tc["jd"], tc["title"])
        print(f"  -> Detected: {analysis.category_display} (Software: {analysis.is_software_engineering}, Profession: {analysis.profession})")
        assert analysis.is_software_engineering == tc["is_software"], f"Software flag mismatch for {tc['category']}: got {analysis.is_software_engineering}, expected {tc['is_software']}"

        # 2. Generate Complete Proposal
        try:
            proposal: CompleteProposalData = engine.generate_complete_proposal(
                job_title=tc["title"],
                job_description=tc["jd"],
                client_name="Hiring Manager",
                client_company="Acme Corp",
                freelancer_profile=dummy_profile,
            )
        except Exception as e:
            print(f"  [FAIL]: Generation raised exception: {e}")
            import traceback
            traceback.print_exc()
            all_passed = False
            continue

        assert proposal is not None, "Proposal should not be None"

        # 3. Check Word Counts
        cover_words = len(proposal.cover_letter.split())
        full_words = len(proposal.full_proposal_text.split())
        print(f"  -> Cover Letter: {cover_words} words | Full Technical Proposal: {full_words} words")
        assert cover_words >= 100, f"Cover letter too short: {cover_words} words"
        assert full_words >= 1000, f"Full proposal too short: {full_words} words"

        # 4. Check Identity Sanitization
        assert "David Miller" not in proposal.cover_letter, "Cover letter contains 'David Miller'!"
        assert "David Miller" not in proposal.full_proposal_text, "Full proposal contains 'David Miller'!"
        if not tc["is_software"]:
            assert "Senior Data Engineer" not in proposal.cover_letter, "Non-software cover letter contains 'Senior Data Engineer'!"
            assert "Senior Data Engineer" not in proposal.full_proposal_text, "Non-software proposal contains 'Senior Data Engineer'!"

        # 5. Check Cross-Contamination for Non-Software
        if not tc["is_software"]:
            combined_text = (proposal.cover_letter + "\n" + proposal.full_proposal_text).lower()
            for forbidden in tc["forbidden_terms"]:
                m = re.search(r"\b" + re.escape(forbidden) + r"\b", combined_text)
                assert not m, f"Forbidden software term '{forbidden}' detected in {tc['category']} proposal!"
            print(f"  -> Cross-category check passed: Zero software keywords bleed into {tc['category']}.")

        # 6. Validate Completeness
        val = ProposalCompletenessValidator.validate(proposal)
        print(f"  -> Completeness Score: {val['score']}/100 (Is Complete: {val['is_complete']})")
        if val["errors"]:
            print(f"     Errors: {val['errors']}")
        if val["warnings"]:
            print(f"     Warnings: {val['warnings']}")
        assert val["score"] >= 70, f"Completeness score too low: {val['score']}"

        # 7. Test DOCX Export
        try:
            docx_path = create_complete_proposal_docx(proposal)
            print(f"  -> DOCX Generated Successfully: {Path(docx_path).name} ({Path(docx_path).stat().st_size} bytes)")
            assert Path(docx_path).exists() and Path(docx_path).stat().st_size > 5000
        except Exception as docx_err:
            print(f"  ❌ FAILED: DOCX generation raised exception: {docx_err}")
            import traceback
            traceback.print_exc()
            all_passed = False
            continue

        print(f"  [PASS] {tc['category']} PASSED ALL CHECKS!")

    print("\n" + "=" * 80)
    if all_passed:
        print("ALL 5 CATEGORIES PASSED END-TO-END VERIFICATION!")
    else:
        print("SOME CATEGORIES FAILED VERIFICATION.")
    print("=" * 80)
    return all_passed

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
