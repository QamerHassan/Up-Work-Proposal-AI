"""
Data structures for the Complete Client Proposal & Workflow Visualization System.
Defines schemas for workflow nodes, edges, architecture, milestones, requirements matrix,
and the unified proposal object.
"""
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional
import json
import re


@dataclass
class WorkflowNode:
    """Represents a discrete step or phase in the client project workflow."""
    id: str
    title: str
    type: str  # 'phase', 'task', 'decision', 'deliverable'
    phase: str
    description: str
    tasks: List[str] = field(default_factory=list)
    inputs: List[str] = field(default_factory=list)
    outputs: List[str] = field(default_factory=list)
    technologies: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    acceptance_criteria: str = ""
    estimated_duration: str = ""
    risks: str = ""
    client_inputs: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class WorkflowEdge:
    """Represents a directed dependency or transition between workflow nodes."""
    source: str
    target: str
    label: str = ""
    condition: Optional[str] = None  # e.g., 'Yes / Approved', 'No / Re-evaluate'

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class RequirementMapping:
    """Maps a specific JD requirement to the technical solution, phase, and deliverables."""
    jd_requirement: str
    proposed_solution: str
    implementation_phase: str
    deliverable: str
    acceptance_criteria: str
    status: str = "Confirmed"  # 'Confirmed' or 'Requires Clarification'

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ArchitectureLayer:
    """A layer in the technical architecture diagram."""
    name: str = ""
    description: str = ""
    components: List[str] = field(default_factory=list)
    technologies: List[str] = field(default_factory=list)
    layer_name: str = ""
    protocol_data_flow: str = ""

    def __post_init__(self):
        if not self.layer_name and self.name:
            self.layer_name = self.name
        elif not self.name and self.layer_name:
            self.name = self.layer_name

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class TechnicalArchitecture:
    """Complete technical architecture model."""
    overview: str = ""
    layers: List[ArchitectureLayer] = field(default_factory=list)
    mermaid_syntax: str = ""
    data_flow_description: str = ""
    system_boundaries: str = ""
    external_dependencies: List[str] = field(default_factory=list)
    assumptions: List[str] = field(default_factory=list)
    security_controls: str = ""
    pattern_type: str = "Layered Architecture"
    description: str = ""
    mermaid_diagram: str = ""

    def __post_init__(self):
        if not self.description and self.overview:
            self.description = self.overview
        elif not self.overview and self.description:
            self.overview = self.description
        if not self.mermaid_diagram and self.mermaid_syntax:
            self.mermaid_diagram = self.mermaid_syntax
        elif not self.mermaid_syntax and self.mermaid_diagram:
            self.mermaid_syntax = self.mermaid_diagram

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ExecutionPhase:
    """A comprehensive execution phase in the project implementation plan."""
    phase_name: str = ""
    phase_id: str = ""
    objective: str = ""
    tasks: List[str] = field(default_factory=list)
    implementation_approach: str = ""
    technologies_tools: List[str] = field(default_factory=list)
    client_inputs: str = ""
    dependencies: str = ""
    deliverables: List[str] = field(default_factory=list)
    acceptance_criteria: str = ""
    risks_mitigation: str = ""
    estimated_duration: str = ""
    phase_number: str = ""
    tools_and_tech: str = ""

    def __post_init__(self):
        if not self.phase_number and self.phase_id:
            self.phase_number = self.phase_id
        elif not self.phase_id and self.phase_number:
            self.phase_id = self.phase_number
        if not self.tools_and_tech and self.technologies_tools:
            if isinstance(self.technologies_tools, list):
                self.tools_and_tech = ", ".join(self.technologies_tools)
            else:
                self.tools_and_tech = str(self.technologies_tools)
        elif not self.technologies_tools and self.tools_and_tech:
            self.technologies_tools = [t.strip() for t in self.tools_and_tech.split(",") if t.strip()]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class MilestoneItem:
    """A milestone card in the project timeline."""
    milestone_name: str = ""
    tasks_included: List[str] = field(default_factory=list)
    estimated_duration: str = ""
    dependencies: str = ""
    expected_output: str = ""
    client_approval_required: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class CompleteProposalData:
    """Master object containing the complete client proposal & workflow visualization."""
    job_title: str
    job_description: str
    client_name: str = ""
    client_company: str = ""
    freelancer_name: str = "Freelancer"
    freelancer_title: str = "Technical Consultant"
    freelancer_skills: str = ""
    portfolio_url: str = ""
    project_budget: str = ""
    expected_timeline: str = ""
    custom_instructions: str = ""

    # Section 1: Executive Summary & Understanding
    executive_summary: str = ""
    understanding_of_requirements: str = ""
    client_business_objective: str = ""
    main_technical_problem: str = ""
    proposed_solution: str = ""
    problem_statement: str = ""
    scope_of_work: str = ""

    # Section 2: Requirements Traceability Matrix
    requirements_matrix: List[RequirementMapping] = field(default_factory=list)
    requirements_traceability: List[RequirementMapping] = field(default_factory=list)

    # Section 3: Technical Architecture
    technical_architecture: Optional[TechnicalArchitecture] = None

    # Section 4: Workflow Diagram
    workflow_nodes: List[WorkflowNode] = field(default_factory=list)
    workflow_edges: List[WorkflowEdge] = field(default_factory=list)

    # Section 5: Detailed Execution Plan
    execution_plan: List[ExecutionPhase] = field(default_factory=list)
    execution_phases: List[ExecutionPhase] = field(default_factory=list)

    # Section 6: Project Timeline & Milestones
    milestones: List[MilestoneItem] = field(default_factory=list)

    # Section 7: Testing, QA, Deployment & Handover
    testing_qa_strategy: str = ""
    deployment_handover_strategy: str = ""

    # Section 8: Risks, Assumptions & Clarification Questions
    risks_and_mitigations: List[str] = field(default_factory=list)
    assumptions: List[str] = field(default_factory=list)
    clarification_questions: List[str] = field(default_factory=list)

    # Section 9: Personalized Cover Letter
    cover_letter: str = ""

    # Section 10: Unified 1,500 - 2,500 Word Technical Proposal Document
    full_proposal_text: str = ""

    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if not self.problem_statement:
            self.problem_statement = self.main_technical_problem or self.understanding_of_requirements
        if not self.scope_of_work:
            self.scope_of_work = self.proposed_solution
        if not self.requirements_traceability and self.requirements_matrix:
            self.requirements_traceability = self.requirements_matrix
        elif not self.requirements_matrix and self.requirements_traceability:
            self.requirements_matrix = self.requirements_traceability
        if not self.execution_phases and self.execution_plan:
            self.execution_phases = self.execution_plan
        elif not self.execution_plan and self.execution_phases:
            self.execution_plan = self.execution_phases
        if not self.full_proposal_text:
            self.full_proposal_text = self.build_full_technical_proposal_markdown()

    def build_full_technical_proposal_markdown(self) -> str:
        """
        Synthesizes the comprehensive, professional 1,500-2,500 word proposal
        document tailored directly to the specific profession and industry domain.
        Dynamically adjusts section titles, frameworks, and handover deliverables
        between software engineering and creative/marketing/operational professions.
        """
        is_software = bool(
            self.metadata.get("is_software_engineering", False) or
            getattr(self, "is_software_engineering", False) or
            self.metadata.get("archetype") in ("fullstack_web", "servicenow", "cloud_devops", "data_engineering", "ai_rag", "scraping_automation", "tradestation_trading", "general_engineering")
        )
        archetype = self.metadata.get("archetype", "general")

        doc_title = "Technical Proposal & Project Execution Blueprint" if is_software else "Professional Proposal & Project Execution Blueprint"
        role_label = "Technical Consultant" if is_software else "Professional Specialist"

        # Determine domain-appropriate section titles
        if archetype == "content_creation":
            sec4_title = "Content Strategy & Creative Direction Framework"
            sec8_title = "Editorial Review, Brand Proofing & Publishing Quality Protocol"
            sec9_title = "Multi-Platform Formatting & Publishing Runbook"
            sec10_title = "Brand Consistency, Asset Ownership & Quality Standards"
        elif archetype == "graphic_design":
            sec4_title = "Brand Identity System & Creative Direction Framework"
            sec8_title = "Visual Proofing, Color Calibration & Design Standards"
            sec9_title = "Asset Export Formats & Print/Digital Preparation Runbook"
            sec10_title = "Copyright Transfer, Source Vector Assets & Brand Standards"
        elif archetype == "video_editing":
            sec4_title = "Creative Storytelling & Post-Production Framework"
            sec8_title = "Audio-Visual QA, Color Grading & Pacing Review Protocol"
            sec9_title = "Rendering, Master Exports & Media Archiving Runbook"
            sec10_title = "Master Asset Ownership & Audio Licensing Standards"
        elif archetype == "seo_marketing":
            sec4_title = "Search Engine Architecture & Organic Growth Blueprint"
            sec8_title = "Crawl Auditing, SERP Verification & Ranking Quality Protocol"
            sec9_title = "On-Page Deployment & Technical Implementation Runbook"
            sec10_title = "Analytics Verification & White-Hat Compliance Standards"
        elif archetype == "virtual_assistant":
            sec4_title = "Operational Framework & Workflow Organization"
            sec8_title = "Task Verification, Executive Review & Quality Standards"
            sec9_title = "Workflow Coordination & Daily Operational Runbook"
            sec10_title = "Data Confidentiality, Access Security & Privacy Protocols"
        elif is_software:
            sec4_title = "Technical Solution Architecture"
            sec8_title = "Comprehensive Testing & Quality Assurance Protocol"
            sec9_title = "Containerization, CI/CD & Deployment Runbook"
            sec10_title = "Security Controls, Error Handling & API Integration Strategy"
        else:
            sec4_title = "Strategic Framework & Solution Methodology"
            sec8_title = "Quality Assurance & Deliverable Review Protocol"
            sec9_title = "Execution Methodology & Operational Runbook"
            sec10_title = "Confidentiality, Compliance & Quality Standards"

        lines = []
        lines.append(f"# {doc_title}")
        lines.append(f"## Project: {self.job_title}\n")
        
        # Check verified author name
        test_names = ("david miller", "freelancer", "[freelancer name]", "n/a", "none", "your name", "[your name]", "technical consultant")
        has_author = bool(self.freelancer_name and self.freelancer_name.lower().strip() not in test_names)
        if has_author:
            lines.append(f"**{role_label}:** {self.freelancer_name} ({self.freelancer_title})  ")
            if self.portfolio_url:
                lines.append(f"**Profile URL:** {self.portfolio_url}  ")
        lines.append(f"**Target Client:** {self.client_name or 'Hiring Team'} {f'({self.client_company})' if self.client_company else ''}  ")
        lines.append(f"**Estimated Timeline:** {self.expected_timeline or 'Phased Milestones'}  ")
        lines.append(f"**Engagement Budget:** {self.project_budget or 'Custom Milestones'}  \n")
        lines.append("---\n")

        # ── 1. Project Understanding & Objectives ───────────────────────────
        lines.append("## 1. Project Understanding & Objectives")
        prob = self.understanding_of_requirements or self.problem_statement or self.executive_summary
        lines.append(f"{prob}\n")

        # ── 2. Proposed Technical Solution ──────────────────────────────────
        lines.append("## 2. Proposed Technical Solution")
        lines.append(f"{self.proposed_solution or self.scope_of_work}\n")

        # ── 3. Project-Specific Deliverables ────────────────────────────────
        lines.append("## 3. Project-Specific Deliverables")
        rtm_list = self.requirements_traceability or self.requirements_matrix
        if rtm_list:
            lines.append("| Client Requirement | Proposed Solution | Implementation Phase | Key Deliverable | Acceptance Criteria |")
            lines.append("|:---|:---|:---|:---|:---|")
            for r in rtm_list:
                req_clean = r.jd_requirement.replace("|", "/")
                sol_clean = r.proposed_solution.replace("|", "/")
                phase_clean = r.implementation_phase.replace("|", "/")
                deliv_clean = r.deliverable.replace("|", "/")
                crit_clean = r.acceptance_criteria.replace("|", "/")
                lines.append(f"| {req_clean} | {sol_clean} | {phase_clean} | {deliv_clean} | {crit_clean} |")
            lines.append("\n")
        elif self.deliverables:
            for d in self.deliverables:
                lines.append(f"- [x] {d}")
            lines.append("")

        # ── 4. System Architecture & Embedded Workflow ──────────────────────
        lines.append("## 4. System Architecture & Embedded Workflow Diagram")
        if self.technical_architecture:
            arch = self.technical_architecture
            lines.append(f"**Architecture Pattern:** {getattr(arch, 'pattern_type', 'Decoupled Layered Architecture')}\n")
            lines.append(f"{getattr(arch, 'overview', getattr(arch, 'description', ''))}\n")
            if getattr(arch, "layers", []):
                for l in arch.layers:
                    l_name = getattr(l, "layer_name", getattr(l, "name", "Layer"))
                    l_tech = ", ".join(l.technologies) if isinstance(l.technologies, list) else str(l.technologies)
                    lines.append(f"- **{l_name}:** `{l_tech}` — {l.description}")
                lines.append("")

        if self.workflow_nodes:
            lines.append("### Project Execution Workflow Stages:")
            for idx, node in enumerate(self.workflow_nodes[:8]):
                node_title = re.sub(r"^(?:gen|step|node)_\w+[:\s-]*", "", node.title).strip()
                lines.append(f"**Step {idx + 1}: {node_title}** ({node.phase})")
                lines.append(f"- *Objective:* {node.description}")
                if node.technologies:
                    lines.append(f"- *Technologies:* {', '.join(node.technologies)}")
                if node.acceptance_criteria:
                    lines.append(f"- *Verification Gate:* {node.acceptance_criteria}")
                lines.append("")

        # ── 5. Implementation Milestones & Timeline ─────────────────────────
        lines.append("## 5. Implementation Milestones & Timeline")
        if self.milestones:
            lines.append("| Milestone | Scope & Tasks Included | Duration | Expected Output Deliverable | Client Approval Gate |")
            lines.append("|:---|:---|:---|:---|:---|")
            for m in self.milestones:
                tasks_str = "<br/>• ".join(m.tasks_included) if m.tasks_included else "Defined milestone tasks"
                appr_str = "Mandatory Sign-off" if m.client_approval_required else "Review & Verification"
                lines.append(f"| **{m.milestone_name}** | • {tasks_str} | {m.estimated_duration} | {m.expected_output} | {appr_str} |")
            lines.append("\n")

        # ── 6. Testing, Quality Assurance & Acceptance Criteria ─────────────
        lines.append("## 6. Testing, Quality Assurance & Acceptance Criteria")
        lines.append(f"{self.testing_qa_strategy}\n")

        # ── 7. Deployment & Handover Runbook ────────────────────────────────
        lines.append("## 7. Deployment & Handover Runbook")
        lines.append(f"{self.deployment_handover_strategy}\n")

        # ── 8. Assumptions & Relevant Client Questions ──────────────────────
        lines.append("## 8. Assumptions & Relevant Client Questions")
        if self.assumptions:
            lines.append("### Project Assumptions:")
            for a in self.assumptions:
                lines.append(f"- 📌 {a}")
            lines.append("")
        if self.clarification_questions:
            lines.append("### Client Clarification Questions:")
            seen_q = set()
            for q in self.clarification_questions:
                clean_q = q.strip()
                if clean_q.lower() not in seen_q:
                    seen_q.add(clean_q.lower())
                    lines.append(f"- ❓ {clean_q}")
            lines.append("")

        return "\n".join(lines)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CompleteProposalData":
        raw_matrix = data.get("requirements_matrix") or data.get("requirements_traceability", [])
        matrix = [
            RequirementMapping(**item) if isinstance(item, dict) else item
            for item in raw_matrix
        ]
        arch_data = data.get("technical_architecture")
        if arch_data and isinstance(arch_data, dict):
            layers = [
                ArchitectureLayer(**l) if isinstance(l, dict) else l
                for l in arch_data.get("layers", [])
            ]
            arch_data_copy = dict(arch_data)
            arch_data_copy["layers"] = layers
            tech_arch = TechnicalArchitecture(**arch_data_copy)
        else:
            tech_arch = arch_data

        nodes = [
            WorkflowNode(**n) if isinstance(n, dict) else n
            for n in data.get("workflow_nodes", [])
        ]
        edges = [
            WorkflowEdge(**e) if isinstance(e, dict) else e
            for e in data.get("workflow_edges", [])
        ]
        raw_exec = data.get("execution_plan") or data.get("execution_phases", [])
        exec_plan = [
            ExecutionPhase(**p) if isinstance(p, dict) else p
            for p in raw_exec
        ]
        milestones = [
            MilestoneItem(**m) if isinstance(m, dict) else m
            for m in data.get("milestones", [])
        ]

        copied = dict(data)
        copied["requirements_matrix"] = matrix
        copied["requirements_traceability"] = matrix
        copied["technical_architecture"] = tech_arch
        copied["workflow_nodes"] = nodes
        copied["workflow_edges"] = edges
        copied["execution_plan"] = exec_plan
        copied["execution_phases"] = exec_plan
        copied["milestones"] = milestones

        res = cls(**copied)
        if not res.full_proposal_text:
            res.full_proposal_text = res.build_full_technical_proposal_markdown()
        return res


