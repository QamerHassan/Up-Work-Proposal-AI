"""
Proposal and Workflow Generation Engine.
Orchestrates the multi-stage AI generation pipeline to construct:
1. In-depth Job Description Analysis
2. Requirements Traceability Matrix
3. Technical Architecture (with Mermaid syntax and layer breakdown)
4. Interactive Project Workflow Graph (Nodes, Decision Nodes, Transitions)
5. Detailed Phase-by-Phase Execution Plan
6. Milestone Timeline & Deliverables
7. Testing, QA, Deployment & Handover Strategy
8. Assumptions & Technical Clarification Questions
9. Highly persuasive, client-centric Upwork Cover Letter
"""
import re
import json
import logging
from typing import Dict, Any, List, Optional, Tuple, Callable
from modules.workflow_models import (
    WorkflowNode,
    WorkflowEdge,
    RequirementMapping,
    ArchitectureLayer,
    TechnicalArchitecture,
    ExecutionPhase,
    MilestoneItem,
    CompleteProposalData,
)
from modules.jd_analyzer import UniversalJDAnalyzer, UniversalJobAnalysis
from modules.domain_synthesizers import (
    synthesize_content_creation_proposal,
    synthesize_graphic_design_proposal,
    synthesize_seo_proposal,
    synthesize_video_editing_proposal,
    synthesize_virtual_assistant_proposal,
    synthesize_universal_dynamic_proposal,
)
from modules.proposal_validator import (
    validate_proposal_against_jd,
    strip_unsupported_technologies,
)

logger = logging.getLogger(__name__)


