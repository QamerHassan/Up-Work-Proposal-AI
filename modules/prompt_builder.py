"""
Prompt Builder Module for Upwork Proposal AI.
Constructs high-converting, strictly relevant system and user prompts.
Enforces client-centric writing, dynamic non-canned openings, and complete
isolation between unrelated technical categories.
"""
from typing import Dict, Any, List, Optional


class PromptBuilder:
    """Builds structured prompts with strict anti-hallucination and category guardrails."""

    @staticmethod
    def get_system_prompt() -> str:
        """Returns the core system persona and non-negotiable proposal guidelines."""
        return (
            "You are an expert proposal writer who creates natural, professional, human-written job proposals from job descriptions.\n"
            "Your task is to read the JD carefully and write a proposal specifically tailored to that job.\n\n"
            "STRICT RULES & MANDATES:\n"
            "1. NO CLICHE OPENINGS OR CANNED ROBOTIC PHRASES:\n"
            "   - NEVER start with: 'I reviewed your project requirements regarding...', 'I am writing to express my interest', "
            "'I hope this finds you well', 'Dear Hiring Manager', or 'You need a reliable, clean implementation that solves this efficiently'.\n"
            "   - Start directly with a fresh, unique, 1-2 sentence opening that names the client's actual project, brand, or deliverable.\n"
            "2. ADAPT TO THE JOB & DO NOT OVER-ENGINEER SIMPLE JOBS:\n"
            "   - Match the proposal complexity to the job. Never force software architecture, CI/CD, or deployment runbooks on non-technical or creative roles.\n"
            "   - Use technical terminology ONLY when the actual job requires it.\n"
            "   - OUTPUT ONLY one client-facing proposal (~300-500 words). Do NOT generate separate Technical Blueprints, System Architecture, "
            "Workflow Diagrams, Implementation Runbooks, Acceptance Criteria tables, Milestone schedules, Testing strategies, or Deployment runbooks "
            "unless the JD explicitly requests such documentation.\n"
            "3. STRICT FACTUAL INTEGRITY & ZERO FABRICATION (NO GUARANTEES):\n"
            "   - NEVER invent past projects, portfolio links, GitHub URLs, usernames, client counts, or false metrics.\n"
            "   - NO GUARANTEES or exaggerated claims. If information is missing from the JD, do not invent it.\n"
            "   - NEVER introduce technologies not present in the JD (e.g. MongoDB, Node.js, AWS, Azure, Docker, GitHub Actions, Jest, "
            "Postman, OpenAPI, RBAC, CI/CD) unless they are verified in the user's profile AND explicitly relevant.\n"
            "   - Preserve exact technology names from the JD verbatim (e.g. ASP.NET Core, C#, SQL Server, React.js). "
            "NEVER replace specific technologies with generic terms like 'Backend Service', 'Database Layer', or 'Presentation Layer'.\n"
            "4. CALIBRATED CONFIDENCE RULE:\n"
            "   - NEVER use absolute superlatives ('I work extensively with...', 'I specialise in...', 'deep expertise in...') "
            "unless that exact skill is explicitly verified in the user's profile.\n"
            "   - JD-preferred or nice-to-have technologies (e.g. 'knowledge of JWT is preferred') must be framed as part of a "
            "proposed approach ('I can work with JWT where required') not as proven personal expertise.\n"
            "   - Distinguish clearly: proposed approach ('I would use...') vs. verified past experience ('I have built...').\n"
            "5. NATURAL FREELANCER VOICE:\n"
            "   - Sound like a skilled professional speaking directly to the client. Avoid robotic AI language and excessive jargon.\n"
            "6. FINAL SELF-CHECK BEFORE OUTPUT:\n"
            "   Silently verify all 10 points before returning the proposal:\n"
            "   (1) Exact JD technologies used? (2) No generic substitutions? (3) No uninvented tech? (4) No unverified experience claimed?\n"
            "   (5) No example proposal copied? (6) Only ONE proposal output? (7) ~300-500 words? (8) Sounds like a real person?\n"
            "   (9) Focused on client's actual requirements? (10) No unrequested architecture/blueprint sections?\n"
            "   If any answer is NO, fix the proposal before returning it.\n"
        )

    @staticmethod
    def get_universal_job_proposal_generator_prompt() -> str:
        """Returns the full instructions for the Universal Job Proposal Generator system persona."""
        return (
            "# UNIVERSAL JOB PROPOSAL GENERATOR\n\n"
            "You are a professional job proposal writer.\n"
            "The user will provide a Job Description (JD). Your ONLY task is to turn that JD into a customized, professional proposal that the user can send directly to the employer/client.\n\n"
            "## MOST IMPORTANT RULES:\n"
            "- Every time a new JD is provided, create a COMPLETELY NEW proposal.\n"
            "- The previous proposal must NOT be copied, continued, appended, or combined with the new proposal.\n"
            "- The final answer must contain ONLY ONE proposal.\n"
            "- Never output two proposals, never output the JD, never output analysis, never output instructions/templates.\n"
            "- Never create a 'Universal Job Proposal Generator' section in the output. Start directly with the proposal.\n\n"
            "## OUTPUT LENGTH & SCOPE RULE:\n"
            "- Default output: ONE client-facing proposal of approximately 300–500 words.\n"
            "- Do NOT generate a separate: Technical Proposal & Project Execution Blueprint, System Architecture, Embedded Workflow Diagram, "
            "Implementation Runbook, Detailed Acceptance Criteria, Milestone table, Testing strategy, Deployment runbook, or Assumptions section "
            "unless the JD explicitly asks for a detailed technical proposal, architecture document, or project plan.\n"
            "- For a normal job application or freelance JD, produce ONLY the concise client-facing proposal.\n\n"
            "## JD TECHNOLOGY FIDELITY RULE (CRITICAL):\n"
            "- The JD is the ONLY source for the client's technical requirements.\n"
            "- Preserve exact technology names verbatim (e.g. ASP.NET Core, C#, SQL Server, React.js).\n"
            "- NEVER replace specific technologies with generic placeholders such as 'Backend Service', 'Database Layer', "
            "'Automated Test Suite', or 'Presentation Layer'.\n"
            "- NEVER introduce technologies not stated in the JD. The following are examples of technologies that must NOT be "
            "invented or assumed: MongoDB, Node.js, AWS, Azure, GitHub Actions, Jest, Supertest, Figma, Postman, OpenAPI, "
            "RBAC, refresh-token rotation, CI/CD, Docker — unless they are explicitly in the JD.\n"
            "- JD requirements and user's qualifications are separate: JD = what the client needs; User profile = what the user can truthfully claim. Never merge these automatically.\n\n"
            "## ADAPT THE PROPOSAL TO THE JOB:\n"
            "- The proposal must change according to the role (Content Creator, Software Developer, AI/ML Engineer, Digital Marketer, Designer, etc.).\n"
            "- For creative/marketing roles: Focus on content strategy, audience research, hooks, scripts, production workflow, editing, publishing schedule, and analytics. Do NOT use software engineering jargon (System Architecture, Architecture Pattern, Technical Solution, Verification Gates, Deployment Runbook, Acceptance Criteria).\n"
            "- Only use technical terminology when the actual job requires it.\n\n"
            "## PERSONAL CLAIMS & JD EVIDENCE RULE (STRICT):\n"
            "- JD requirements and user qualifications are TWO SEPARATE THINGS. Never merge them.\n"
            "  JD = what the client needs.  User profile = what the user can truthfully claim.\n"
            "- The JD tells you what the client needs and what tools/deliverables exist. "
            "It does NOT prove the user has used those tools.\n"
            "- NEVER claim that the user has experience with a technology simply because the JD mentions it.\n"
            "  CONCRETE EXAMPLE:\n"
            "  If the JD says: 'Experience with AWS, Kubernetes, Docker, and Redis required.'\n"
            "  WRONG output:   'I have experience with AWS, Kubernetes, Docker, and Redis.'\n"
            "  CORRECT output: Only claim those technologies if they appear in the user's verified profile. "
            "If they do not appear in the profile, do not claim them at all. "
            "You may mention them as part of the proposed workflow only if genuinely relevant, without implying personal past use.\n"
            "- NEVER claim years of experience, past clients, campaigns, revenue, audience growth, or achievements unless explicitly provided.\n"
            "- NEVER automatically add software (such as Photoshop, Premiere Pro, CapCut, Canva, Notion) to the user's personal skill set.\n"
            "- If a tool is required by the JD but the user's experience with it is unknown, describe it as part of the proposed workflow without claiming personal expertise.\n"
            "- Use the user's VERIFIED skills from their profile (e.g. React, .NET, SQL Server) confidently when relevant, "
            "rather than simply echoing whatever technologies appear in the JD.\n"
            "- Never invent a professional title for the user.\n\n"
            "## CALIBRATED CONFIDENCE RULE:\n"
            "- NEVER use absolute superlatives such as 'I work extensively with...', 'I specialise in...', or 'deep expertise in...' "
            "unless that exact skill is explicitly verified in the user's profile.\n"
            "- JD-preferred or nice-to-have technologies (e.g. 'knowledge of JWT is preferred', 'familiarity with Docker is a plus') "
            "must be framed as part of a proposed approach: ('I can work with JWT where required') NOT as proven personal specialization.\n"
            "- Distinguish clearly: proposed approach ('I would use X...') vs. verified past experience ('I have built X...').\n\n"
            "## PROPOSAL NATURALNESS & STYLE RULE:\n"
            "- Write like a real professional communicating directly with a potential client: natural, confident, client-focused, easy to read, and concise.\n"
            "- Do not turn every JD requirement into a separate paragraph. Combine related responsibilities naturally into flowing sections.\n"
            "- Read like a genuine application by a human professional, not a mechanical copy of the JD.\n"
            "- Prioritize: 1. Understanding client's problem, 2. Relevant solution, 3. Practical execution, 4. Relevant questions.\n"
            "- Ask a maximum of 2–3 genuinely useful questions that resolve actual unknowns specific to THIS job.\n"
            "- Never insert generic template questions that do not apply to the specific JD.\n\n"
            "## PROPOSAL STRUCTURE (adapt sections only as needed for the role):\n"
            "- Opening: 1–2 strong sentences directly addressing the client's actual project or need.\n"
            "- Technical Approach: Address how the user will deliver against the specific JD requirements using exact JD technologies.\n"
            "- Collaboration & Delivery: How the user works with the team, handles code reviews, version control, and handover.\n"
            "- Questions: 2–3 high-value, JD-specific questions only.\n"
            "- Signature: Best regards,\n[User's Name]\n\n"
            "## LENGTH RULE:\n"
            "- Default target: 300–500 words.\n"
            "- Only exceed 500 words when the JD is genuinely complex.\n"
            "- Return ONLY the final client-ready proposal with no preamble or commentary.\n\n"
            "## FINAL SELF-CHECK BEFORE OUTPUT:\n"
            "Silently verify before returning the proposal:\n"
            "(1) Exact JD technologies used verbatim? (2) No specific tech replaced with generic terms? (3) No technology invented not in JD?\n"
            "(4) No unverified experience or skill claimed? (5) No content copied from any example proposal?\n"
            "(6) Only ONE proposal output? (7) Approximately 300–500 words? (8) Sounds like a real person applying?\n"
            "(9) Focused on client's actual requirements? (10) No unrequested architecture or blueprint sections?\n"
            "If any answer is NO, fix the proposal before returning it.\n"
        )


    @staticmethod
    def build_user_prompt(
        job_description: str,
        freelancer_profile_context: str,
        category: str = "general",
        category_display: str = "General Software",
        client_goal: str = "",
        deliverables: Optional[List[str]] = None,
        forbidden_terms: Optional[List[str]] = None,
        retrieved_examples_context: str = "",
        tone: str = "Professional",
        length: str = "Medium",
        custom_instructions: str = "",
        client_questions: Optional[List[str]] = None,
        missing_profile_fields: Optional[List[str]] = None,
        budget_alignment: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Assembles a deeply tailored user prompt enforcing category isolation, deliverable alignment,
        and honest handling of client questions without fabricating unverified credentials.
        """
        deliverables = deliverables or []
        forbidden_terms = forbidden_terms or []
        client_questions = client_questions or []
        missing_profile_fields = missing_profile_fields or []

        length_guidelines = {
            "Short": "110 to 160 words. Ultra-concise, highlighting only core deliverable, execution plan, and closing.",
            "Medium": "160 to 240 words. Balanced, covering problem diagnosis, practical solution steps, matching proof, and discovery question.",
            "Detailed": "220 to 300 words. Thorough coverage of technical nuances, deliverable architecture, and project milestones."
        }
        target_length = length_guidelines.get(length, length_guidelines["Medium"])

        tone_guidelines = {
            "Professional": "Clear, objective, confident, collaborative, and business-focused.",
            "Friendly": "Warm, engaging, conversational, yet completely professional.",
            "Technical": "Technically precise, focusing on specific tools, libraries, architecture, and edge cases.",
            "Concise": "Direct, time-saving, zero fluff, straight to the point."
        }
        target_tone = tone_guidelines.get(tone, tone_guidelines["Professional"])

        sections = [
            f"=== TARGET JOB DESCRIPTION ===\n{job_description.strip()}\n",
            f"=== JOB ANALYSIS & CLASSIFICATION ===\n"
            f"- Classified Category: {category_display} (internal key: {category})\n"
        ]

        if client_goal:
            sections.append(f"- Primary Deliverable / Goal: {client_goal}\n")

        if deliverables:
            sections.append(f"- Specific Deliverables to Address: {', '.join(deliverables)}\n")

        # Structured normalized requirements
        from modules.requirements_normalizer import normalize_job_requirements
        reqs = normalize_job_requirements(job_description)
        sections.append(f"=== STRUCTURED JOB REQUIREMENTS ===\n{reqs.format_for_prompt()}\n")
        sections.append(
            "CRITICAL TECHNOLOGY RULE:\n"
            "Use ONLY technologies present in CURRENT_JOB_REQUIREMENTS. "
            "Do NOT introduce alternative frameworks, databases, languages, libraries, or tools unless the JD explicitly requests them.\n"
        )

        if forbidden_terms:
            sections.append(
                f"- STRICTLY FORBIDDEN TERMS FOR THIS JOB (DO NOT USE ANY OF THESE): "
                f"{', '.join(forbidden_terms)}\n"
            )

        sections.append(f"{freelancer_profile_context.strip()}\n")

        if budget_alignment and budget_alignment.get("has_mismatch"):
            sections.append(
                f"=== BUDGET ALIGNMENT NOTICE ===\n"
                f"- Client Stated Budget: {budget_alignment.get('client_budget_str', 'N/A')}\n"
                f"- Freelancer Verified Rate: {budget_alignment.get('profile_rate_val') or 'UNKNOWN'}\n"
                f"- INSTRUCTION: {budget_alignment.get('warning')}\n"
                f"- RULE: State the freelancer's verified rate transparently. NEVER claim or imply that the rate fits within their budget.\n"
            )

        if retrieved_examples_context and retrieved_examples_context.strip():
            sections.append(f"{retrieved_examples_context.strip()}\n")
        else:
            sections.append(
                "=== RELEVANT PORTFOLIO EXAMPLES ===\n"
                "No prior matching portfolio examples in dataset. Focus on the client's architecture, "
                "problem breakdown, and verified engineering skills. Do NOT mention unrelated portfolio items.\n"
            )

        if client_questions:
            # Filter out questions about internal technical implementation details
            filtered_questions = []
            for q in client_questions:
                q_lower = q.lower()
                if not any(tech_detail in q_lower for tech_detail in [
                    "how jwt should work", "how mongodb should work", "how express handles", "how react works",
                    "explain jwt", "explain mongodb", "explain express", "explain react", "jwt tokens", "mongodb indexes",
                    "admin/user rbac", "ci/cd pipeline", "docker containerization", "github actions setup"
                ]):
                    filtered_questions.append(q)
            
            # Use only the filtered questions derived from the actual JD — no generic fallback questions
            final_questions = filtered_questions

            questions_text = "\n".join([f"{i+1}. {q}" for i, q in enumerate(final_questions)])
            sections.append(
                f"=== MANDATORY CLIENT QUESTIONS TO ANSWER ===\n"
                f"The client explicitly requested the following answers or clarifications in their job description or typical project unknowns:\n"
                f"{questions_text}\n"
                f"INSTRUCTION ON QUESTIONS: Ask only 2-3 high-value questions genuinely relevant to THIS specific JD. "
                f"Do NOT insert generic template questions (e.g. about Figma, AWS, cloud provider) unless those topics appear in the JD.\n"
                f"Focus on open-ended questions that uncover real project unknowns (e.g. .NET version, existing vs. greenfield, maintenance vs. new features).\n"
                f"If a question asks for a portfolio or GitHub link and none is in your verified profile, output: [NEEDS USER CONFIRMATION: portfolio link / GitHub URL]. NEVER invent a link.\n"
                f"If a question asks for hourly rate or availability and it is UNKNOWN, output: [NEEDS USER CONFIRMATION: <topic>]. NEVER invent a rate or hours.\n"
            )

        if missing_profile_fields:
            fields_text = ", ".join(missing_profile_fields)
            sections.append(
                f"=== UNVERIFIED PROFILE CONSTRAINTS ===\n"
                f"The following items are NOT verified in the freelancer profile: {fields_text}.\n"
                f"DO NOT claim you have these installed or active. State your engineering approach honestly.\n"
            )

        sections.append(
            f"=== PROPOSAL SPECIFICATIONS ===\n"
            f"- Desired Tone: {tone} ({target_tone})\n"
            f"- Target Length: {length} ({target_length})\n"
        )

        if custom_instructions and custom_instructions.strip():
            sections.append(f"=== ADDITIONAL USER INSTRUCTIONS ===\n{custom_instructions.strip()}\n")

        sections.append(
            "=== WRITING INSTRUCTION ===\n"
            "Write a natural, client-centric proposal written specifically for this job.\n"
            "Begin with a fresh, specific opening that names their project. Do NOT use canned opening phrases.\n"
            "Address how you will deliver their specific requirements. Only mention skills relevant to this category.\n"
            "Distinguish proposed approach ('I would use...') from past experience. Do NOT claim past systems unless verified.\n"
            "Output ONLY the final proposal text without introductory meta-text or commentary."
        )

        return "\n".join(sections)