class ProposalCompletenessValidator:
    """Strict validator that verifies that a complete technical proposal was actually generated."""

    @classmethod
    def validate(cls, proposal: CompleteProposalData) -> Dict[str, Any]:
        errors = []
        warnings = []
        score = 100

        # 1. Check executive summary
        if not proposal.executive_summary or len(proposal.executive_summary.strip()) < 80:
            errors.append("Executive Summary is missing or too short (< 80 chars).")
            score -= 10

        # 2. Check workflow nodes & edges
        if len(proposal.workflow_nodes) < 5:
            errors.append(f"Insufficient workflow nodes: found {len(proposal.workflow_nodes)}, required >= 5.")
            score -= 15
        if len(proposal.workflow_edges) < 4:
            errors.append(f"Insufficient workflow edges: found {len(proposal.workflow_edges)}, required >= 4.")
            score -= 10

        # 3. Check architecture
        if not proposal.technical_architecture:
            errors.append("Technical architecture model is missing.")
            score -= 15
        else:
            arch = proposal.technical_architecture
            if not getattr(arch, "mermaid_syntax", "") and not getattr(arch, "mermaid_diagram", ""):
                warnings.append("Mermaid architecture diagram syntax is missing.")
                score -= 5
            if len(getattr(arch, "layers", [])) < 2:
                errors.append("Architecture requires at least 2 system layers.")
                score -= 10

        # 4. Check implementation phases
        phases = proposal.execution_phases or proposal.execution_plan
        if len(phases) < 3:
            errors.append(f"Implementation plan must have at least 3 phases (found {len(phases)}).")
            score -= 15
        else:
            for p in phases:
                if not p.tasks:
                    warnings.append(f"Phase '{p.phase_name}' has no defined subtasks.")
                    score -= 2

        # 5. Check requirements matrix
        rtm = proposal.requirements_traceability or proposal.requirements_matrix
        if len(rtm) < 3:
            errors.append(f"Requirements Traceability Matrix must contain at least 3 mapped requirements (found {len(rtm)}).")
            score -= 10

        # 6. Check milestones
        if len(proposal.milestones) < 2:
            errors.append(f"Milestones timeline must contain at least 2 milestones (found {len(proposal.milestones)}).")
            score -= 10

        # 7. Check testing and deployment
        if not proposal.testing_qa_strategy or len(proposal.testing_qa_strategy.strip()) < 60:
            errors.append("Testing & QA strategy is missing or too brief.")
            score -= 5
        if not proposal.deployment_handover_strategy or len(proposal.deployment_handover_strategy.strip()) < 60:
            errors.append("Deployment & handover strategy is missing or too brief.")
            score -= 5

        # 8. Check cover letter
        if not proposal.cover_letter or len(proposal.cover_letter.strip()) < 60:
            errors.append("Upwork cover letter is missing.")
            score -= 10

        # 9. Check full proposal text length
        full_text = getattr(proposal, "full_proposal_text", "")
        word_count = len(full_text.split())
        if word_count < 400:
            warnings.append(f"Full proposal text is relatively concise ({word_count} words). Target: 1,500-2,500 words.")
            score -= 5

        # 10. Check for forbidden empty placeholders in cover letter
        cover_lower = (proposal.cover_letter or "").lower()
        if "i have prepared an end-to-end proposal below" in cover_lower and word_count < 200:
            errors.append("Cover letter promises a proposal below, but technical proposal document is missing.")
            score -= 20

        # 11. Strict Cross-Category Contamination Validation
        is_software = bool(
            proposal.metadata.get("is_software_engineering", False) or
            getattr(proposal, "is_software_engineering", False) or
            proposal.metadata.get("archetype") in ("fullstack_web", "servicenow", "cloud_devops", "data_engineering", "ai_rag", "scraping_automation", "tradestation_trading", "general_engineering")
        )
        if not is_software:
            forbidden_dev_patterns = [
                r"\breact\b", r"\bnext\.js\b", r"\bnode\.js\b", r"\bapi contracts?\b",
                r"\bci/cd\b", r"\bdocker\b", r"\bkubernetes\b", r"\bbackend architecture\b",
                r"\bpostgresql\b", r"\bmongodb\b", r"\bunit tests?\b", r"\bjest\b", r"\bpytest\b"
            ]
            cover_and_full = f"{proposal.cover_letter}\n{full_text}".lower()
            found_forbidden = []
            for pat in forbidden_dev_patterns:
                m = re.search(pat, cover_and_full)
                if m:
                    found_forbidden.append(m.group(0))
            if found_forbidden:
                errors.append(f"Irrelevant software terminology detected in non-software proposal: {', '.join(sorted(set(found_forbidden)))}")
                score -= 30

        is_complete = len(errors) == 0 and score >= 70
        return {
            "is_complete": is_complete,
            "score": max(0, min(100, score)),
            "errors": errors,
            "warnings": warnings,
            "word_count_cover": len((proposal.cover_letter or "").split()),
            "word_count_proposal": word_count
        }