class WorkflowGeneratorEngine:
    """Multi-stage engine that generates comprehensive technical client proposals."""

    def __init__(self, ai_service=None):
        self.ai_service = ai_service

    def _call_ai_json(self, system_prompt: str, user_prompt: str) -> Optional[Dict[str, Any]]:
        """Invokes the active AI provider and parses the JSON response safely."""
        if not self.ai_service:
            return None

        # Try to call provider
        raw_output = ""
        try:
            if hasattr(self.ai_service, "_call_openai_compatible") and self.ai_service.provider in ("openai_compatible", "openai"):
                raw_output = self.ai_service._call_openai_compatible(system_prompt, user_prompt)
            elif hasattr(self.ai_service, "_call_ollama") and self.ai_service.provider == "ollama":
                raw_output = self.ai_service._call_ollama(system_prompt, user_prompt)
            elif hasattr(self.ai_service, "_call_huggingface") and self.ai_service.provider == "huggingface":
                raw_output = self.ai_service._call_huggingface(system_prompt, user_prompt)
        except Exception as e:
            logger.warning(f"AI provider call failed in WorkflowGeneratorEngine: {e}")
            return None

        if not raw_output or not raw_output.strip():
            return None

        # Clean JSON markdown fences
        cleaned = raw_output.strip()
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.MULTILINE)
        cleaned = re.sub(r"\s*```$", "", cleaned, flags=re.MULTILINE).strip()

        # Find first { and last }
        first_brace = cleaned.find("{")
        last_brace = cleaned.rfind("}")
        if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
            cleaned = cleaned[first_brace : last_brace + 1]

        try:
            return json.loads(cleaned)
        except Exception as e:
            logger.warning(f"Failed to parse JSON from AI response: {e}")
            return None

    def detect_project_archetype(self, jd_text: str, job_title: str = "") -> str:
        """Determines the primary domain of the project using UniversalJDAnalyzer."""
        analysis = UniversalJDAnalyzer.analyze(jd_text, job_title)
        return analysis.primary_category

    def generate_complete_proposal(
        self,
        job_title: str,
        job_description: str,
        client_name: str = "",
        client_company: str = "",
        freelancer_profile: Optional[Dict[str, Any]] = None,
        custom_instructions: str = "",
        expected_timeline: str = "",
        project_budget: str = "",
        progress_callback: Optional[Callable[[str, float], None]] = None,
        archetype_override: Optional[str] = None,
    ) -> CompleteProposalData:
        """
        Executes the end-to-end multi-stage pipeline:
        Stage 1: Universal JD Analysis & Profession Classification
        Stage 2: Requirements to Solution Mapping
        Stage 3: Strategic Framework / Architecture
        Stage 4: Complete Interactive Workflow Graph
        Stage 5: Detailed Execution Plan
        Stage 6: Project Timeline & Milestones
        Stage 7: Quality Assurance, Review & Handover Strategy
        Stage 8: Risks, Assumptions & Clarification Questions
        Stage 9: Tailored Upwork Cover Letter
        """
        freelancer_profile = freelancer_profile or {}
        raw_name = (freelancer_profile.get("name") or "").strip()
        test_names = ("david miller", "freelancer", "[freelancer name]", "n/a", "none", "your name", "[your name]")
        if not raw_name or raw_name.lower() in test_names:
            freelancer_name = "Technical Consultant"
        else:
            freelancer_name = raw_name

        freelancer_title = (freelancer_profile.get("title") or "").strip()
        freelancer_skills = freelancer_profile.get("skills", "")
        portfolio_url = freelancer_profile.get("portfolio_links", "") or freelancer_profile.get("upwork_profile_url", "")

        # Stage 1: Universal Job Description Understanding
        if progress_callback:
            progress_callback("Analyzing Job Description & Identifying Profession...", 0.12)

        analysis = UniversalJDAnalyzer.analyze(job_description, job_title)
        archetype = archetype_override or analysis.primary_category
        is_software = analysis.is_software_engineering
        profession = analysis.profession

        software_markers = ["engineer", "developer", "programmer", "devops", "architect", "data scientist", "coder", "sysadmin", "technical specialist", "consultant"]
        if not is_software:
            if not freelancer_title or any(m in freelancer_title.lower() for m in software_markers):
                freelancer_title = profession or analysis.category_display
        elif not freelancer_title or freelancer_title.lower() in ("technical specialist", "freelancer"):
            freelancer_title = profession or "Technical Architect & Senior Consultant"

        # Attempt structured AI generation first
        ai_data = self._generate_via_ai(
            job_title=job_title,
            job_description=job_description,
            client_name=client_name,
            client_company=client_company,
            freelancer_profile=freelancer_profile,
            archetype=archetype,
            custom_instructions=custom_instructions,
            expected_timeline=expected_timeline,
            project_budget=project_budget,
            progress_callback=progress_callback,
            analysis=analysis,
        )

        if ai_data:
            proposal_data = ai_data
        else:
            # Fallback to high-fidelity Domain Knowledge Synthesizer
            if progress_callback:
                progress_callback(f"Assembling High-Fidelity Proposal for {analysis.category_display}...", 0.70)

            proposal_data = self._synthesize_domain_proposal(
                job_title=job_title,
                job_description=job_description,
                client_name=client_name,
                client_company=client_company,
                freelancer_name=freelancer_name,
                freelancer_title=freelancer_title,
                freelancer_skills=freelancer_skills,
                portfolio_url=portfolio_url,
                project_budget=project_budget,
                expected_timeline=expected_timeline,
                custom_instructions=custom_instructions,
                archetype=archetype,
                analysis=analysis,
            )

        # Attach metadata
        proposal_data.metadata["archetype"] = archetype
        proposal_data.metadata["category_display"] = analysis.category_display
        proposal_data.metadata["profession"] = profession
        proposal_data.metadata["is_software_engineering"] = is_software

        # Strict Cross-Category Sanitization for Non-Software Domains
        if not is_software:
            sanitize_patterns = [
                (r"\b(?:react(?:\.js)?|next\.js|node\.js|vue|angular)\b", "modern workflow tools"),
                (r"\bapi contracts?\b", "deliverable specifications"),
                (r"\b(?:ci/cd(?:\s*pipelines?)?|docker(?:\s*containers?)?|kubernetes)\b", "quality assurance workflows"),
                (r"\bbackend architecture\b", "production workflow"),
                (r"\b(?:postgresql|mysql|mongodb|database schema)\b", "organized project files"),
                (r"\b(?:unit tests?|automated tests?|jest|pytest|cypress)\b", "quality review and proofing"),
                (r"\bsoftware deployment\b", "final asset delivery"),
            ]
            for pat, rep in sanitize_patterns:
                if proposal_data.cover_letter:
                    proposal_data.cover_letter = re.sub(pat, rep, proposal_data.cover_letter, flags=re.IGNORECASE)
                if proposal_data.full_proposal_text:
                    proposal_data.full_proposal_text = re.sub(pat, rep, proposal_data.full_proposal_text, flags=re.IGNORECASE)

        # Ensure no test/dummy identity leaks into output
        for test_name_pat in [r"\bDavid Miller\b", r"\bSenior Data Engineer\b" if not is_software else ""]:
            if test_name_pat:
                rep_val = freelancer_name if "David" in test_name_pat else freelancer_title
                if proposal_data.cover_letter:
                    proposal_data.cover_letter = re.sub(test_name_pat, rep_val, proposal_data.cover_letter, flags=re.IGNORECASE)
                if proposal_data.full_proposal_text:
                    proposal_data.full_proposal_text = re.sub(test_name_pat, rep_val, proposal_data.full_proposal_text, flags=re.IGNORECASE)

        # Re-build full proposal markdown to ensure dynamic section titles and layout
        proposal_data.full_proposal_text = proposal_data.build_full_technical_proposal_markdown()

        # ── Technology contamination validation & auto-correction ──────────
        _val_result = validate_proposal_against_jd(
            analysis=analysis,
            proposal_text=proposal_data.full_proposal_text,
            cover_letter=proposal_data.cover_letter,
            is_software=is_software,
        )
        # Auto-correct: strip unsupported technologies (max 3 passes)
        _bad_tech = _val_result.get("unsupported_technologies", [])
        for _attempt in range(3):
            if not _bad_tech:
                break
            logger.warning(f"[Validation] Pass {_attempt+1}: stripping unsupported tech: {_bad_tech}")
            if proposal_data.cover_letter:
                proposal_data.cover_letter = strip_unsupported_technologies(
                    proposal_data.cover_letter, _bad_tech
                )
            if proposal_data.full_proposal_text:
                proposal_data.full_proposal_text = strip_unsupported_technologies(
                    proposal_data.full_proposal_text, _bad_tech
                )
            # Re-validate
            _val_result = validate_proposal_against_jd(
                analysis=analysis,
                proposal_text=proposal_data.full_proposal_text,
                cover_letter=proposal_data.cover_letter,
                is_software=is_software,
            )
            _bad_tech = _val_result.get("unsupported_technologies", [])

        # Strict Section-by-Section Validation
        from modules.proposal_validator import validate_proposal_against_requirements
        _sec_val = validate_proposal_against_requirements(proposal_data, job_description=job_description)
        proposal_data.metadata["section_validation"] = _sec_val
        if not _sec_val.get("valid"):
            logger.warning(f"[Section Validation] Failed: {_sec_val.get('section_failures')}")

        # Store validation results in metadata for UI display
        proposal_data.metadata["validation"] = _val_result
        if not _val_result.get("valid") and _bad_tech:
            logger.error(f"[Validation] Proposal validation failed after 3 passes. Remaining: {_bad_tech}")
            proposal_data.metadata["validation_warning"] = (
                f"Proposal validation: {len(_bad_tech)} unsupported technology reference(s) remain "
                f"after correction: {', '.join(_bad_tech)}. Review the generated document before sending."
            )
        # ── End validation ──────────────────────────────────────────────────

        if progress_callback:
            progress_callback("Finalizing Complete Proposal & Visualization...", 1.0)

        return proposal_data

    def _generate_via_ai(
        self,
        job_title: str,
        job_description: str,
        client_name: str,
        client_company: str,
        freelancer_profile: Dict[str, Any],
        archetype: str,
        custom_instructions: str,
        expected_timeline: str,
        project_budget: str,
        progress_callback: Optional[Callable[[str, float], None]] = None,
        analysis: Optional[UniversalJobAnalysis] = None,
    ) -> Optional[CompleteProposalData]:
        """Attempts to call LLM to generate the entire structured proposal object in valid JSON."""
        if analysis is None:
            analysis = UniversalJDAnalyzer.analyze(job_description, job_title)

        if not analysis.is_software_engineering:
            system_prompt = (
                f"You are an Elite {analysis.profession} and Upwork Proposal Consultant in {analysis.category_display}.\n"
                f"Your task is to analyze the client's Job Description and generate a comprehensive professional proposal tailored strictly to {analysis.category_display}.\n"
                "CRITICAL INSTRUCTIONS:\n"
                "1. Output MUST be strictly valid JSON matching the specified schema with NO extra text or markdown outside the JSON.\n"
                f"2. Tailor every task, phase, tool, and deliverable specifically to {analysis.profession}. Recommended tools: {', '.join(analysis.required_tools)}.\n"
                "3. STRICTLY FORBIDDEN: Do NOT include software development concepts (no React, Next.js, Node.js, API contracts, backend architecture, database schemas, CI/CD, Docker, or automated unit testing). Every task and tool must be 100% relevant to this profession.\n"
                "4. Workflow nodes must model the actual creative/operational execution pipeline (e.g. Brief -> Research -> Strategy -> Production -> Quality Review -> Client Revisions -> Final Delivery).\n"
                "5. Requirements Traceability Matrix must map each client requirement to a concrete deliverable and verifiable acceptance criteria.\n"
                "6. Provide a concise, persuasive freelance cover letter tailored for Upwork (approx 150-250 words)."
            )
        else:
            system_prompt = (
                f"You are a Principal Solutions Architect and Elite Upwork Technical Consultant in {analysis.category_display}.\n"
                "Your task is to analyze the client's Job Description and generate a comprehensive, client-ready technical proposal.\n"
                "CRITICAL INSTRUCTIONS:\n"
                "1. Output MUST be strictly valid JSON matching the specified schema with NO extra text or markdown outside the JSON.\n"
                f"2. Tailor every task, phase, tool, and architecture node specifically to the provided Job Description using relevant tools: {', '.join(analysis.required_tools)}.\n"
                "3. Include decision nodes in the workflow (e.g. 'Are credentials/assets available?', 'Has UAT passed?').\n"
                "4. Requirements Traceability Matrix must map each major JD requirement to solution, phase, deliverable, and acceptance criteria.\n"
                "5. Provide a concise, persuasive freelance cover letter tailored for Upwork (approx 150-250 words)."
            )

        user_prompt = f"""
PROJECT CONTEXT:
Job Title: {job_title}
Client Name: {client_name or 'Hiring Team'}
Client Company: {client_company or 'Client Organization'}
Budget: {project_budget or 'As per scope'}
Timeline: {expected_timeline or 'Standard phased delivery'}
Freelancer Verified Skills: {freelancer_profile.get('skills', '')}
Freelancer Verified Profile: {freelancer_profile.get('name', 'Freelancer')} ({freelancer_profile.get('title', 'Technical Specialist')})
Portfolio/Upwork URL: {freelancer_profile.get('portfolio_links', '') or freelancer_profile.get('upwork_profile_url', '')}
Custom Instructions: {custom_instructions}

JOB DESCRIPTION:
{job_description}

Generate a complete JSON object with the following top-level keys:
{{
  "client_business_objective": "1-2 sentences on client's core goal",
  "main_technical_problem": "1-2 sentences on technical bottleneck or requirement",
  "executive_summary": "1-2 concise paragraphs summarizing the technical proposition",
  "understanding_of_requirements": "Detailed breakdown of the client's requirements, scope boundaries, and core needs",
  "proposed_solution": "Detailed architecture & approach description",
  "requirements_matrix": [
    {{
      "jd_requirement": "Specific requirement from JD",
      "proposed_solution": "Direct technical implementation",
      "implementation_phase": "Phase X: ...",
      "deliverable": "Tangible deliverable",
      "acceptance_criteria": "Verifiable pass/fail criteria",
      "status": "Confirmed"
    }}
  ],
  "technical_architecture": {{
    "overview": "Overview of technical system architecture",
    "mermaid_syntax": "graph TD\\n...",
    "data_flow_description": "How data moves across the components",
    "system_boundaries": "Scope limits and security boundaries",
    "external_dependencies": ["System A", "API B"],
    "assumptions": ["Assumption 1", "Assumption 2"],
    "security_controls": "Authentication, encryption, permissions",
    "layers": [
      {{
        "name": "Layer Name",
        "description": "Layer responsibility",
        "components": ["Component 1", "Component 2"],
        "technologies": ["Tech A", "Tech B"]
      }}
    ]
  }},
  "workflow_nodes": [
    {{
      "id": "node_1",
      "title": "Title",
      "type": "phase | task | decision | deliverable",
      "phase": "Phase 1: Discovery",
      "description": "Detailed explanation",
      "tasks": ["Task 1", "Task 2"],
      "inputs": ["Input 1"],
      "outputs": ["Output 1"],
      "technologies": ["Tech 1"],
      "dependencies": [],
      "acceptance_criteria": "Criteria",
      "estimated_duration": "X days",
      "risks": "Risk & Mitigation",
      "client_inputs": "Required client input"
    }}
  ],
  "workflow_edges": [
    {{
      "source": "node_1",
      "target": "node_2",
      "label": "Next Step / Yes",
      "condition": "Condition if decision"
    }}
  ],
  "execution_plan": [
    {{
      "phase_name": "Phase 1: Discovery & Requirements",
      "phase_id": "phase_1",
      "objective": "Objective",
      "tasks": ["Task A", "Task B"],
      "implementation_approach": "Detailed method",
      "technologies_tools": ["Tool A"],
      "client_inputs": "Access, documentation",
      "dependencies": "None",
      "deliverables": ["Deliverable 1"],
      "acceptance_criteria": "Acceptance criteria",
      "risks_mitigation": "Risks",
      "estimated_duration": "3-5 Business Days"
    }}
  ],
  "milestones": [
    {{
      "milestone_name": "Milestone 1: Discovery",
      "tasks_included": ["Task A"],
      "estimated_duration": "1 week",
      "dependencies": "Project kick-off",
      "expected_output": "Approved specification",
      "client_approval_required": true
    }}
  ],
  "testing_qa_strategy": "Detailed unit, integration, and UAT test plan",
  "deployment_handover_strategy": "Deployment procedure, versioning, rollback, and knowledge transfer",
  "risks_and_mitigations": ["Risk 1 -> Mitigation 1", "Risk 2 -> Mitigation 2"],
  "assumptions": ["Assumption 1", "Assumption 2"],
  "clarification_questions": ["Question 1", "Question 2"],
  "cover_letter": "Personalized, concise Upwork cover letter (180-250 words) that addresses client needs directly without robotic greetings"
}}
"""
        if progress_callback:
            progress_callback("Querying AI Model for Structured Architecture & Workflow...", 0.35)

        parsed = self._call_ai_json(system_prompt, user_prompt)
        if not parsed or not isinstance(parsed, dict) or "workflow_nodes" not in parsed:
            return None

        try:
            # Inject metadata
            parsed["job_title"] = job_title
            parsed["job_description"] = job_description
            parsed["client_name"] = client_name
            parsed["client_company"] = client_company
            parsed["freelancer_name"] = freelancer_profile.get("name", "Freelancer")
            parsed["freelancer_title"] = freelancer_profile.get("title", "Technical Consultant")
            parsed["freelancer_skills"] = freelancer_profile.get("skills", "")
            parsed["portfolio_url"] = freelancer_profile.get("portfolio_links", "") or freelancer_profile.get("upwork_profile_url", "")
            parsed["project_budget"] = project_budget
            parsed["expected_timeline"] = expected_timeline
            parsed["custom_instructions"] = custom_instructions
            parsed["metadata"] = {
                "generator": "ai_structured",
                "archetype": archetype,
            }

            return CompleteProposalData.from_dict(parsed)
        except Exception as e:
            logger.warning(f"Error mapping AI JSON to CompleteProposalData: {e}")
            return None

    def _synthesize_domain_proposal(
        self,
        job_title: str,
        job_description: str,
        client_name: str,
        client_company: str,
        freelancer_name: str,
        freelancer_title: str,
        freelancer_skills: str,
        portfolio_url: str,
        project_budget: str,
        expected_timeline: str,
        custom_instructions: str,
        archetype: str,
        analysis: Optional[UniversalJobAnalysis] = None,
    ) -> CompleteProposalData:
        """
        Specialized domain synthesis engine that builds an enterprise-grade proposal
        tailored directly to the project domain. Dispatches to dedicated domain synthesizers
        or the Universal Dynamic Synthesizer for arbitrary new professions.
        """
        if analysis is None:
            analysis = UniversalJDAnalyzer.analyze(job_description, job_title)

        if archetype == "servicenow":
            return self._synthesize_servicenow_proposal(
                job_title, job_description, client_name, client_company,
                freelancer_name, freelancer_title, freelancer_skills, portfolio_url,
                project_budget, expected_timeline, custom_instructions
            )
        elif archetype == "content_creation":
            return synthesize_content_creation_proposal(
                job_title, job_description, client_name, client_company,
                freelancer_name, freelancer_title, freelancer_skills, portfolio_url,
                project_budget, expected_timeline, custom_instructions, analysis=analysis
            )
        elif archetype == "graphic_design":
            return synthesize_graphic_design_proposal(
                job_title, job_description, client_name, client_company,
                freelancer_name, freelancer_title, freelancer_skills, portfolio_url,
                project_budget, expected_timeline, custom_instructions, analysis=analysis
            )
        elif archetype == "video_editing":
            return synthesize_video_editing_proposal(
                job_title, job_description, client_name, client_company,
                freelancer_name, freelancer_title, freelancer_skills, portfolio_url,
                project_budget, expected_timeline, custom_instructions, analysis=analysis
            )
        elif archetype == "seo_marketing":
            return synthesize_seo_proposal(
                job_title, job_description, client_name, client_company,
                freelancer_name, freelancer_title, freelancer_skills, portfolio_url,
                project_budget, expected_timeline, custom_instructions, analysis=analysis
            )
        elif archetype == "virtual_assistant":
            return synthesize_virtual_assistant_proposal(
                job_title, job_description, client_name, client_company,
                freelancer_name, freelancer_title, freelancer_skills, portfolio_url,
                project_budget, expected_timeline, custom_instructions, analysis=analysis
            )
        elif archetype == "scraping_automation":
            return self._synthesize_automation_proposal(
                job_title, job_description, client_name, client_company,
                freelancer_name, freelancer_title, freelancer_skills, portfolio_url,
                project_budget, expected_timeline, custom_instructions
            )
        elif archetype == "ai_rag":
            return self._synthesize_rag_proposal(
                job_title, job_description, client_name, client_company,
                freelancer_name, freelancer_title, freelancer_skills, portfolio_url,
                project_budget, expected_timeline, custom_instructions
            )
        elif archetype in ("fullstack_web", "cloud_devops", "data_database", "general_engineering"):
            return self._synthesize_general_proposal(
                job_title, job_description, client_name, client_company,
                freelancer_name, freelancer_title, freelancer_skills, portfolio_url,
                project_budget, expected_timeline, custom_instructions, analysis=analysis
            )
        else:
            return synthesize_universal_dynamic_proposal(
                job_title=job_title,
                job_description=job_description,
                client_name=client_name,
                client_company=client_company,
                freelancer_name=freelancer_name,
                freelancer_title=freelancer_title,
                freelancer_skills=freelancer_skills,
                portfolio_url=portfolio_url,
                project_budget=project_budget,
                expected_timeline=expected_timeline,
                custom_instructions=custom_instructions,
                analysis=analysis,
            )

    def _synthesize_servicenow_proposal(
        self,
        job_title: str,
        job_description: str,
        client_name: str,
        client_company: str,
        freelancer_name: str,
        freelancer_title: str,
        freelancer_skills: str,
        portfolio_url: str,
        project_budget: str,
        expected_timeline: str,
        custom_instructions: str,
    ) -> CompleteProposalData:
        """Enterprise ServiceNow Technical Proposal with end-to-end ITSM, Flow Designer, and REST/SOAP API workflows."""
        salutation = f"Hi {client_name}," if client_name else "Hello,"
        company_mention = f" for {client_company}" if client_company else ""

        # Cover letter
        cover_letter = (
            f"{salutation}\n\n"
            f"Your requirement{company_mention} calls for custom ServiceNow ITSM application extensions, "
            f"automated business workflows via Flow Designer, polished Service Catalog items, and robust bidirectional REST/SOAP integrations. "
            f"Rather than applying off-the-shelf scripts, I design scalable, scoped ServiceNow solutions that strictly follow ServiceNow Best Practices "
            f"and eliminate technical debt in future platform upgrades.\n\n"
            f"My proposed approach begins with accessing your development sub-prod instance to inspect current data policies and dictionary overrides, "
            f"followed by structuring scoped applications or clean Update Sets. For third-party integrations, I implement token-based OAuth2 REST Message / SOAP "
            f"endpoints with dedicated Script Includes, retry mechanisms, and structured system logging. Workflows will be automated natively in Flow Designer "
            f"to ensure full maintainability by your internal sysadmins without hardcoded sys_ids.\n\n"
            f"To align on the initial milestones, I have attached a complete technical proposal below detailing the architectural layers, phase-by-phase execution plan, "
            f"requirements traceability matrix, and interactive workflow.\n\n"
            f"One quick technical question to ensure accurate preparation: Are your target third-party systems accessible directly via public REST endpoints with OAuth2/API Key authentication, "
            f"or will we require a ServiceNow MID Server behind a corporate firewall?\n\n"
            f"Best regards,\n"
            f"{freelancer_name}\n"
            f"{freelancer_title}"
        )

        executive_summary = (
            f"This proposal presents an enterprise-grade execution blueprint for customizing and extending the ServiceNow platform{company_mention}. "
            "The engagement focuses on configuring ITSM modules (Incident, Problem, Change, Request), building dynamic Service Catalog items and record producers, "
            "automating multi-tier business logic through Flow Designer and Script Includes, and establishing resilient REST/SOAP integrations with external business systems. "
            "Every deliverable is packaged within managed Update Sets or Scoped Applications, verified through rigorous Automated Test Framework (ATF) suites, and documented for seamless ongoing operations."
        )

        understanding = (
            "Based on the job description, the client requires a seasoned ServiceNow Developer to:\n"
            "1. Customize core ITSM applications without modifying out-of-the-box base system scripts unnecessarily.\n"
            "2. Automate operational workflows using Flow Designer, Business Rules, Client Scripts, and UI Policies.\n"
            "3. Create user-friendly Service Catalog items, catalog client scripts, and execution plans.\n"
            "4. Build and test bi-directional REST and SOAP API integrations with external enterprise applications.\n"
            "5. Maintain clean environment separation across Dev, Test/Staging, and Production instances with zero uncommitted update sets."
        )

        matrix = [
            RequirementMapping(
                jd_requirement="Customize ITSM applications (Incident, Problem, Change)",
                proposed_solution="Configure dictionary overrides, UI Policies, Client Scripts, and Business Rules within scoped app boundaries",
                implementation_phase="Phase 3: Core ITSM Development",
                deliverable="Configured ITSM modules & dictionary documentation",
                acceptance_criteria="All forms validate cleanly, field dependencies function across roles, and upgrade readiness passes instance health check",
                status="Confirmed"
            ),
            RequirementMapping(
                jd_requirement="Automate workflows with Flow Designer & Script Includes",
                proposed_solution="Build modular Flows with custom Action steps, error-handling subflows, and reusable Script Includes",
                implementation_phase="Phase 3: Workflow Automation",
                deliverable="Published Flow Designer automations & Script Includes",
                acceptance_criteria="Flow triggers reliably on record creation/update, executes multi-level approvals, and updates target state without recursion",
                status="Confirmed"
            ),
            RequirementMapping(
                jd_requirement="Build Service Catalog items & Record Producers",
                proposed_solution="Design variable sets, catalog UI policies, record producers, and multi-tier approval workflows",
                implementation_phase="Phase 3: Service Catalog Engineering",
                deliverable="Service Catalog items accessible via Service Portal / Employee Center",
                acceptance_criteria="End-to-end request submission generates corresponding RITM and SCTASK records with correct variable population",
                status="Confirmed"
            ),
            RequirementMapping(
                jd_requirement="Integrate ServiceNow with third-party systems via REST/SOAP APIs",
                proposed_solution="Implement Outbound REST Messages / SOAP Message records, authentication profiles (OAuth2.0/Basic), response parsing Script Includes, and retry queues",
                implementation_phase="Phase 4: API & System Integration",
                deliverable="Outbound/Inbound integration module with transaction logs and payload validators",
                acceptance_criteria="200 OK bi-directional data exchange with robust error trapping, HTTP status code logging, and timeout fallbacks",
                status="Confirmed"
            ),
            RequirementMapping(
                jd_requirement="Testing, Update Set migration, and Production Handover",
                proposed_solution="Execute ATF test suites, perform collision detection across Update Sets, deploy to Staging for UAT, and promote to Production",
                implementation_phase="Phase 5 & 6: QA, UAT & Production Deployment",
                deliverable="Completed Update Set packages, Test Sign-off document, and Technical Architecture Runbook",
                acceptance_criteria="Zero preview errors on target instances, client UAT sign-off, and successful post-deployment smoke test",
                status="Confirmed"
            ),
            RequirementMapping(
                jd_requirement="MID Server configuration (if internal network access required)",
                proposed_solution="Verify network routing and configure MID Server capabilities if client systems reside in a private VPC",
                implementation_phase="Phase 2: Environment Setup",
                deliverable="MID Server connection status report & operational cluster",
                acceptance_criteria="MID Server heartbeat validated with appropriate IP ranges and capability tags",
                status="Requires Clarification"
            ),
        ]

        tech_arch = TechnicalArchitecture(
            overview="Multi-tiered ServiceNow platform architecture establishing clear separation between user interaction, business logic, integration orchestration, and external enterprise systems.",
            mermaid_syntax=(
                "graph TD\n"
                "  subgraph User Layer [Client & User Layer]\n"
                "    U1[Employee Center / Service Portal] -->|Catalog Requests| A1[Service Catalog & Record Producers]\n"
                "    U2[ITSM Fulfillers / Technicians] -->|Incident / Change / Problem| A2[ITSM Workspace & Forms]\n"
                "  end\n\n"
                "  subgraph Platform Core [ServiceNow Application & Logic Layer]\n"
                "    A1 --> B1[UI Policies & Client Scripts]\n"
                "    A2 --> B1\n"
                "    B1 --> B2[Business Rules & Script Includes]\n"
                "    B2 --> B3[Flow Designer / Workflow Engine]\n"
                "    B3 --> B4[ServiceNow Data Layer / CMDB]\n"
                "  end\n\n"
                "  subgraph Integration Layer [IntegrationHub & Web Services]\n"
                "    B3 -->|Triggers Outbound Event| I1[Outbound REST / SOAP Messages]\n"
                "    I1 --> I2[OAuth2 Token & Auth Profile]\n"
                "    I2 -->|Encrypted Payload| I3[Integration Logger & Error Queue]\n"
                "  end\n\n"
                "  subgraph External Ecosystem [Client External Systems]\n"
                "    I3 -->|HTTP/REST / SOAP| E1[Third-Party CRM / ERP / Monitoring Tools]\n"
                "    E1 -->|Inbound Webhook / Response| I1\n"
                "  end\n\n"
                "  classDef user fill:#3b82f6,stroke:#1d4ed8,stroke-width:2px,color:#fff;\n"
                "  classDef logic fill:#6366f1,stroke:#4338ca,stroke-width:2px,color:#fff;\n"
                "  classDef integ fill:#f59e0b,stroke:#d97706,stroke-width:2px,color:#fff;\n"
                "  classDef ext fill:#10b981,stroke:#059669,stroke-width:2px,color:#fff;\n"
                "  class U1,U2 user;\n"
                "  class A1,A2,B1,B2,B3,B4 logic;\n"
                "  class I1,I2,I3 integ;\n"
                "  class E1 ext;\n"
            ),
            data_flow_description=(
                "1. User submits catalog item or record via Service Portal or Workspace.\n"
                "2. Client Scripts and UI Policies perform client-side formatting and synchronous validation.\n"
                "3. Server-side Business Rules and Script Includes enforce security (ACLs) and business invariants.\n"
                "4. Flow Designer triggers asynchronously, managing approvals, task generation, and integration events.\n"
                "5. Outbound REST/SOAP messages dispatch encrypted JSON/XML payloads using OAuth2/Basic authentication.\n"
                "6. Responses are captured, status logged, and target records updated."
            ),
            system_boundaries="ServiceNow sub-production and production instances represent cloud boundaries. All external API communications are restricted to TLS 1.3 encrypted endpoints.",
            external_dependencies=["Client third-party API endpoints and documentation", "OAuth 2.0 client credentials or API tokens", "MID Server host if behind firewall"],
            assumptions=[
                "Client will provide developer-level access to a dedicated ServiceNow sub-production instance (Dev/Sandbox).",
                "Third-party system APIs provide sandbox or staging endpoints with test credentials.",
                "ServiceNow instance has active licenses for Flow Designer and IntegrationHub / Outbound Web Services."
            ],
            security_controls="All integration credentials stored securely in ServiceNow Credentials [discovery_credentials] table with restricted access; no cleartext credentials in scripts.",
            layers=[
                ArchitectureLayer(
                    name="Presentation & User Experience Layer",
                    description="Handles interactions for end-users, employee requests, and fulfiller workspaces.",
                    components=["Service Portal / Employee Center", "Service Catalog Items", "Configurable Workspace", "Record Producers"],
                    technologies=["ServiceNow Service Portal", "AngularJS/HTML/CSS", "Catalog UI Policies", "Catalog Client Scripts"]
                ),
                ArchitectureLayer(
                    name="Business Logic & Application Layer",
                    description="Enforces business rules, data model consistency, and custom scripting.",
                    components=["Incident/Problem/Change Forms", "Custom Tables & Fields", "Script Includes (Server-side)", "Business Rules (before/after/async)"],
                    technologies=["ServiceNow Scoped JavaScript (ECMAScript 2021)", "GlideRecordSecure", "GlideAggregate"]
                ),
                ArchitectureLayer(
                    name="Automation & Process Layer",
                    description="Orchestrates approvals, state transitions, notifications, and workflow executions.",
                    components=["Flow Designer Flows & Subflows", "Action Steps", "Approval Engines", "Notification Templates"],
                    technologies=["Flow Designer", "Flow Actions", "Process Automation Designer"]
                ),
                ArchitectureLayer(
                    name="Integration & API Layer",
                    description="Manages outbound and inbound communications with external third-party software.",
                    components=["Outbound REST Messages", "SOAP Message Functions", "Authentication Profiles", "Payload Serializer/Deserializer"],
                    technologies=["REST Message API", "SOAP Web Services", "OAuth 2.0", "JSON / XML Parsing"]
                ),
                ArchitectureLayer(
                    name="External Enterprise Layer",
                    description="Target third-party applications exchanging operational or user data.",
                    components=["External CRM / HR / ERP Systems", "Webhooks / Event Receivers", "Optional MID Server"],
                    technologies=["RESTful APIs", "SOAP Endpoints", "ServiceNow MID Server (Windows/Linux)"]
                ),
            ]
        )

        nodes = [
            WorkflowNode(
                id="sn_node_1",
                title="Discovery & Requirements Analysis",
                type="phase",
                phase="Phase 1: Discovery",
                description="Analyze client JD, review existing ServiceNow instance configurations, catalog required fields, and confirm scope boundaries.",
                tasks=["Review client requirements and target modules", "Conduct technical alignment session", "Identify custom tables and dictionary dependencies", "Document acceptance criteria"],
                inputs=["Client Job Description", "Architecture requirements", "Existing process workflows"],
                outputs=["Technical Requirements Specification", "Scope Sign-off Checklist"],
                technologies=["ServiceNow ITSM", "Confluence / Docs"],
                dependencies=[],
                acceptance_criteria="Documented requirement matrix approved by client with clear out-of-scope boundaries.",
                estimated_duration="2-3 Days",
                risks="Scope creep or undocumented legacy business rules.",
                client_inputs="Existing process docs, instance URL, access requirements."
            ),
            WorkflowNode(
                id="sn_node_2",
                title="Environment & Instance Access Setup",
                type="task",
                phase="Phase 2: Environment Setup",
                description="Obtain and verify administrative/developer credentials on client sub-production development instance.",
                tasks=["Validate developer role permissions (admin/delegated)", "Configure local Update Set naming conventions", "Review plugins and platform version (e.g. Washington/Xanadu)", "Verify git repository or scoped app settings"],
                inputs=["Sub-prod instance URL", "Admin/Developer login"],
                outputs=["Environment Readiness Verification", "Base Update Set created"],
                technologies=["ServiceNow Sub-prod Instance", "Scoped App Studio"],
                dependencies=["sn_node_1"],
                acceptance_criteria="Freelancer can log in, create update sets, edit tables, and test without platform restrictions.",
                estimated_duration="1-2 Days",
                risks="Insufficient instance roles delaying initial development.",
                client_inputs="Instance access & user account creation."
            ),
            WorkflowNode(
                id="sn_node_3",
                title="Are Third-Party API Credentials Ready?",
                type="decision",
                phase="Phase 2: Environment Setup",
                description="Verify availability of external API endpoint URLs, authentication keys, and API documentation before integration coding.",
                tasks=["Review third-party API swagger / documentation", "Validate sandbox endpoint reachability", "Test authentication token retrieval via Postman/Curl"],
                inputs=["API Documentation", "Sandbox API Keys / OAuth Client ID"],
                outputs=["API Verification Status"],
                technologies=["Postman", "REST/SOAP API Documentation"],
                dependencies=["sn_node_2"],
                acceptance_criteria="API endpoint returns authenticated response in test environment.",
                estimated_duration="1 Day",
                risks="External API delays blocking integration testing.",
                client_inputs="API credentials, sandbox endpoints, sample payloads."
            ),
            WorkflowNode(
                id="sn_node_4",
                title="Core ITSM & Form Customization",
                type="task",
                phase="Phase 3: Development",
                description="Configure Incident, Problem, Change, and Request modules, tables, dictionary overrides, UI Policies, and Client Scripts.",
                tasks=["Create custom tables and dictionary fields", "Implement UI Policies for conditional field display", "Write Client Scripts for form validation", "Develop reusable server-side Script Includes"],
                inputs=["Form layout specifications", "Field validation business rules"],
                outputs=["Configured ITSM modules", "Client-side validation scripts"],
                technologies=["ServiceNow ITSM", "Client Scripts", "UI Policies", "Script Includes"],
                dependencies=["sn_node_2"],
                acceptance_criteria="Forms render responsive layouts, mandatory fields enforce policies, and Script Includes execute without errors.",
                estimated_duration="4-6 Days",
                risks="Performance overhead from inefficient onLoad scripts.",
                client_inputs="Field definitions, mandatory business rules."
            ),
            WorkflowNode(
                id="sn_node_5",
                title="Service Catalog & Record Producers",
                type="task",
                phase="Phase 3: Development",
                description="Build interactive catalog items, variable sets, dynamic pricing/fulfillment rules, and record producers.",
                tasks=["Configure catalog items and categories", "Build variable sets with client-side cascading logic", "Configure Record Producers for incident/request intake", "Attach fulfillment flows"],
                inputs=["Catalog item requirements", "Approval matrices"],
                outputs=["Published Service Catalog Items", "Record Producers"],
                technologies=["Service Catalog", "Employee Center", "Variable Sets"],
                dependencies=["sn_node_4"],
                acceptance_criteria="Users can browse catalog, submit items, and verify accurate RITM/SCTASK generation.",
                estimated_duration="3-5 Days",
                risks="Variable naming collisions across variable sets.",
                client_inputs="Catalog text, approval matrix, variable specs."
            ),
            WorkflowNode(
                id="sn_node_6",
                title="Flow Designer Workflow Automation",
                type="task",
                phase="Phase 3: Development",
                description="Build automated multi-tier approval workflows, task assignment rules, notification dispatchers, and state automation in Flow Designer.",
                tasks=["Create triggers on target tables", "Implement conditional approval actions", "Configure task routing logic", "Embed error handling subflows and email alerts"],
                inputs=["Workflow transition diagrams", "Escalation rules"],
                outputs=["Active Flow Designer flows", "Subflows for reuse"],
                technologies=["ServiceNow Flow Designer", "Action Designer"],
                dependencies=["sn_node_4", "sn_node_5"],
                acceptance_criteria="Flow triggers without delay, routes approvals accurately, and terminates in verified completion state.",
                estimated_duration="3-5 Days",
                risks="Infinite flow execution loops if trigger conditions are not guarded.",
                client_inputs="Approval hierarchy, notification text."
            ),
            WorkflowNode(
                id="sn_node_7",
                title="REST & SOAP API Integration Engineering",
                type="task",
                phase="Phase 4: Integration",
                description="Configure Outbound REST/SOAP Messages, authentication profiles, payload transformation Script Includes, and retry queues.",
                tasks=["Build Outbound REST Message functions (GET/POST/PUT)", "Configure OAuth2 or Basic Auth profiles", "Develop Script Include for payload parsing and error handling", "Implement asynchronous transaction logging table"],
                inputs=["API swagger spec", "Data schema mapping", "Auth tokens"],
                outputs=["Operational REST/SOAP Message records", "Integration Script Includes"],
                technologies=["REST Message", "SOAP Message", "JSON.parse", "OAuth 2.0"],
                dependencies=["sn_node_3", "sn_node_6"],
                acceptance_criteria="Outbound calls receive valid 200 responses, data maps to target records, and errors log to diagnostic table.",
                estimated_duration="4-6 Days",
                risks="Rate limiting or timeout latency from external API.",
                client_inputs="Live test credentials, payload schema."
            ),
            WorkflowNode(
                id="sn_node_8",
                title="Automated & Functional Quality Assurance",
                type="task",
                phase="Phase 5: Testing & QA",
                description="Perform unit testing, regression testing, and build Automated Test Framework (ATF) suites to guarantee platform stability.",
                tasks=["Execute ATF test suites for forms and catalog items", "Test negative error cases and invalid payloads", "Verify update set collision report", "Resolve any identified defects"],
                inputs=["Completed customizations", "Test case criteria"],
                outputs=["QA Test Execution Report", "Resolved Defect Log"],
                technologies=["Automated Test Framework (ATF)", "System Logs"],
                dependencies=["sn_node_7"],
                acceptance_criteria="100% critical test cases pass, zero unhandled script exceptions in system logs.",
                estimated_duration="2-3 Days",
                risks="Undetected edge-case field combinations.",
                client_inputs="Edge case scenarios, sample test records."
            ),
            WorkflowNode(
                id="sn_node_9",
                title="Has Client User Acceptance Testing (UAT) Passed?",
                type="decision",
                phase="Phase 5: Testing & QA",
                description="Client stakeholders test catalog items, workflows, and integrations in staging instance to approve production readiness.",
                tasks=["Deploy Update Sets to Test/Staging instance", "Facilitate UAT walkthrough with stakeholders", "Capture and evaluate client feedback", "Obtain written UAT sign-off"],
                inputs=["Staging environment", "UAT test scripts"],
                outputs=["Signed UAT Approval Document"],
                technologies=["ServiceNow Staging Instance"],
                dependencies=["sn_node_8"],
                acceptance_criteria="Formal approval received from client project lead.",
                estimated_duration="2-4 Days",
                risks="Feedback requesting substantial scope alterations.",
                client_inputs="User testing participation and sign-off."
            ),
            WorkflowNode(
                id="sn_node_10",
                title="Production Deployment & Smoke Testing",
                type="deliverable",
                phase="Phase 6: Deployment",
                description="Promote verified Update Sets or Scoped Application to Production, run preview validation, commit, and verify.",
                tasks=["Retrieve and preview Update Sets in Production", "Verify zero collisions or missing dependencies", "Commit Update Sets during approved change window", "Execute smoke test on live records"],
                inputs=["Completed Update Set files", "Approved Change Request"],
                outputs=["Production Deployment Verification", "Live System Configuration"],
                technologies=["Update Sets", "Application Repository"],
                dependencies=["sn_node_9"],
                acceptance_criteria="Update Sets committed cleanly with zero errors; live catalog item and integration operational in Production.",
                estimated_duration="1-2 Days",
                risks="Target instance schema discrepancies.",
                client_inputs="Production change approval & window confirmation."
            ),
            WorkflowNode(
                id="sn_node_11",
                title="Handover, Documentation & Support",
                type="deliverable",
                phase="Phase 7: Handover",
                description="Deliver comprehensive technical architecture documentation, administrator runbook, knowledge transfer session, and warranty support.",
                tasks=["Produce Technical Solution Architecture document", "Deliver Admin Runbook with troubleshooting guides", "Host 45-minute live walkthrough & knowledge transfer", "Provide agreed post-go-live hypercare support"],
                inputs=["Completed codebase", "Integration run logs"],
                outputs=["Final Technical Documentation", "Recorded KT Session", "Handover Sign-off"],
                technologies=["Markdown / Word Documentation", "Video KT"],
                dependencies=["sn_node_10"],
                acceptance_criteria="Client team acknowledges full receipt of documentation, code, and operational understanding.",
                estimated_duration="2-3 Days",
                risks="Client team lack of technical administrator availability.",
                client_inputs="Team attendance for knowledge transfer."
            ),
        ]

        edges = [
            WorkflowEdge(source="sn_node_1", target="sn_node_2", label="Scope Confirmed"),
            WorkflowEdge(source="sn_node_2", target="sn_node_3", label="Verify API Access"),
            WorkflowEdge(source="sn_node_2", target="sn_node_4", label="Configure Forms & Tables"),
            WorkflowEdge(source="sn_node_3", target="sn_node_7", label="Credentials Ready", condition="Yes"),
            WorkflowEdge(source="sn_node_3", target="sn_node_2", label="Request API Specs / Mock Endpoints", condition="No"),
            WorkflowEdge(source="sn_node_4", target="sn_node_5", label="Build Catalog Items"),
            WorkflowEdge(source="sn_node_4", target="sn_node_6", label="Connect Business Rules"),
            WorkflowEdge(source="sn_node_5", target="sn_node_6", label="Attach Flow Automations"),
            WorkflowEdge(source="sn_node_6", target="sn_node_7", label="Trigger Outbound Calls"),
            WorkflowEdge(source="sn_node_7", target="sn_node_8", label="Execute End-to-End QA"),
            WorkflowEdge(source="sn_node_8", target="sn_node_9", label="Promote to Staging for UAT"),
            WorkflowEdge(source="sn_node_9", target="sn_node_10", label="Approved for Production", condition="Yes / Approved"),
            WorkflowEdge(source="sn_node_9", target="sn_node_4", label="Defect Rectification", condition="No / Rework"),
            WorkflowEdge(source="sn_node_10", target="sn_node_11", label="Production Verified -> Handover"),
        ]

        exec_plan = [
            ExecutionPhase(
                phase_name="Phase 1: Discovery, Technical Architecture & Requirements Mapping",
                phase_id="sn_phase_1",
                objective="Conduct technical discovery, inspect instance state, establish scope boundaries, and approve detailed requirements mapping.",
                tasks=[
                    "Conduct discovery meeting with client technical lead",
                    "Audit existing ServiceNow data dictionary, active business rules, and UI policies",
                    "Define exact field specifications, data types, and mandatory constraints",
                    "Document third-party API requirements and authentication mechanisms",
                    "Establish shared Update Set naming convention and release protocol"
                ],
                implementation_approach="Utilize structured requirement discovery templates and direct instance schema exploration to document all technical dependencies before writing code.",
                technologies_tools=["ServiceNow Schema Map", "Dictionary Explorer", "Postman", "Technical Spec Template"],
                client_inputs="Instance access, third-party API documentation, business process flows.",
                dependencies="Contractual engagement start and instance URL availability.",
                deliverables=["Technical Architecture Document", "Requirements Traceability Matrix", "Environment Readiness Checklist"],
                acceptance_criteria="Written approval of requirements and integration specifications from client stakeholder.",
                risks_mitigation="Risk: Undocumented customizations. Mitigation: Run dictionary and script audits prior to implementation.",
                estimated_duration="3-4 Business Days"
            ),
            ExecutionPhase(
                phase_name="Phase 2: Environment Readiness & API Sandbox Verification",
                phase_id="sn_phase_2",
                objective="Prepare developer instance, configure update set boundaries, verify API sandbox reachability, and establish error logging.",
                tasks=[
                    "Validate developer credentials and administrative privileges",
                    "Create parent Update Set with child sets structured by component",
                    "Test outbound connectivity from ServiceNow sub-prod to third-party endpoints",
                    "Configure System Properties for endpoint URLs and timeout limits",
                    "Set up custom staging tables if batch or high-volume data exchange is required"
                ],
                implementation_approach="Isolate all configuration artifacts into well-defined Update Sets or a Scoped Application to ensure clean traceability and zero cross-developer collision.",
                technologies_tools=["ServiceNow Update Sets / Studio", "REST Message Test Tool", "System Properties"],
                client_inputs="Sub-prod admin credentials, sandbox API tokens.",
                dependencies="Phase 1 sign-off.",
                deliverables=["Configured Developer Environment", "API Connectivity Verification Report", "Baseline Update Set"],
                acceptance_criteria="Developer successfully runs test REST call from ServiceNow instance returning valid HTTP response.",
                risks_mitigation="Risk: Corporate firewall blocking API. Mitigation: Determine if MID Server is needed early.",
                estimated_duration="2 Business Days"
            ),
            ExecutionPhase(
                phase_name="Phase 3: Core ITSM Development, Forms & Flow Automation",
                phase_id="sn_phase_3",
                objective="Configure ITSM module extensions, build dynamic Service Catalog items, develop record producers, and automate workflows in Flow Designer.",
                tasks=[
                    "Build custom fields and configure form layouts in Incident/Problem/Change",
                    "Implement UI Policies for responsive field visibility and mandatory logic",
                    "Write Client Scripts (onChange, onSubmit) for client-side calculations and validations",
                    "Develop reusable Script Includes using class-based prototypes and GlideRecordSecure",
                    "Design Service Catalog items with variable sets, containers, and help tags",
                    "Create Flow Designer flows with approval logic, task generation, and status automation"
                ],
                implementation_approach="Adhere strictly to ServiceNow coding guidelines: favor UI Policies over Client Scripts where possible, avoid synchronous GlideRecord in client scripts, and leverage Flow Designer for maintainability.",
                technologies_tools=["ServiceNow ITSM", "UI Policies", "Client Scripts", "Script Includes", "Service Catalog", "Flow Designer"],
                client_inputs="Form mockup approval, catalog copy, approval user lists.",
                dependencies="Phase 2 completion.",
                deliverables=["Configured ITSM Forms", "Published Service Catalog Items", "Flow Designer Automations", "Script Includes"],
                acceptance_criteria="Catalog items submit cleanly, generate corresponding tasks, and Flow Designer orchestrates approvals accurately.",
                risks_mitigation="Risk: Hardcoded sys_ids causing migration breakage. Mitigation: Store all sys_ids in System Properties.",
                estimated_duration="6-8 Business Days"
            ),
            ExecutionPhase(
                phase_name="Phase 4: Bi-Directional REST/SOAP Integration Implementation",
                phase_id="sn_phase_4",
                objective="Implement robust Outbound REST/SOAP message functions, OAuth/token authentication, JSON parsing, retry handlers, and diagnostic logging.",
                tasks=[
                    "Configure Outbound REST Message records with parameter substitutions",
                    "Set up OAuth 2.0 Credentials or Basic Auth profiles in Credential store",
                    "Develop integration Script Include to format outgoing payloads and process incoming JSON/XML responses",
                    "Implement error handling, automatic retries for transient HTTP errors, and logging to custom integration log table",
                    "Trigger integration calls asynchronously from Flow Designer or Business Rules to prevent UI thread blocking"
                ],
                implementation_approach="Construct a resilient integration wrapper using GlideHTTPRequest / RESTMessageV2, ensuring all calls execute asynchronously with exponential backoff on network failures.",
                technologies_tools=["ServiceNow RESTMessageV2", "OAuth 2.0", "IntegrationHub REST Step", "JSON / XML Parsing Engine"],
                client_inputs="Live sandbox API credentials, sample JSON/XML payloads.",
                dependencies="Phase 3 completion.",
                deliverables=["Operational REST/SOAP Integration Module", "Integration Script Include", "Error Handling & Logging Mechanism"],
                acceptance_criteria="Bi-directional data exchange succeeds with complete HTTP payload logging and verified data synchronization.",
                risks_mitigation="Risk: External API throttling. Mitigation: Implement rate limiting and queue-based batching.",
                estimated_duration="5-7 Business Days"
            ),
            ExecutionPhase(
                phase_name="Phase 5: Automated Testing, Quality Assurance & Client UAT",
                phase_id="sn_phase_5",
                objective="Execute comprehensive unit tests, Automated Test Framework (ATF) suites, regression checks, and support client user acceptance testing.",
                tasks=[
                    "Author and run ATF test suites covering catalog item submission and form logic",
                    "Perform boundary testing, invalid payload rejection, and security ACL verification",
                    "Generate Update Set collision report and preview in Staging instance",
                    "Support client stakeholders through formal User Acceptance Testing (UAT)",
                    "Track, triage, and resolve any UAT defects"
                ],
                implementation_approach="Utilize ATF for repeatable regression testing, ensuring future ServiceNow platform upgrades (family releases) can be validated in minutes.",
                technologies_tools=["Automated Test Framework (ATF)", "System Logs", "Staging Instance"],
                client_inputs="UAT testing participation and sign-off.",
                dependencies="Phase 4 completion.",
                deliverables=["ATF Test Suite", "QA Test Execution Summary", "UAT Sign-off Document"],
                acceptance_criteria="All critical and high-priority test cases pass; client provides formal written sign-off.",
                risks_mitigation="Risk: Late scope changes during UAT. Mitigation: Validate against agreed Phase 1 matrix.",
                estimated_duration="3-5 Business Days"
            ),
            ExecutionPhase(
                phase_name="Phase 6: Production Deployment & Go-Live Verification",
                phase_id="sn_phase_6",
                objective="Promote tested Update Sets to Production instance, validate preview, commit without collision, and conduct smoke testing.",
                tasks=[
                    "Export completed Update Sets from Dev/Test",
                    "Import and Preview Update Sets in Production instance",
                    "Verify zero collision warnings or commit blockers",
                    "Commit Update Sets during scheduled maintenance window",
                    "Execute post-deployment smoke test on live records and integrations"
                ],
                implementation_approach="Execute formal deployment runbook with documented rollback plan and verification checklist.",
                technologies_tools=["ServiceNow Update Sets", "Production Change Management"],
                client_inputs="Change approval, maintenance window confirmation.",
                dependencies="Phase 5 UAT sign-off.",
                deliverables=["Committed Production Update Sets", "Post-Deployment Smoke Test Sign-off", "Change Verification Report"],
                acceptance_criteria="All features functional in Production with zero system errors or data corruption.",
                risks_mitigation="Risk: Schema mismatch in prod. Mitigation: Preview check 24 hours prior to change window.",
                estimated_duration="1-2 Business Days"
            ),
            ExecutionPhase(
                phase_name="Phase 7: Technical Documentation, Knowledge Transfer & Hypercare",
                phase_id="sn_phase_7",
                objective="Deliver complete technical documentation, administrator runbooks, live training, and post-go-live handover support.",
                tasks=[
                    "Author Technical Solution Architecture runbook with data flow diagrams",
                    "Create Administrator Maintenance Guide covering troubleshooting and property configs",
                    "Conduct 60-minute live interactive knowledge transfer session for client team",
                    "Provide post-handover support period for monitoring and minor tweaks"
                ],
                implementation_approach="Empower client internal team with full transparency and maintainable code without proprietary lock-in.",
                technologies_tools=["Markdown / PDF Documentation", "Recorded Video Walkthrough"],
                client_inputs="Team attendance for knowledge transfer.",
                dependencies="Phase 6 go-live.",
                deliverables=["Technical Architecture Document", "Administrator Runbook", "Recorded KT Session", "Project Closure Document"],
                acceptance_criteria="Client confirms full receipt of materials and independent operational readiness.",
                risks_mitigation="Risk: Team unfamiliar with customizations. Mitigation: Provide recorded video demos alongside written runbooks.",
                estimated_duration="2-3 Business Days"
            ),
        ]

        milestones = [
            MilestoneItem(
                milestone_name="Milestone 1: Discovery, Technical Architecture & Requirements Mapping",
                tasks_included=["Requirements review", "Instance inspection", "Technical spec & data mapping", "Acceptance criteria sign-off"],
                estimated_duration="1 Week",
                dependencies="Project kick-off & instance access",
                expected_output="Approved Technical Specification & Traceability Matrix",
                client_approval_required=True
            ),
            MilestoneItem(
                milestone_name="Milestone 2: Environment Readiness & API Sandbox Setup",
                tasks_included=["Update Set structure setup", "Developer roles verified", "API authentication & endpoint testing", "System Properties configured"],
                estimated_duration="3-4 Days",
                dependencies="Milestone 1 completion",
                expected_output="Operational Dev Environment & API Connectivity Report",
                client_approval_required=True
            ),
            MilestoneItem(
                milestone_name="Milestone 3: Core ITSM Development, Forms & Flow Designer",
                tasks_included=["Custom fields & dictionary overrides", "UI Policies & Client Scripts", "Service Catalog items & variable sets", "Flow Designer automations"],
                estimated_duration="1.5 - 2 Weeks",
                dependencies="Milestone 2 completion",
                expected_output="Fully functional ITSM forms, Catalog items, and Flow Designer automations in Dev",
                client_approval_required=True
            ),
            MilestoneItem(
                milestone_name="Milestone 4: REST & SOAP API Integration Implementation",
                tasks_included=["Outbound REST/SOAP Messages", "OAuth/Token authentication", "Script Includes for payload parsing", "Asynchronous execution & logging"],
                estimated_duration="1 - 1.5 Weeks",
                dependencies="Milestone 3 completion",
                expected_output="Bi-directional REST/SOAP integration working in Dev/Test with verified logs",
                client_approval_required=True
            ),
            MilestoneItem(
                milestone_name="Milestone 5: Automated Testing & Client UAT Sign-off",
                tasks_included=["ATF test suite creation and execution", "Promotion to Staging", "Client UAT testing support", "Defect fixes"],
                estimated_duration="1 Week",
                dependencies="Milestone 4 completion",
                expected_output="Passed ATF test suite and formal client UAT sign-off",
                client_approval_required=True
            ),
            MilestoneItem(
                milestone_name="Milestone 6: Production Deployment & Handover",
                tasks_included=["Update Set commit to Production", "Smoke testing", "Admin documentation & KT walkthrough", "Warranty support start"],
                estimated_duration="3-5 Days",
                dependencies="Milestone 5 completion",
                expected_output="Live production system, technical documentation, and recorded KT session",
                client_approval_required=True
            ),
        ]

        testing_strategy = (
            "Our testing strategy employs a four-tiered validation hierarchy:\n"
            "1. Unit Testing: Every Script Include, Business Rule, and Client Script is tested with positive, negative, and edge-case inputs.\n"
            "2. Automated Test Framework (ATF): Automated test suites simulate user form interactions and catalog requests, validating UI Policies and field validations.\n"
            "3. Integration & Payload Testing: Mock external payloads and error responses (400, 401, 500, timeouts) to verify retry logic and non-blocking asynchronous behavior.\n"
            "4. User Acceptance Testing (UAT): Stakeholder testing in Staging instance to validate real-world operational workflows before production migration."
        )

        deployment_strategy = (
            "Deployment follows ServiceNow Best Practices:\n"
            "1. Scoped Application / Update Set Isolation: All customizations are packaged into hierarchical Update Sets tagged with descriptive release numbers.\n"
            "2. Pre-Deployment Collision Preview: Update Sets are retrieved and previewed in target instances to identify and resolve any collision or dependency warnings.\n"
            "3. Staged Rollout: Dev -> Test/Staging -> Production.\n"
            "4. Production Change Window: Deployment scheduled during low-volume hours with a verified smoke test protocol.\n"
            "5. Rollback Preparedness: Backout plans documented and tested for immediate recovery if unexpected platform behavior occurs."
        )

        risks = [
            "External API Latency / Throttling: Mitigated by asynchronous REST execution via Flow Designer / queue workers to ensure user interface remains responsive.",
            "ServiceNow Upgrade Compatibility: Mitigated by avoiding out-of-the-box script modification and adhering strictly to scoped app / dictionary override patterns.",
            "Credential Security Exposure: Mitigated by storing all client secrets in encrypted ServiceNow Credentials tables, strictly avoiding hardcoded tokens.",
            "Scope Creep during Development: Mitigated by formal requirements traceability matrix and agreed change request protocols."
        ]

        assumptions = [
            "Client will grant administrative or delegated developer access on a dedicated ServiceNow sub-production instance.",
            "Third-party system vendors provide active sandbox environments with adequate rate limits for development testing.",
            "ServiceNow instance licenses include Flow Designer, IntegrationHub, and Web Services integration capabilities.",
            "Project timeline estimates assume timely client feedback during UAT and approval gates."
        ]

        questions = [
            "Are the external third-party systems accessible directly over the public internet via HTTPS, or will we need to configure a ServiceNow MID Server inside your private network / VPC?",
            "Do you prefer packaging the deliverables as a ServiceNow Scoped Application or as standard numbered Update Sets?",
            "What authentication mechanism does your external system use for REST/SOAP calls (e.g. OAuth 2.0 Client Credentials, Bearer Token, Basic Auth, or Mutual TLS)?"
        ]

        return CompleteProposalData(
            job_title=job_title or "ServiceNow Developer & Integration Specialist",
            job_description=job_description,
            client_name=client_name,
            client_company=client_company,
            freelancer_name=freelancer_name,
            freelancer_title=freelancer_title,
            freelancer_skills=freelancer_skills,
            portfolio_url=portfolio_url,
            project_budget=project_budget,
            expected_timeline=expected_timeline,
            custom_instructions=custom_instructions,
            executive_summary=executive_summary,
            understanding_of_requirements=understanding,
            client_business_objective="Automate ITSM service operations, streamline catalog requests, and synchronize ServiceNow with external business tools via robust REST/SOAP APIs.",
            main_technical_problem="Customizing ITSM applications and building complex bi-directional integrations while maintaining upgrade compatibility and platform performance.",
            proposed_solution="A modular, scoped ServiceNow architecture leveraging Flow Designer, class-based Script Includes, and secure REST/SOAP web services with full error trapping.",
            requirements_matrix=matrix,
            technical_architecture=tech_arch,
            workflow_nodes=nodes,
            workflow_edges=edges,
            execution_plan=exec_plan,
            milestones=milestones,
            testing_qa_strategy=testing_strategy,
            deployment_handover_strategy=deployment_strategy,
            risks_and_mitigations=risks,
            assumptions=assumptions,
            clarification_questions=questions,
            cover_letter=cover_letter,
            metadata={"archetype": "servicenow", "generator": "domain_synthesizer"}
        )

    def _synthesize_automation_proposal(
        self,
        job_title: str,
        job_description: str,
        client_name: str,
        client_company: str,
        freelancer_name: str,
        freelancer_title: str,
        freelancer_skills: str,
        portfolio_url: str,
        project_budget: str,
        expected_timeline: str,
        custom_instructions: str,
    ) -> CompleteProposalData:
        """Python Automation & Scraping Specialized Proposal."""
        salutation = f"Hi {client_name}," if client_name else "Hello,"
        cover_letter = (
            f"{salutation}\n\n"
            f"Your project requires an automated, robust data extraction and workflow pipeline. "
            f"Rather than fragile one-off scripts, I engineer production-grade Python automation systems equipped with resilient error handling, "
            f"smart proxy rotation, rate-limit management, and schema-validated database ingestion.\n\n"
            f"My approach separates the architecture into modular components: a headless extraction engine (Playwright/HTTPX), "
            f"a data transformation layer utilizing Pandas and Pydantic schemas, and an automated persistence worker storing clean outputs to your target database or cloud storage. "
            f"The entire process will be containerized via Docker for reliable scheduling and zero configuration drift.\n\n"
            f"I have mapped out the end-to-end workflow, architectural diagram, and phased implementation plan in the proposal below.\n\n"
            f"One quick question: Do the target websites require authenticated user logins or 2FA, and what is your desired delivery format (PostgreSQL, CSV, or direct API webhook)?\n\n"
            f"Best regards,\n"
            f"{freelancer_name}\n"
            f"{freelancer_title}"
        )

        matrix = [
            RequirementMapping(
                jd_requirement="Automated data extraction & web scraping",
                proposed_solution="Playwright / HTTPX async pipeline with stealth browser headers and session pooling",
                implementation_phase="Phase 3: Core Extraction Engine",
                deliverable="Extraction worker module & scraper scripts",
                acceptance_criteria="100% target fields extracted with retry logic on network timeouts",
                status="Confirmed"
            ),
            RequirementMapping(
                jd_requirement="Data cleaning, transformation & validation",
                proposed_solution="Pydantic data models enforcing schema integrity, deduplication, and type validation",
                implementation_phase="Phase 4: Transformation & Storage",
                deliverable="Validation pipeline & structured export format",
                acceptance_criteria="Zero malformed rows saved; validation errors logged to diagnostic file",
                status="Confirmed"
            ),
            RequirementMapping(
                jd_requirement="Automated scheduling & monitoring",
                proposed_solution="Docker container with Cron / Celery worker and failure alerts (Slack/Email webhook)",
                implementation_phase="Phase 5: Scheduling & Deployment",
                deliverable="Dockerized deployment package & cron runner",
                acceptance_criteria="Pipeline runs autonomously on schedule with health check telemetry",
                status="Confirmed"
            ),
        ]

        tech_arch = TechnicalArchitecture(
            overview="Scalable asynchronous automation pipeline with proxy rotation, validation middleware, and automated export.",
            mermaid_syntax=(
                "graph TD\n"
                "  T[Target Data Sources / Websites] -->|HTTP / Browser Engine| E[Extraction Engine: Playwright / HTTPX]\n"
                "  P[Proxy Pool & Header Rotator] --> E\n"
                "  E -->|Raw HTML / JSON| V[Validation Layer: Pydantic & Pandas]\n"
                "  V -->|Structured Clean Records| DB[(Database / Storage: PostgreSQL / S3)]\n"
                "  V -->|Anomalies / Errors| L[Error Logging & Alerting]\n"
                "  S[Scheduler / Cron Runner] -->|Triggers Execution| E\n"
            ),
            data_flow_description="Data is ingested asynchronously, validated against strict Pydantic models, transformed into relational format, and exported.",
            system_boundaries="Local container execution with outbound HTTPS traffic.",
            external_dependencies=["Target website access", "Proxy provider credentials if rate limited"],
            assumptions=["Target websites do not require CAPTCHA solving unless anti-bot provider is engaged."],
            security_controls="All database credentials and proxy keys stored via environment variables (.env).",
            layers=[
                ArchitectureLayer("Extraction Layer", "Headless browser and HTTP clients", ["Playwright", "HTTPX", "BeautifulSoup"], ["Python 3.11"]),
                ArchitectureLayer("Processing Layer", "Cleaning, deduplication, and schema validation", ["Pydantic", "Pandas"], ["Python"]),
                ArchitectureLayer("Persistence Layer", "Storage and database connectors", ["SQLAlchemy", "PostgreSQL", "CSV/Parquet"], ["SQL"]),
            ]
        )

        nodes = [
            WorkflowNode("py_1", "Discovery & Target Analysis", "phase", "Phase 1: Discovery", "Analyze target endpoints and DOM structure.", ["Analyze DOM", "Map schema"], ["Target URLs"], ["Selector specification"], ["DevTools"], [], "Selectors verified", "1-2 Days"),
            WorkflowNode("py_2", "Are Anti-Bot Protections Present?", "decision", "Phase 2: Architecture", "Check for Cloudflare, Akamai, or rate limits.", ["Run test probe", "Inspect headers"], ["Target URL"], ["Anti-bot report"], ["Curl"], ["py_1"], "Clear mitigation identified", "1 Day"),
            WorkflowNode("py_3", "Extraction Engine Development", "task", "Phase 3: Development", "Build asynchronous extraction pipeline with proxy handling.", ["Build scraper", "Add proxy rotation"], ["Selectors"], ["Raw data pipeline"], ["Playwright", "Python"], ["py_2"], "High throughput extraction", "3-5 Days"),
            WorkflowNode("py_4", "Data Validation & Ingestion", "task", "Phase 4: Transformation", "Clean, format, and persist records to target database.", ["Pydantic models", "DB insert"], ["Raw data"], ["Clean database records"], ["PostgreSQL", "Pandas"], ["py_3"], "Zero schema violations", "2-3 Days"),
            WorkflowNode("py_5", "Dockerization & Automated Scheduling", "deliverable", "Phase 5: Deployment", "Package container and configure cron schedule with alerts.", ["Write Dockerfile", "Set up cron"], ["Scripts"], ["Docker image"], ["Docker", "Linux"], ["py_4"], "Runs reliably on schedule", "1-2 Days"),
            WorkflowNode("py_6", "Handover & Documentation", "deliverable", "Phase 6: Handover", "Deliver runbook, source code, and knowledge transfer.", ["Write documentation", "Code walk"], ["Source code"], ["Runbook & KT"], ["Markdown"], ["py_5"], "Client confirms operation", "1 Day"),
        ]

        edges = [
            WorkflowEdge("py_1", "py_2", "Inspect Target"),
            WorkflowEdge("py_2", "py_3", "Stealth Browser Configured", "Yes"),
            WorkflowEdge("py_2", "py_3", "Standard Async HTTP", "No"),
            WorkflowEdge("py_3", "py_4", "Validate & Format Data"),
            WorkflowEdge("py_4", "py_5", "Package & Schedule"),
            WorkflowEdge("py_5", "py_6", "Deploy & Handover"),
        ]

        exec_plan = [
            ExecutionPhase("Phase 1: Discovery & DOM Structure Mapping", "py_p1", "Inspect target structure and define output schema.", ["Analyze DOM selectors", "Define data dictionary"], "Interactive inspection", ["DevTools", "Python"], "Target URLs", "Project start", ["Selector Spec"], "All fields identified", "Selectors changing frequently", "2 Days"),
            ExecutionPhase("Phase 2: Core Extraction Pipeline", "py_p2", "Build resilient asynchronous extraction engine.", ["Build scraper", "Implement retries"], "Asynchronous Playwright/HTTPX pipeline", ["Playwright", "Asyncio"], "API / URL access", "Phase 1", ["Extraction Scripts"], "Extracts 100% of target pages", "IP rate limiting", "4 Days"),
            ExecutionPhase("Phase 3: Transformation, Cleaning & Database Ingestion", "py_p3", "Cleanse and persist records into target storage.", ["Implement Pydantic models", "Write DB bulk insert"], "Schema-enforced pipeline", ["Pandas", "PostgreSQL"], "Database credentials", "Phase 2", ["Database tables populated"], "Zero schema errors", "Data format shifts", "3 Days"),
            ExecutionPhase("Phase 4: Containerization, Scheduling & Documentation", "py_p4", "Package pipeline in Docker and configure automated cron.", ["Build Docker image", "Configure monitoring alerts"], "Dockerized execution", ["Docker", "Cron"], "Deployment server access", "Phase 3", ["Docker Image", "Runbook"], "Autonomous scheduled run verified", "Server config mismatch", "2 Days"),
        ]

        milestones = [
            MilestoneItem("Milestone 1: Prototype Extraction", ["Target mapping", "Sample script extracting 50 records"], "3-4 Days", "Kickoff", "Sample CSV export", True),
            MilestoneItem("Milestone 2: Full Scale Extraction & Database Pipeline", ["Production scraper", "Database ingestion", "Schema validation"], "1 Week", "Milestone 1", "Clean DB populated", True),
            MilestoneItem("Milestone 3: Docker Deployment & Automated Scheduling", ["Containerization", "Cron runner", "Documentation & alerts"], "3-4 Days", "Milestone 2", "Running Docker container and documentation", True),
        ]

        return CompleteProposalData(
            job_title=job_title or "Python Automation & Web Scraping Specialist",
            job_description=job_description,
            client_name=client_name,
            client_company=client_company,
            freelancer_name=freelancer_name,
            freelancer_title=freelancer_title,
            freelancer_skills=freelancer_skills,
            portfolio_url=portfolio_url,
            project_budget=project_budget,
            expected_timeline=expected_timeline,
            custom_instructions=custom_instructions,
            executive_summary="Production-grade Python automation pipeline designed for resilience, stealth, and high-integrity data extraction.",
            understanding_of_requirements="The client requires an automated data extraction and transformation solution that runs reliably and exports structured records.",
            client_business_objective="Automate manual data gathering into a dependable, scheduled data pipeline.",
            main_technical_problem="Overcoming anti-bot mechanisms, rate limiting, and ensuring structured data integrity.",
            proposed_solution="Containerized async Python extraction engine using Playwright, Pydantic, and PostgreSQL.",
            requirements_matrix=matrix,
            technical_architecture=tech_arch,
            workflow_nodes=nodes,
            workflow_edges=edges,
            execution_plan=exec_plan,
            milestones=milestones,
            testing_qa_strategy="Unit testing against mock HTML fixtures, schema validation on 10,000 sample rows, and simulated network interruptions.",
            deployment_handover_strategy="Deliver complete Docker Compose configuration, Git repository, and comprehensive README runbook.",
            risks_and_mitigations=["Target site layout changes: Handled by decoupled CSS/XPath selector dictionary."],
            assumptions=["Target websites permit scraping for client's intended use case."],
            clarification_questions=["What is the desired update frequency (hourly, daily, real-time)?", "Do you have an existing database server prepared?"],
            cover_letter=cover_letter,
            metadata={"archetype": "scraping_automation", "generator": "domain_synthesizer"}
        )

    def _synthesize_rag_proposal(
        self,
        job_title: str,
        job_description: str,
        client_name: str,
        client_company: str,
        freelancer_name: str,
        freelancer_title: str,
        freelancer_skills: str,
        portfolio_url: str,
        project_budget: str,
        expected_timeline: str,
        custom_instructions: str,
    ) -> CompleteProposalData:
        """AI & RAG Pipeline Specialized Proposal."""
        salutation = f"Hi {client_name}," if client_name else "Hello,"
        cover_letter = (
            f"{salutation}\n\n"
            f"Your project requires an intelligent RAG (Retrieval-Augmented Generation) system that answers queries with verifiable, document-grounded accuracy. "
            f"Rather than basic prompt wrappers that hallucinate, I architect production RAG pipelines featuring semantic chunking, hybrid retrieval (dense vectors + BM25 keyword search), "
            f"reranking models, and strict factual guardrails.\n\n"
            f"My approach establishes an automated document ingestion pipeline, embeds chunks into a high-performance vector database (Pinecone/Chroma/pgvector), "
            f"and provides a streaming API endpoint powered by FastAPI or LangChain. Every response includes exact source citations to prevent hallucinations.\n\n"
            f"Please review the complete architectural diagram, milestone breakdown, and end-to-end workflow detailed below.\n\n"
            f"One clarifying question: What document types will you be indexing (PDFs, Notion, SQL tables, web pages), and what is the expected query volume?\n\n"
            f"Best regards,\n"
            f"{freelancer_name}\n"
            f"{freelancer_title}"
        )

        matrix = [
            RequirementMapping("Document Ingestion & Chunking", "Semantic chunking with metadata extraction (PDF/Docx/HTML)", "Phase 2: Ingestion Pipeline", "Ingestion worker", "Clean vector embeddings generated", "Confirmed"),
            RequirementMapping("Hybrid Vector Search & Reranking", "Dense embeddings + BM25 sparse search with Cross-Encoder reranking", "Phase 3: Retrieval Engine", "Retrieval module", "Top-k relevance score > 0.85", "Confirmed"),
            RequirementMapping("LLM Synthesis & Source Citations", "Grounded generation with prompt guardrails and verifiable page citations", "Phase 4: Synthesis & API", "FastAPI endpoint", "Answers cite document page with zero hallucinations", "Confirmed"),
        ]

        tech_arch = TechnicalArchitecture(
            overview="Production RAG architecture combining hybrid search, reranking, and grounded LLM generation.",
            mermaid_syntax=(
                "graph TD\n"
                "  D[Documents: PDF / Docs / Web] --> I[Ingestion & Chunking Engine]\n"
                "  I --> E[Embedding Model: OpenAI / HuggingFace]\n"
                "  E --> V[(Vector Database: Pinecone / Chroma / pgvector)]\n"
                "  U[User Query] --> R[Hybrid Retriever: Vector + BM25]\n"
                "  V --> R\n"
                "  R --> RR[Cross-Encoder Reranker]\n"
                "  RR --> G[Prompt Guardrails & Context Assembly]\n"
                "  G --> M[LLM: GPT-4o / Claude / Llama 3]\n"
                "  M --> A[Grounded Response with Citations]\n"
            ),
            data_flow_description="Documents are chunked, embedded, and stored in vector DB. User queries trigger hybrid search, reranking, and grounded response synthesis.",
            system_boundaries="API layer protected via JWT bearer tokens and rate limiting.",
            external_dependencies=["OpenAI/Anthropic API keys", "Vector DB cluster"],
            assumptions=["Client will provide sample documents for initial embedding benchmark."],
            security_controls="Tenant-level data isolation in vector database.",
            layers=[
                ArchitectureLayer("Ingestion Layer", "Parses and embeds unstructured documents", ["PyPDF", "LangChain", "Tiktoken"], ["Python"]),
                ArchitectureLayer("Retrieval Layer", "Hybrid search and semantic ranking", ["Pinecone / Chroma", "RankBM25"], ["Vector Search"]),
                ArchitectureLayer("Serving Layer", "REST API and response streaming", ["FastAPI", "OpenAI API", "Pydantic"], ["Python"]),
            ]
        )

        nodes = [
            WorkflowNode("rag_1", "Discovery & Corpus Analysis", "phase", "Phase 1: Discovery", "Analyze documents, query patterns, and accuracy benchmarks.", ["Review docs", "Define eval set"], ["Sample docs"], ["Benchmark dataset"], ["Python"], [], "Evaluation dataset approved", "2-3 Days"),
            WorkflowNode("rag_2", "Ingestion & Vector Indexing", "task", "Phase 2: Ingestion", "Build semantic chunking and index documents into vector DB.", ["Chunking logic", "Vector indexing"], ["Documents"], ["Indexed Vector DB"], ["Pinecone", "Chroma"], ["rag_1"], "Embeddings indexed with metadata", "3-4 Days"),
            WorkflowNode("rag_3", "Hybrid Search & Reranker Optimization", "task", "Phase 3: Retrieval", "Implement dense + sparse hybrid search and reranker.", ["Vector search", "BM25 setup", "Reranker"], ["Vector DB"], ["Optimized Retriever"], ["LangChain", "HuggingFace"], ["rag_2"], "Recall@5 > 90%", "3-5 Days"),
            WorkflowNode("rag_4", "API & Citation Generation", "deliverable", "Phase 4: API & Guardrails", "Deploy FastAPI server returning stream responses with exact citations.", ["FastAPI endpoints", "Citation formatter"], ["Retriever"], ["REST API"], ["FastAPI", "Docker"], ["rag_3"], "Accurate answers with page citations", "3-4 Days"),
            WorkflowNode("rag_5", "Evaluation & Handover", "deliverable", "Phase 5: Handover", "Run RAGAS evaluation, document API, and deliver to client.", ["RAGAS benchmark", "Write docs"], ["API"], ["Evaluation Report & Code"], ["Ragas", "Swagger"], ["rag_4"], "Client sign-off", "2 Days"),
        ]

        edges = [
            WorkflowEdge("rag_1", "rag_2", "Index Knowledge Base"),
            WorkflowEdge("rag_2", "rag_3", "Configure Hybrid Search"),
            WorkflowEdge("rag_3", "rag_4", "Connect LLM & Guardrails"),
            WorkflowEdge("rag_4", "rag_5", "Run Benchmarks & Handover"),
        ]

        exec_plan = [
            ExecutionPhase("Phase 1: Knowledge Discovery & Chunking Strategy", "rag_p1", "Analyze document corpus and design chunking strategy.", ["Analyze document formatting", "Build benchmark query set"], "Corpus analysis", ["LangChain", "Tiktoken"], "Sample documents", "Kickoff", ["Chunking Specification"], "Approved evaluation metrics", "Document format inconsistencies", "3 Days"),
            ExecutionPhase("Phase 2: Vector Database Ingestion Pipeline", "rag_p2", "Build automated ingestion and metadata indexing.", ["Parse documents", "Generate embeddings", "Store in vector DB"], "Batch vectorization", ["Pinecone", "OpenAI"], "Vector DB access", "Phase 1", ["Indexed Vector Database"], "100% documents embedded with page metadata", "API rate limits", "4 Days"),
            ExecutionPhase("Phase 3: Hybrid Retrieval & Re-ranking", "rag_p3", "Implement hybrid search and cross-encoder reranker.", ["Configure BM25", "Set up Cohere/HuggingFace reranker"], "Multi-stage retrieval", ["HuggingFace", "Python"], "Indexed DB", "Phase 2", ["Retriever Module"], "Sub-second retrieval with high relevance", "Latency bottlenecks", "4 Days"),
            ExecutionPhase("Phase 4: Serving API & Factual Guardrails", "rag_p4", "Deploy FastAPI service with streaming and citation extraction.", ["Build FastAPI app", "Add prompt guardrails", "Add citations"], "FastAPI application", ["FastAPI", "Docker"], "Cloud server access", "Phase 3", ["Production REST API"], "Passed end-to-end question tests", "Hallucinations", "4 Days"),
            ExecutionPhase("Phase 5: Evaluation & Documentation", "rag_p5", "Benchmark system accuracy and deliver documentation.", ["Run RAGAS test suite", "Author API Swagger docs"], "Automated benchmarking", ["Ragas", "Markdown"], "Test queries", "Phase 4", ["Evaluation Report", "Runbook"], "Client sign-off", "Low evaluation score", "2 Days"),
        ]

        milestones = [
            MilestoneItem("Milestone 1: Knowledge Ingestion & Chunking", ["Sample embedding pipeline", "Vector DB setup"], "4-5 Days", "Kickoff", "Vector database indexed", True),
            MilestoneItem("Milestone 2: Hybrid Search & Citation Engine", ["Retriever optimization", "LLM citation synthesis"], "1.5 Weeks", "Milestone 1", "Working query endpoint with citations", True),
            MilestoneItem("Milestone 3: Production API & Evaluation Report", ["FastAPI docker deployment", "RAGAS benchmark report", "Docs"], "1 Week", "Milestone 2", "Live API & Benchmark documentation", True),
        ]

        return CompleteProposalData(
            job_title=job_title or "AI & RAG System Architect",
            job_description=job_description,
            client_name=client_name,
            client_company=client_company,
            freelancer_name=freelancer_name,
            freelancer_title=freelancer_title,
            freelancer_skills=freelancer_skills,
            portfolio_url=portfolio_url,
            project_budget=project_budget,
            expected_timeline=expected_timeline,
            custom_instructions=custom_instructions,
            executive_summary="Production RAG platform delivering verifiable, cited intelligence from proprietary enterprise documents without hallucinations.",
            understanding_of_requirements="The client needs an accurate, grounded AI system to answer complex user queries based on private document stores.",
            client_business_objective="Provide fast, reliable AI answers grounded strictly in verified company knowledge.",
            main_technical_problem="Preventing LLM hallucinations and delivering pinpoint document citations with low latency.",
            proposed_solution="Hybrid dense/sparse retrieval with cross-encoder reranking, vector database, and FastAPI streaming.",
            requirements_matrix=matrix,
            technical_architecture=tech_arch,
            workflow_nodes=nodes,
            workflow_edges=edges,
            execution_plan=exec_plan,
            milestones=milestones,
            testing_qa_strategy="Evaluation using RAGAS for faithfulness, answer relevance, and context recall on 100 test questions.",
            deployment_handover_strategy="Deliver Dockerized FastAPI app, OpenAPI Swagger docs, and complete administrative guide.",
            risks_and_mitigations=["Hallucinations: Guarded by strict system prompt constraints forbidding out-of-context speculation."],
            assumptions=["Client will provide representative query-answer pairs for benchmark calibration."],
            clarification_questions=["Do you have a preferred vector database (e.g. Pinecone, pgvector, Chroma, Qdrant)?", "Will this integrate into a web portal or Slack/Teams bot?"],
            cover_letter=cover_letter,
            metadata={"archetype": "ai_rag", "generator": "domain_synthesizer"}
        )

    def _synthesize_general_proposal(
        self,
        job_title: str,
        job_description: str,
        client_name: str,
        client_company: str,
        freelancer_name: str,
        freelancer_title: str,
        freelancer_skills: str,
        portfolio_url: str,
        project_budget: str,
        expected_timeline: str,
        custom_instructions: str,
        analysis: Optional["UniversalJobAnalysis"] = None,
    ) -> CompleteProposalData:
        """Full Stack Web / General Engineering Proposal — JD-aware, normalized, requirement-locked."""
        from modules.requirements_normalizer import normalize_job_requirements

        # ── Resolve analysis object & Normalized Requirements ─────────────────
        if analysis is None:
            analysis = UniversalJDAnalyzer.analyze(job_description, job_title)

        reqs = normalize_job_requirements(job_description=job_description, analysis=analysis, job_title=job_title)

        fe_stack   = reqs.frontend or (["React.js", "TypeScript"] if reqs.is_software else [])
        be_stack   = reqs.backend or (["Node.js", "Express.js"] if reqs.is_software else [])
        db_stack   = reqs.database or (["MongoDB"] if reqs.is_software else [])
        test_stack = reqs.testing or (["Jest", "Supertest"] if reqs.is_software else [])
        do_stack   = reqs.deployment or (["Docker", "AWS", "GitHub Actions"] if reqs.is_software else [])
        api_stack  = reqs.api or ["REST APIs"]
        auth_stack = reqs.authentication or ["JWT", "Refresh Tokens"]
        perm_stack = reqs.authorization or ["Admin/User RBAC"]

        fe_label   = reqs.frontend_summary
        be_label   = reqs.backend_summary
        db_label   = reqs.database_summary
        test_label = reqs.testing_summary
        do_label   = reqs.deployment_summary
        api_label  = reqs.api_summary
        auth_label = reqs.auth_summary

        primary_db = db_stack[0] if db_stack else "MongoDB"
        primary_be = be_stack[0] if be_stack else "Node.js"
        primary_fe = fe_stack[0] if fe_stack else "React.js"

        client_obj   = analysis.client_business_objective if analysis else ""
        main_problem = analysis.main_problem if analysis else ""
        features_str = ", ".join(reqs.features) if reqs.features else "SaaS dashboard workflows, charts, tables, search, filters, and pagination"
        models_str   = ", ".join(reqs.data_models) if reqs.data_models else "Users, Customers, and Subscriptions"

        # ── Cover Letter — natural developer voice, zero raw tech lists ────────
        salutation = f"Hi {client_name}," if client_name else "Hello,"

        # Natural feature description — avoid raw keyword dumps
        feature_parts = []
        if reqs.features:
            ui_features = [f for f in reqs.features if f.lower() not in ("saas dashboard", "responsive ui")]
            saas = any("saas" in f.lower() or "dashboard" in f.lower() for f in reqs.features)
            responsive = any("responsive" in f.lower() for f in reqs.features)
            if saas:
                feature_parts.append("a responsive SaaS dashboard")
            elif responsive:
                feature_parts.append("a responsive UI")
            if ui_features:
                feature_parts.append("with " + ", ".join(ui_features[:4]).lower())
        features_natural = " ".join(feature_parts) if feature_parts else "an interactive dashboard with charts, tables, search, filtering, and pagination"

        # Data models natural phrasing
        if reqs.data_models:
            models_natural = " and ".join(reqs.data_models[:3]).lower()
            models_display = f"{models_natural} records"
        else:
            models_natural = "core data"
            models_display = "core business records"

        # Natural DB phrasing
        if db_stack:
            db_sentence = f"I will design {db_label} schemas for {models_natural}, with compound indexes tailored to the application's actual filtering, search, and lookup requirements."
        else:
            db_sentence = ""

        # Natural Deployment phrasing
        if do_stack:
            if "Docker" in do_stack and "AWS" in do_stack and "GitHub Actions" in do_stack:
                deploy_sentence = "Docker will package the application into isolated containers, GitHub Actions will automate the build and test pipeline, and AWS will host the verified release in your target environment."
            elif "Docker" in do_stack and "AWS" in do_stack:
                deploy_sentence = "Docker will package the application into containers and AWS will host the verified release."
            else:
                deploy_sentence = f"The application will be packaged and deployed using {do_label}."
        else:
            deploy_sentence = ""

        # Professional closing: Only use name/title if verified, else neutral closing
        test_names = ("david miller", "freelancer", "[freelancer name]", "n/a", "none", "your name", "[your name]", "technical consultant")
        has_author = bool(freelancer_name and freelancer_name.lower().strip() not in test_names)
        if has_author:
            closing_block = f"Best regards,\n{freelancer_name}"
            if freelancer_title and freelancer_title.lower() not in ("technical architect & senior consultant", "full-stack solutions architect & software engineer"):
                closing_block += f"\n{freelancer_title}"
        else:
            closing_block = "Best regards,"

        # 1-2 focused clarification questions for cover letter
        cl_questions = []
        cl_questions.append("Do you have existing Figma wireframes available, or should interface design and screen layouts be included in the discovery phase?")
        cl_questions.append("Is there an existing codebase to extend, or is this a greenfield implementation from scratch?")
        cl_questions_text = "\n".join(f"{i+1}. {q}" for i, q in enumerate(cl_questions))

        cover_letter = (
            f"{salutation}\n\n"
            f"Your project requires {features_natural} supported by a secure {be_label} REST API and {db_label} for data persistence.\n\n"
            f"I have reviewed your requirements in detail. On the frontend, I will build {features_natural} using {fe_label}. "
            f"The backend will expose a versioned {api_label} service built with {be_label}, secured through {auth_label}. "
            f"{db_sentence} "
        )
        if test_stack:
            cover_letter += f"Automated unit and integration tests using {test_label} will verify every critical business flow before release. "
        if deploy_sentence:
            cover_letter += f"{deploy_sentence}\n\n"
        else:
            cover_letter += "\n\n"

        cover_letter += (
            f"I structure engagements around transparent milestones with verifiable acceptance criteria at each phase boundary, "
            f"so you have continuous visibility into functional deliverables before proceeding to the next stage.\n\n"
            f"Two quick questions to help prepare:\n"
            f"{cl_questions_text}\n\n"
            f"{closing_block}"
        )

        matrix_rows = [
            RequirementMapping(
                f"Frontend UI & Dashboards ({fe_label})",
                f"Develop responsive SaaS dashboard using {fe_label}, featuring {features_str.lower()}",
                "Phase 2: Core Development",
                f"Responsive {fe_label} client build",
                "All UI views render correctly and pass user acceptance testing across desktop and tablet viewports",
                "Confirmed"
            ),
            RequirementMapping(
                f"Backend Service & REST APIs ({be_label})",
                f"Implement modular REST APIs using {be_label}, secured with {auth_label}",
                "Phase 2: Core Development",
                f"Versioned REST API with OpenAPI documentation",
                "All endpoints return verified responses under authenticated, unauthenticated, and role-restricted requests",
                "Confirmed"
            ),
            RequirementMapping(
                f"Database Persistence & Schema ({db_label})",
                f"Design and optimize {db_label} document schemas for {models_str} with targeted indexes",
                "Phase 1: Architecture & Schema Design",
                f"{db_label} schema models with seed datasets",
                "Schema indexes confirmed and queries return within acceptable latency under representative test load",
                "Confirmed"
            ),
            RequirementMapping(
                f"Automated Testing & QA ({test_label})",
                f"Implement isolated unit and integration test suites using {test_label}",
                "Phase 3: Testing & QA",
                f"Comprehensive {test_label} test suite with coverage report",
                "All automated tests pass cleanly in local and CI environments with zero critical defects",
                "Confirmed"
            ),
            RequirementMapping(
                f"Deployment & CI/CD ({do_label})",
                f"Package application into Docker containers and configure automated deployment via {do_label}",
                "Phase 4: Deployment & Handover",
                f"Production deployment configuration, Dockerfile, and CI/CD workflow",
                "Automated build and deployment verified with active container health checks",
                "Confirmed"
            )
        ]
        matrix = matrix_rows

        # ── Architecture — decoupled, clean layers ───────────────────────────
        tech_arch = TechnicalArchitecture(
            overview=(
                f"The application uses a decoupled modern architecture: {fe_label} powers the client presentation layer, "
                f"communicating via authenticated REST APIs with an {be_label} service layer. "
                f"Access security is enforced with {auth_label}. "
                f"Data persistence is managed through {db_label}, with the entire stack deployed via {do_label}."
            ),
            mermaid_syntax="",
            data_flow_description=(
                f"Client requests flow over HTTPS to the {be_label} API layer, which validates JWT access tokens and RBAC permissions. "
                f"Business logic processes each request and interacts with {db_label} to persist {models_display}, "
                f"returning structured JSON responses to the {fe_label} dashboard."
            ),
            system_boundaries=f"Secured API perimeter enforcing JWT authentication, RBAC authorization, and input validation on all {be_label} endpoints.",
            external_dependencies=[
                f"Cloud infrastructure provider ({do_label})",
                "Design assets (Figma / UI mockups)",
            ],
            assumptions=["Client will provide cloud infrastructure access and third-party credentials prior to phase start."],
            security_controls="Environment variable secrets management; rate limiting; input sanitization on all endpoints; HTTPS-only communication; JWT expiration with refresh rotation.",
            layers=[
                ArchitectureLayer("Presentation Layer", f"Responsive single-page application built with {fe_label}", fe_stack, ["Responsive Layout", "State Management", "Charts & Tables"]),
                ArchitectureLayer("API & Services Layer", f"REST API service layer built with {be_label}", be_stack + api_stack, ["JWT Authentication", "Role-Based Access Control", "Input Validation"]),
                ArchitectureLayer("Persistence Layer", f"Document database layer using {db_label}", db_stack, [f"{m} Schemas" for m in reqs.data_models[:3]] + ["Query Indexing"]),
                ArchitectureLayer("DevOps & Infrastructure", f"Containerization and automated deployment via {do_label}", do_stack, ["Docker Containerization", "GitHub Actions CI/CD", "AWS Cloud Deployment"]),
            ]
        )

        # ── Workflow Nodes — exact 7-step sequence matching user specification ──
        nodes = [
            WorkflowNode(
                "step_1", "Requirements & Discovery", "phase", "Phase 1: Discovery",
                f"Establish technical specification, data requirements for {models_str}, and UI architecture.",
                ["Review JD requirements", "Define data schemas and indexes", f"Draft {fe_label} component hierarchy and routes"],
                ["Client JD"], ["Signed Technical Specification"], ["Notion / Docs"],
                [], "Technical specification approved by client", "2-3 Days"
            ),
            WorkflowNode(
                "step_2", "UI and Architecture Design", "task", "Phase 2: Design & Planning",
                f"Design responsive UI wireframes, REST API endpoints, and {db_label} schemas.",
                ["Review Figma / wireframes", f"Draft {be_label} REST API contracts", "Model database collections and index strategies"],
                ["Specification Document"], ["UI Wireframes", "API Contract"], ["Figma", "Postman"],
                ["step_1"], "Design assets and contracts approved", "2-3 Days"
            ),
            WorkflowNode(
                "step_3", f"{fe_label} Dashboard + {be_label} APIs", "task", "Phase 3: Core Implementation",
                f"Build modular {be_label} endpoints with {auth_label} and develop {fe_label} dashboard with {features_str.lower()}.",
                [f"Build {be_label} API endpoints", f"Develop {fe_label} components", "Implement JWT token validation and RBAC guards"],
                ["API Contracts", "UI Designs"], ["Functional Application Build"],
                [primary_fe, primary_be],
                ["step_2"], "All core API routes and UI views functional in dev environment", "5-8 Days"
            ),
            WorkflowNode(
                "step_4", f"{db_label} Integration & Indexing", "task", "Phase 4: Database Integration",
                f"Integrate {db_label} persistence layer with optimized queries and indexes for {models_str}.",
                [f"Implement {db_label} models and validation", "Build indexing strategy for fast lookup and filtering", "Seed test data"],
                ["Application Build"], ["Integrated Persistence Layer"],
                [primary_db],
                ["step_3"], "Data persistence verified with zero schema validation errors", "2-3 Days"
            ),
            WorkflowNode(
                "step_5", f"{test_label} Automated Testing", "task", "Phase 5: Automated Testing & QA",
                f"Execute unit and integration test suites using {test_label}; verify authenticated and restricted access.",
                [f"Write {test_label} unit tests for controllers", f"Write {test_label} integration tests for API endpoints", "Validate RBAC permission barriers"],
                ["Integrated Build"], ["Automated Test Report"],
                test_stack if test_stack else ["Jest", "Supertest"],
                ["step_4"], "All automated test suites pass cleanly with complete test report", "3-4 Days"
            ),
            WorkflowNode(
                "step_6", "Client Review & UAT Sign-off", "decision", "Phase 6: Acceptance Gate",
                "Deploy build to staging environment for structured client demonstration and user acceptance testing.",
                ["Deploy staging release", "Conduct client walkthrough demonstration", "Review acceptance criteria"],
                ["Staging Build"], ["Client UAT Approval"], ["Staging Environment"],
                ["step_5"], "Client confirms functional acceptance and signs off for production go-live", "2-3 Days"
            ),
            WorkflowNode(
                "step_7", f"{do_label} Deployment & Handover", "deliverable", "Phase 7: Production Release & Handover",
                f"Deploy production application via {do_label}; deliver full source code repository, documentation, and walkthrough.",
                [f"Package containers and trigger {do_label} pipeline", "Verify production health checks", "Deliver repository, runbook, and recorded walkthrough"],
                ["Tested Build"], ["Live Production Application", "Deployment Runbook", "API Documentation"],
                do_stack if do_stack else ["Docker", "AWS", "GitHub Actions"],
                ["step_6"], "Live system verified operational; client handover completed", "1-2 Days"
            ),
        ]

        edges = [
            WorkflowEdge("step_1", "step_2", "Requirements Confirmed"),
            WorkflowEdge("step_2", "step_3", "Designs & Contracts Approved"),
            WorkflowEdge("step_3", "step_4", "Core Components Functional"),
            WorkflowEdge("step_4", "step_5", f"Submit to {test_label} Suite"),
            WorkflowEdge("step_5", "step_6", "Automated Tests Passed"),
            WorkflowEdge("step_6", "step_7", "Client UAT Approved → Deploy"),
        ]

        # ── Execution Phases — clean professional titles, zero gen_ IDs ──────
        exec_plan = [
            ExecutionPhase(
                "Phase 1: Architecture, Discovery & Data Schema Design", "phase_1",
                f"Finalize requirements, define {db_label} schemas for {models_str}, draft {api_label} contracts, and confirm architectural boundaries.",
                [f"Review JD requirements and confirm {fe_label} + {be_label} scope", f"Design {db_label} schemas, validation rules, and indexes", "Draft REST API contract specifications", "Confirm deployment environment requirements"],
                "Collaborative discovery with client review and sign-off",
                fe_stack + be_stack + db_stack,
                "Client JD and any existing design assets", "Kickoff",
                ["Approved Technical Specification", f"{db_label} Schema Design Document"],
                "Client-approved technical specification document",
                "Ambiguous requirements or missing design assets", "3 Days"
            ),
            ExecutionPhase(
                "Phase 2: Backend REST API & Frontend Dashboard Development", "phase_2",
                f"Implement {be_label} endpoints with {auth_label}, build {fe_label} UI with {features_str.lower()}, and connect {db_label}.",
                [f"Implement {be_label} routes, controllers, and error handling", f"Build {fe_label} pages with responsive tables, charts, and filters", f"Connect {db_label} with optimized data queries", "Implement JWT access and refresh token authentication with RBAC"],
                "Iterative development with regular progress updates and weekly feature demos",
                fe_stack + be_stack + db_stack,
                "Approved specification and necessary credentials", "Phase 1",
                ["Working development build", "OpenAPI / Postman collection"],
                "All specified features functional in development environment",
                "Scope adjustments; unclear UI edge cases", "6-8 Days"
            ),
            ExecutionPhase(
                "Phase 3: Automated Testing, Security & Quality Assurance", "phase_3",
                f"Execute unit tests and integration tests with {test_label}, deploy to staging, and conduct structured client UAT.",
                [f"Write {test_label} unit and API integration tests", "Deploy build to staging environment", "Execute structured UAT validation script with client", "Resolve all identified functional defects"],
                "Test-driven verification with documented client sign-off",
                test_stack if test_stack else ["Jest", "Supertest"],
                "Staging environment access", "Phase 2",
                ["Automated test report", "Client UAT sign-off document"],
                "Zero critical defects; all automated test suites pass",
                "Edge-case data handling; environment configuration discrepancies", "3-4 Days"
            ),
            ExecutionPhase(
                "Phase 4: Production Deployment & System Handover", "phase_4",
                f"Deploy to production via {do_label}, deliver complete documentation, and conduct a recorded walkthrough session.",
                [f"Configure {do_label} production deployment pipeline", "Deploy live application with automated health checks", "Deliver README, API documentation, and environment configuration guide", "Conduct recorded client handover and walkthrough session"],
                "Structured deployment with active health verification and environment validation",
                do_stack if do_stack else ["Docker", "GitHub Actions", "AWS"],
                "Production hosting credentials", "Phase 3",
                ["Live production application", "Deployment runbook", "API documentation", "Recorded walkthrough session"],
                "Live system health checks pass; client confirms operational acceptance",
                "DNS propagation delays; cloud credential provisioning lead times", "2 Days"
            ),
        ]

        # ── Milestones — clean professional milestones ────────────────────────
        milestones = [
            MilestoneItem(
                "Milestone 1: Technical Specification, Data Schema & Architecture",
                [
                    "Signed technical specification document",
                    f"{db_label} schema design for {models_str} with index definitions",
                    f"{api_label} contract (OpenAPI / Postman collection)",
                    f"{fe_label} component structure and routing blueprint",
                ],
                "1 Week", "Kickoff",
                f"Client-approved specification and {db_label} schema; basic service skeleton operational",
                True
            ),
            MilestoneItem(
                "Milestone 2: Core Backend API & Frontend Dashboard Development",
                [
                    f"All {be_label} REST endpoints operational with {auth_label}",
                    f"All {fe_label} dashboard views built (charts, tables, search, filters, pagination)",
                    f"{db_label} integrated with test seed data",
                    "Application deployed to accessible staging environment",
                ],
                "1.5 – 2 Weeks", "Milestone 1",
                "Functional application running on staging; all core features demonstrable to client",
                True
            ),
            MilestoneItem(
                "Milestone 3: Automated Testing, UAT Verification & Production Go-Live",
                [
                    f"{test_label} test suites passing with complete test report",
                    "Client UAT review and sign-off",
                    f"Production deployment via {do_label}",
                    "README, API documentation, and recorded client walkthrough",
                ],
                "3-5 Days", "Milestone 2",
                "Live production system verified; all documentation and code handed over",
                True
            ),
        ]

        # ── Smart, Non-Duplicated Clarification Questions ─────────────────────
        smart_questions = [
            "Is there an existing codebase or repository to extend, or is this a greenfield implementation from scratch?",
            f"Do you have existing Figma designs or wireframes ready, or should UI design and component planning be included in the discovery phase?",
        ]
        if "subscription" in job_description.lower() or "subscriptions" in models_str.lower():
            smart_questions.append("Which subscription or payment provider (such as Stripe) should be integrated for customer billing, if any?")
        if "aws" in job_description.lower():
            smart_questions.append("Which specific AWS hosting environment is already provisioned or preferred (e.g., ECS, Elastic Beanstalk, EC2, or App Runner)?")
        elif do_stack:
            smart_questions.append("Do you have a preferred cloud hosting environment for the production deployment?")

        # Semantic deduplication
        deduped_questions = []
        seen_keys = set()
        for q in smart_questions:
            q_lower = q.lower()
            if "codebase" in q_lower or "greenfield" in q_lower:
                key = "codebase"
            elif "figma" in q_lower or "wireframe" in q_lower:
                key = "design"
            elif "payment" in q_lower or "stripe" in q_lower or "subscription" in q_lower:
                key = "payment"
            elif "aws" in q_lower or "hosting" in q_lower or "cloud" in q_lower:
                key = "hosting"
            else:
                key = q_lower[:30]
            if key not in seen_keys:
                seen_keys.add(key)
                deduped_questions.append(q)

        return CompleteProposalData(
            job_title=job_title or "Full Stack Technical Consultant",
            job_description=job_description,
            client_name=client_name,
            client_company=client_company,
            freelancer_name=freelancer_name if has_author else "",
            freelancer_title=freelancer_title if has_author else "",
            freelancer_skills=freelancer_skills,
            portfolio_url=portfolio_url,
            project_budget=project_budget,
            expected_timeline=expected_timeline,
            custom_instructions=custom_instructions,
            executive_summary=(
                f"This proposal outlines a complete, production-grade technical solution for '{job_title or 'the client project'}'. "
                f"The architecture is requirement-locked to the exact stack specified in the job description: "
                f"{fe_label} on the frontend, {be_label} for the backend REST APIs, {db_label} for data persistence, and {do_label} for deployment. "
                "The delivery plan is built upon three foundational engineering principles: "
                "(1) decoupled modular architecture with clean separation of concerns; "
                "(2) milestone-based delivery with explicit client acceptance gates at every phase boundary; and "
                f"(3) comprehensive automated testing with {test_label} to ensure production stability, performance, and long-term maintainability."
            ),
            understanding_of_requirements=(
                f"Based on a rigorous analysis of your job description, the core technical requirements include:\n"
                f"1. **Frontend:** {fe_label} — responsive UI featuring {features_str.lower()}.\n"
                f"2. **Backend API:** {be_label} — secure REST endpoints with {auth_label}.\n"
                f"3. **Database:** {db_label} — data models for {models_str} with query optimization and indexing.\n"
                f"4. **Testing:** {test_label} — automated unit and integration tests verifying all core business workflows.\n"
                f"5. **Deployment:** {do_label} — containerized production deployment with automated CI/CD pipelines.\n"
                f"6. **Strict Tech Constraints:** Zero introduction of unrequested technologies."
            ),
            client_business_objective=(
                client_obj if client_obj else
                f"Deliver a robust, production-ready SaaS application using {fe_label} and {be_label}, "
                f"providing secure access and high responsiveness with verifiable milestones and transparent communication."
            ),
            main_technical_problem=(
                main_problem if main_problem else
                f"Building a production-hardened SaaS platform with {fe_label} and {be_label} that achieves seamless client-side performance, "
                f"bulletproof authentication via {auth_label}, and rapid query execution on {db_label}, verified by automated {test_label} suites."
            ),
            proposed_solution=(
                f"The proposed solution uses {fe_label} for the client presentation layer, communicating exclusively through a versioned REST API "
                f"built with {be_label}. The backend enforces strict request validation, JWT authentication with refresh token rotation, and "
                f"Admin and User role-based access control (RBAC). Data persistence is managed through {db_label}, with schemas designed for {models_natural} "
                f"and compound indexes tailored to the application's actual filtering and query requirements. Automated test suites using {test_label} "
                f"validate critical business flows before every release. Docker packages the application into production containers, "
                f"GitHub Actions automates continuous testing and integration, and AWS hosts the verified build with automated health checks, "
                f"faithfully implementing every requirement specified in the job description."
            ),
            requirements_matrix=matrix,
            technical_architecture=tech_arch,
            workflow_nodes=nodes,
            workflow_edges=edges,
            execution_plan=exec_plan,
            milestones=milestones,
            testing_qa_strategy=(
                f"**Unit Testing:** Core business logic controllers, utility functions, and authentication middlewares in {be_label} "
                f"are validated using isolated unit tests with {test_label}.\n\n"
                f"**API Integration Testing:** {be_label} REST API endpoints are tested using {test_label}, verifying full request-response cycles, "
                f"JWT token validation, RBAC permission barriers, data persistence in {db_label}, and structured error responses.\n\n"
                f"**Staging Verification:** The application is deployed to an isolated staging environment mirroring production ({do_label}) "
                "for pre-release validation.\n\n"
                "**User Acceptance Testing (UAT):** A structured client walkthrough and UAT review session is conducted against documented acceptance criteria "
                "before initiating production deployment."
            ),
            deployment_handover_strategy=(
                f"**Containerization ({do_label}):** Application services are packaged into production-optimized multi-stage Docker containers "
                "with non-root security profiles and reproducible configurations.\n\n"
                f"**Automated CI/CD Pipeline:** The {do_label} pipeline automatically executes linter checks and the {test_label} test suite "
                "on each pull request, deploying cleanly to the target environment upon verified merge.\n\n"
                "**Environment & Secrets Management:** Configuration and sensitive credentials are encrypted and injected via environment variables "
                "managed within the hosting platform's secrets store.\n\n"
                "**Production Go-Live:** Deployment is executed with active health checks to ensure availability, accompanied by a documented operational runbook.\n\n"
                "**Handover Deliverables:** Full Git source repository access; setup, migration, and deployment documentation; "
                f"{api_label} documentation (OpenAPI / Postman collection); and a recorded knowledge transfer walkthrough."
            ),
            risks_and_mitigations=[
                "Scope Management: Any scope modifications will be formally captured in a written change log with updated acceptance criteria before implementation.",
                f"API & External Service Resilience: Structured error handling and graceful fallbacks implemented in {be_label} to handle connection delays gracefully.",
                f"Infrastructure Lead Times: Required cloud credentials for {do_label} requested during Discovery so that staging is ready well ahead of deployment.",
                "Specification Alignment: A client-approved technical specification document is signed off before writing feature implementation code.",
                f"{db_label} Query Performance: Query profiles and indexes are established during schema design to ensure fast read and write throughput.",
            ],
            assumptions=[
                f"Client will provide {do_label} hosting credentials and target account access during the first week.",
                "Third-party API keys and external account permissions will be made available when required for integration.",
                "Client is available for brief review sessions at key milestone acceptance gates.",
                f"Design assets or wireframe guidance for the {fe_label} UI will be provided or agreed upon during Discovery.",
                f"The tech stack is locked to {fe_label}, {be_label}, {db_label}, and {do_label} as specified in the job description.",
            ] + (analysis.scope_and_constraints if analysis and analysis.scope_and_constraints else []),
            clarification_questions=deduped_questions,
            cover_letter=cover_letter,
            metadata={"archetype": "general_engineering", "generator": "domain_synthesizer"}
        )

    # ================= Individual Section Regenerator Methods ================= #

    def regenerate_workflow(
        self,
        proposal: CompleteProposalData,
        custom_instructions: str = ""
    ) -> CompleteProposalData:
        """Regenerates only the workflow nodes and edges based on updated instructions or scope."""
        archetype = self.detect_project_archetype(proposal.job_description, proposal.job_title)
        fresh = self._synthesize_domain_proposal(
            proposal.job_title, proposal.job_description, proposal.client_name,
            proposal.client_company, proposal.freelancer_name, proposal.freelancer_title,
            proposal.freelancer_skills, proposal.portfolio_url, proposal.project_budget,
            proposal.expected_timeline, custom_instructions or proposal.custom_instructions,
            archetype
        )
        proposal.workflow_nodes = fresh.workflow_nodes
        proposal.workflow_edges = fresh.workflow_edges
        return proposal

    def regenerate_architecture(
        self,
        proposal: CompleteProposalData,
        custom_instructions: str = ""
    ) -> CompleteProposalData:
        """Regenerates only the technical architecture layer and diagrams."""
        archetype = self.detect_project_archetype(proposal.job_description, proposal.job_title)
        fresh = self._synthesize_domain_proposal(
            proposal.job_title, proposal.job_description, proposal.client_name,
            proposal.client_company, proposal.freelancer_name, proposal.freelancer_title,
            proposal.freelancer_skills, proposal.portfolio_url, proposal.project_budget,
            proposal.expected_timeline, custom_instructions or proposal.custom_instructions,
            archetype
        )
        proposal.technical_architecture = fresh.technical_architecture
        return proposal

    def regenerate_cover_letter(
        self,
        proposal: CompleteProposalData,
        custom_instructions: str = ""
    ) -> CompleteProposalData:
        """Regenerates only the Upwork cover letter."""
        archetype = self.detect_project_archetype(proposal.job_description, proposal.job_title)
        fresh = self._synthesize_domain_proposal(
            proposal.job_title, proposal.job_description, proposal.client_name,
            proposal.client_company, proposal.freelancer_name, proposal.freelancer_title,
            proposal.freelancer_skills, proposal.portfolio_url, proposal.project_budget,
            proposal.expected_timeline, custom_instructions or proposal.custom_instructions,
            archetype
        )
        proposal.cover_letter = fresh.cover_letter
        return proposal
