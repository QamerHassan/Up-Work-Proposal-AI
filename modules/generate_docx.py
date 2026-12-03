"""
Document Generation Module for Upwork Proposal AI.
Generates polished, professionally styled Microsoft Word (.docx) documents
using python-docx with custom typography, clean headers, margins, and safe filenames.

Features:
- Structured Document Model with SectionRegistry ensuring each section is rendered exactly once.
- Strict separation between Upwork Cover Letter and Detailed Technical Proposal.
- Physical embedding of high-resolution PIL diagrams (architecture & execution workflow).
- Zero localhost/blob URLs, zero debug IDs, zero duplicate sections.
"""
import re
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List, Callable
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from config import OUTPUT_DIR

logger = logging.getLogger(__name__)


def sanitize_filename(title: str, max_length: int = 50) -> str:
    """Cleans an Upwork job title into a valid, safe Windows/POSIX filename."""
    if not title:
        title = "Upwork_Proposal"
    cleaned = re.sub(r'[\/:*?"<>|]', '', title)
    cleaned = re.sub(r'\s+', '_', cleaned).strip('_')
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length].rstrip('_')
    if not cleaned:
        cleaned = "Upwork_Proposal"
    return cleaned


def set_cell_background(cell, fill_hex: str):
    """Sets background shading color for a table cell."""
    tcPr = cell._element.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill_hex)
    tcPr.append(shd)


def sanitize_proposal_text(text: str) -> str:
    """
    Sanitizes text to prevent any placeholders, localhost links, blob URLs,
    internal IDs, or raw mermaid blocks from leaking into output.
    """
    if not text:
        return ""
    text = re.sub(r'\[Your Name\]', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\[Freelancer Name\]', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\[Your Title\]', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\[Portfolio\]', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\[GitHub\]', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\[Hourly Rate\]', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\{fe_label\}', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\{backend_label\}', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\{database_label\}', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\{tech_stack\}', '', text, flags=re.IGNORECASE)
    # Remove all blob and localhost URLs
    text = re.sub(r'blob:http[s]?://[^\s\)]+', '', text, flags=re.IGNORECASE)
    text = re.sub(r'http[s]?://localhost:\d+/[^\s\)]*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'http[s]?://localhost:\d+', '', text, flags=re.IGNORECASE)
    text = re.sub(r'localhost:\d+', '', text, flags=re.IGNORECASE)
    text = re.sub(r'blob:[^\s\)]+', '', text, flags=re.IGNORECASE)
    # Remove raw mermaid code blocks
    text = re.sub(r'```mermaid[\s\S]*?```', '', text, flags=re.IGNORECASE)
    # Remove internal IDs (e.g., gen_1, gen_p1, node_1)
    text = re.sub(r'\bgen_[a-z0-9]+\b', '', text)
    # Clean up double spaces created by removals
    text = re.sub(r'[ \t]{2,}', ' ', text)
    return text.strip()


def _format_inline_text(paragraph, text: str, default_color: RGBColor):
    """Parses simple markdown-like bold markers (**word**) into docx bold runs."""
    clean_text = sanitize_proposal_text(text)
    parts = re.split(r'(\*\*.*?\*\*)', clean_text)
    for part in parts:
        if part.startswith('**') and part.endswith('**') and len(part) >= 4:
            run = paragraph.add_run(part[2:-2])
            run.font.bold = True
            run.font.color.rgb = default_color
        else:
            run = paragraph.add_run(part)
            run.font.bold = False
            run.font.color.rgb = default_color


class SectionRegistry:
    """
    Structured document model registry.
    Guarantees that each section has a unique ID and is rendered exactly once.
    Prevents duplicate section injection, fallback section collision, and repeated headings.
    """
    def __init__(self):
        self._sections: Dict[str, Dict[str, Any]] = {}
        self._order: List[str] = []
        self._rendered_ids: set = set()

    def register(self, section_id: str, title: str, render_fn: Callable[[Document, str], None], weight: int = 100):
        if section_id in self._sections:
            logger.warning(f"Section ID '{section_id}' is already registered. Skipping duplicate registration.")
            return
        self._sections[section_id] = {
            "id": section_id,
            "title": title,
            "render_fn": render_fn,
            "weight": weight
        }
        self._order.append(section_id)

    def render_all(self, doc: Document):
        # Sort registered sections by weight
        sorted_sections = sorted(
            [self._sections[sid] for sid in self._order],
            key=lambda x: x["weight"]
        )
        for sec in sorted_sections:
            sid = sec["id"]
            if sid in self._rendered_ids:
                logger.warning(f"Section ID '{sid}' was already rendered. Suppressing duplicate.")
                continue
            self._rendered_ids.add(sid)
            sec["render_fn"](doc, sec["title"])


def create_proposal_docx(
    proposal_text: str,
    job_title: str = "Upwork Project Proposal",
    freelancer_info: Optional[Dict[str, Any]] = None,
    output_filename: Optional[str] = None
) -> Path:
    """
    Generates a clean Word Document (.docx) for the standalone Upwork Cover Letter.
    Does NOT contain full architecture, large milestone tables, or diagram embeds.
    """
    freelancer_info = freelancer_info or {}
    raw_name = (freelancer_info.get("name") or "").strip()
    test_names = ("david miller", "freelancer", "[freelancer name]", "n/a", "none", "your name", "[your name]", "technical consultant")
    has_verified_author = bool(raw_name and raw_name.lower() not in test_names)
    author_name = raw_name if has_verified_author else ""
    author_title = (freelancer_info.get("title") or "").strip() if has_verified_author else ""
    author_portfolio = freelancer_info.get("portfolio_links", "")

    cleaned_proposal = sanitize_proposal_text(proposal_text)

    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    COLOR_PRIMARY = RGBColor(15, 23, 42)
    COLOR_ACCENT = RGBColor(2, 132, 199)
    COLOR_MUTED = RGBColor(100, 116, 139)
    COLOR_BODY = RGBColor(30, 41, 59)

    normal_style = doc.styles['Normal']
    normal_font = normal_style.font
    normal_font.name = 'Calibri'
    normal_font.size = Pt(11)
    normal_font.color.rgb = COLOR_BODY
    normal_style.paragraph_format.line_spacing = 1.18
    normal_style.paragraph_format.space_after = Pt(8)

    # Header Banner Table
    header_table = doc.add_table(rows=1, cols=1)
    header_table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    header_table.autofit = False
    header_table.columns[0].width = Inches(6.5)

    header_cell = header_table.cell(0, 0)
    set_cell_background(header_cell, "F1F5F9")
    header_cell.paragraphs[0].paragraph_format.space_before = Pt(8)
    header_cell.paragraphs[0].paragraph_format.space_after = Pt(2)

    title_run = header_cell.paragraphs[0].add_run("UPWORK CLIENT PROPOSAL")
    title_run.font.name = 'Calibri'
    title_run.font.size = Pt(9.5)
    title_run.font.bold = True
    title_run.font.color.rgb = COLOR_ACCENT

    subj_p = header_cell.add_paragraph()
    subj_p.paragraph_format.space_before = Pt(2)
    subj_p.paragraph_format.space_after = Pt(4)
    subj_run = subj_p.add_run(job_title.strip() or "Client Project")
    subj_run.font.name = 'Calibri'
    subj_run.font.size = Pt(14)
    subj_run.font.bold = True
    subj_run.font.color.rgb = COLOR_PRIMARY

    meta_p = header_cell.add_paragraph()
    meta_p.paragraph_format.space_before = Pt(0)
    meta_p.paragraph_format.space_after = Pt(8)
    if has_verified_author:
        meta_text = f"Prepared by: {author_name} | {author_title} | Date: {datetime.now().strftime('%B %d, %Y')}"
    else:
        meta_text = f"Date: {datetime.now().strftime('%B %d, %Y')}"
    meta_run = meta_p.add_run(meta_text)
    meta_run.font.name = 'Calibri'
    meta_run.font.size = Pt(9.5)
    meta_run.font.italic = True
    meta_run.font.color.rgb = COLOR_MUTED

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(10)
    spacer.paragraph_format.space_after = Pt(2)

    # Body Content Parsing
    raw_lines = cleaned_proposal.split('\n')
    for line in raw_lines:
        line_s = line.strip()
        if not line_s:
            continue

        is_heading = (
            (line_s.startswith('#') or line_s.isupper() or (line_s.endswith(':') and len(line_s) < 40))
            and not line_s.startswith(('-', '*', '•'))
        )

        if is_heading:
            clean_head = line_s.lstrip('#').strip().rstrip(':')
            hp = doc.add_paragraph()
            hp.paragraph_format.space_before = Pt(12)
            hp.paragraph_format.space_after = Pt(4)
            hp.paragraph_format.keep_with_next = True
            hrun = hp.add_run(clean_head)
            hrun.font.name = 'Calibri'
            hrun.font.size = Pt(12)
            hrun.font.bold = True
            hrun.font.color.rgb = COLOR_PRIMARY
        elif re.match(r'^[\*\-\•]\s+', line_s):
            bullet_text = re.sub(r'^[\*\-\•]\s+', '', line_s)
            bp = doc.add_paragraph(style='List Bullet')
            bp.paragraph_format.space_before = Pt(1)
            bp.paragraph_format.space_after = Pt(3)
            bp.paragraph_format.line_spacing = 1.15
            _format_inline_text(bp, bullet_text, COLOR_BODY)
        else:
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(8)
            p.paragraph_format.line_spacing = 1.18
            _format_inline_text(p, line_s, COLOR_BODY)

    if author_portfolio and author_portfolio.lower() != "none" and has_verified_author:
        footer_p = doc.add_paragraph()
        footer_p.paragraph_format.space_before = Pt(16)
        footer_p.paragraph_format.space_after = Pt(4)
        footer_run = footer_p.add_run("Portfolio Verification:")
        footer_run.font.name = 'Calibri'
        footer_run.font.size = Pt(9.5)
        footer_run.font.bold = True
        footer_run.font.color.rgb = COLOR_MUTED

        link_p = doc.add_paragraph()
        link_p.paragraph_format.space_before = Pt(0)
        link_p.paragraph_format.space_after = Pt(6)
        link_run = link_p.add_run(author_portfolio)
        link_run.font.name = 'Calibri'
        link_run.font.size = Pt(9.5)
        link_run.font.color.rgb = COLOR_ACCENT

    if not output_filename:
        safe_job = sanitize_filename(job_title)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"Cover_Letter_{safe_job}_{timestamp}.docx"
    elif not output_filename.endswith(".docx"):
        output_filename = f"{output_filename}.docx"

    file_path = OUTPUT_DIR / output_filename
    doc.save(str(file_path))
    return file_path


def create_complete_proposal_docx(
    cpd: Any,
    output_filename: Optional[str] = None
) -> Path:
    """
    Generates a full-scale Technical Proposal Word Document (.docx)
    structured strictly via the SectionRegistry into exactly 8 non-duplicated sections:
      1. Project Understanding & Objectives
      2. Proposed Technical Solution
      3. Project-Specific Deliverables
      4. System Architecture & Embedded Workflow Diagram
      5. Implementation Milestones & Timeline
      6. Testing, Quality Assurance & Acceptance Criteria
      7. Deployment & Handover Runbook
      8. Assumptions & Relevant Client Questions

    Guarantees:
      - Each section rendered exactly once.
      - Zero duplicate Executive Summary or Cover Letter at the end.
      - High-resolution diagrams physically embedded.
      - Zero localhost/blob URLs, zero debug IDs.
    """
    doc = Document()

    for section in doc.sections:
        section.top_margin = Inches(0.9)
        section.bottom_margin = Inches(0.9)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)

    COLOR_PRIMARY = RGBColor(15, 23, 42)      # #0F172A
    COLOR_ACCENT = RGBColor(2, 132, 199)      # #0284C7
    COLOR_MUTED = RGBColor(100, 116, 139)     # #64748B
    COLOR_BODY = RGBColor(30, 41, 59)         # #1E293B

    normal_style = doc.styles['Normal']
    normal_font = normal_style.font
    normal_font.name = 'Calibri'
    normal_font.size = Pt(10.5)
    normal_font.color.rgb = COLOR_BODY
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_after = Pt(6)

    # 1. Header Banner Table
    header_table = doc.add_table(rows=1, cols=1)
    header_table.autofit = False
    header_table.columns[0].width = Inches(6.7)
    cell = header_table.cell(0, 0)
    set_cell_background(cell, "0F172A")

    hp = cell.paragraphs[0]
    hp.paragraph_format.space_before = Pt(14)
    hp.paragraph_format.space_after = Pt(4)
    hrun1 = hp.add_run("TECHNICAL PROPOSAL & EXECUTION BLUEPRINT")
    hrun1.font.name = 'Calibri'
    hrun1.font.size = Pt(15)
    hrun1.font.bold = True
    hrun1.font.color.rgb = RGBColor(255, 255, 255)

    sub_p = cell.add_paragraph()
    sub_p.paragraph_format.space_before = Pt(0)
    sub_p.paragraph_format.space_after = Pt(14)

    # Only include author if verified, not generic placeholder
    raw_name = (getattr(cpd, "freelancer_name", "") or "").strip()
    test_names = ("david miller", "freelancer", "[freelancer name]", "n/a", "none", "your name", "[your name]", "technical consultant")
    has_verified_author = bool(raw_name and raw_name.lower() not in test_names)
    if has_verified_author:
        f_name = sanitize_proposal_text(raw_name)
        f_title = sanitize_proposal_text(getattr(cpd, "freelancer_title", ""))
        sub_text = f"Project: {cpd.job_title} | Prepared by: {f_name} ({f_title}) | Date: {datetime.now().strftime('%B %d, %Y')}"
    else:
        sub_text = f"Project: {cpd.job_title} | Date: {datetime.now().strftime('%B %d, %Y')}"

    srun = sub_p.add_run(sub_text)
    srun.font.name = 'Calibri'
    srun.font.size = Pt(9.5)
    srun.font.color.rgb = RGBColor(148, 163, 184)

    def add_sec_heading(title: str):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(16)
        h.paragraph_format.space_after = Pt(6)
        h.paragraph_format.keep_with_next = True
        run = h.add_run(title)
        run.font.name = 'Calibri'
        run.font.size = Pt(13)
        run.font.bold = True
        run.font.color.rgb = COLOR_PRIMARY

    def add_p(text: str):
        if not text or not text.strip():
            return None
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        _format_inline_text(p, text, COLOR_BODY)
        return p

    registry = SectionRegistry()

    # ── Section 1: Project Understanding & Objectives ───────────────────────────
    def _render_understanding(d, title):
        add_sec_heading(title)
        content = getattr(cpd, "understanding_of_requirements", "") or getattr(cpd, "problem_statement", "") or getattr(cpd, "executive_summary", "")
        # Remove any internal IDs or repeated text
        add_p(content)

    registry.register("sec_understanding", "1. Project Understanding & Objectives", _render_understanding, weight=10)

    # ── Section 2: Proposed Technical Solution ──────────────────────────────────
    def _render_solution(d, title):
        add_sec_heading(title)
        add_p(getattr(cpd, "proposed_solution", ""))

    registry.register("sec_solution", "2. Proposed Technical Solution", _render_solution, weight=20)

    # ── Section 3: Project-Specific Deliverables ─────────────────────────────────
    def _render_deliverables(d, title):
        add_sec_heading(title)
        # Use structured requirements matrix if available, else deliverables list
        rtm_list = getattr(cpd, "requirements_traceability", []) or getattr(cpd, "requirements_matrix", [])
        if rtm_list:
            rtm_table = d.add_table(rows=1, cols=4)
            rtm_table.autofit = False
            col_widths = [Inches(1.8), Inches(2.2), Inches(1.2), Inches(1.5)]
            for i, w in enumerate(col_widths):
                rtm_table.columns[i].width = w
            
            # Add borders to the table
            rtm_table.style = 'Table Grid'

            hdr_cells = rtm_table.rows[0].cells
            hdr_titles = ["Client Requirement", "Proposed Solution", "Phase", "Deliverable"]
            for i, h_title in enumerate(hdr_titles):
                set_cell_background(hdr_cells[i], "1E293B")
                p = hdr_cells[i].paragraphs[0]
                p.paragraph_format.space_before = Pt(4)
                p.paragraph_format.space_after = Pt(4)
                r = p.add_run(h_title)
                r.font.bold = True
                r.font.size = Pt(9.5)
                r.font.color.rgb = RGBColor(255, 255, 255)

            for row_idx, rtm in enumerate(rtm_list):
                row_cells = rtm_table.add_row().cells
                bg = "F8FAFC" if row_idx % 2 == 1 else "FFFFFF"
                for i, val in enumerate([rtm.jd_requirement, rtm.proposed_solution, rtm.implementation_phase, rtm.deliverable]):
                    set_cell_background(row_cells[i], bg)
                    p = row_cells[i].paragraphs[0]
                    p.paragraph_format.space_before = Pt(3)
                    p.paragraph_format.space_after = Pt(3)
                    r = p.add_run(sanitize_proposal_text(val))
                    r.font.size = Pt(8.5)
                    r.font.color.rgb = COLOR_BODY
        elif getattr(cpd, "deliverables", []):
            for deliv in cpd.deliverables:
                add_p(f"• {sanitize_proposal_text(deliv)}")

    registry.register("sec_deliverables", "3. Project-Specific Deliverables", _render_deliverables, weight=30)

    # ── Section 4: Architecture & Embedded Workflow Diagram ─────────────────────
    def _render_architecture(d, title):
        add_sec_heading(title)
        arch = getattr(cpd, "technical_architecture", None)
        if arch:
            pattern = getattr(arch, 'pattern_type', 'Decoupled Layered Architecture')
            add_p(f"**Architecture Pattern:** {pattern}")
            desc = getattr(arch, 'description', '') or getattr(arch, 'overview', '')
            if desc:
                add_p(desc)
            for layer in (getattr(arch, 'layers', []) or []):
                l_name = getattr(layer, 'layer_name', '') or getattr(layer, 'name', 'Layer')
                techs = layer.technologies if isinstance(layer.technologies, str) else ", ".join(layer.technologies)
                add_p(f"• **{l_name}:** {techs} — {layer.description}")

        # 1. Embed System Architecture Diagram Image
        try:
            from modules.diagram_renderer import (
                generate_architecture_diagram_image,
                build_architecture_layers_from_proposal,
            )
            arch_layers = build_architecture_layers_from_proposal(cpd)
            arch_img_path = generate_architecture_diagram_image(layers=arch_layers or None)
            if arch_img_path and Path(arch_img_path).exists():
                d.add_picture(str(Path(arch_img_path).resolve()), width=Inches(6.4))
                # Add caption
                caption_p = d.add_paragraph("Figure 1: System Architecture Diagram", style='Caption')
                caption_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                caption_p.paragraph_format.space_before = Pt(4)
                caption_p.paragraph_format.space_after = Pt(12)
        except Exception as e:
            logger.warning(f"Could not embed architecture diagram: {e}")

        # 2. Embed Project Execution Workflow Diagram Image
        try:
            from modules.diagram_renderer import (
                generate_workflow_diagram_image,
                build_workflow_phases_from_proposal,
            )
            wf_phases = build_workflow_phases_from_proposal(cpd)
            wf_img_path = generate_workflow_diagram_image(phases=wf_phases or None)
            if wf_img_path and Path(wf_img_path).exists():
                d.add_picture(str(Path(wf_img_path).resolve()), width=Inches(6.4))
                # Add caption
                caption_p = d.add_paragraph("Figure 2: Project Execution Workflow", style='Caption')
                caption_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                caption_p.paragraph_format.space_before = Pt(4)
                caption_p.paragraph_format.space_after = Pt(12)
        except Exception as e:
            logger.warning(f"Could not embed workflow diagram: {e}")

    registry.register("sec_architecture", "4. Architecture & Embedded Workflow Diagram", _render_architecture, weight=40)

    # ── Section 5: Implementation Milestones & Timeline ─────────────────────────
    def _render_milestones(d, title):
        add_sec_heading(title)
        milestones = getattr(cpd, "milestones", [])
        if milestones:
            m_table = d.add_table(rows=1, cols=4)
            m_widths = [Inches(2.0), Inches(1.2), Inches(2.2), Inches(1.3)]
            for i, w in enumerate(m_widths):
                m_table.columns[i].width = w
            
            # Add borders to the table
            m_table.style = 'Table Grid'

            hdr_cells = m_table.rows[0].cells
            hdr_titles = ["Milestone", "Duration", "Expected Output", "Client Approval"]
            for i, h_title in enumerate(hdr_titles):
                set_cell_background(hdr_cells[i], "1E293B")
                p = hdr_cells[i].paragraphs[0]
                p.paragraph_format.space_before = Pt(4)
                p.paragraph_format.space_after = Pt(4)
                r = p.add_run(h_title)
                r.font.bold = True
                r.font.size = Pt(9.5)
                r.font.color.rgb = RGBColor(255, 255, 255)

            for row_idx, m in enumerate(milestones):
                row_cells = m_table.add_row().cells
                bg = "F8FAFC" if row_idx % 2 == 1 else "FFFFFF"
                for i, val in enumerate([m.milestone_name, m.estimated_duration, m.expected_output, "Required" if m.client_approval_required else "Standard"]):
                    set_cell_background(row_cells[i], bg)
                    p = row_cells[i].paragraphs[0]
                    p.paragraph_format.space_before = Pt(3)
                    p.paragraph_format.space_after = Pt(3)
                    r = p.add_run(sanitize_proposal_text(val))
                    r.font.size = Pt(8.5)
                    r.font.color.rgb = COLOR_BODY

    registry.register("sec_milestones", "5. Implementation Milestones & Timeline", _render_milestones, weight=50)

    # ── Section 6: Testing, Quality Assurance & Acceptance Criteria ─────────────
    def _render_testing(d, title):
        add_sec_heading(title)
        add_p(getattr(cpd, "testing_qa_strategy", ""))

    registry.register("sec_testing", "6. Testing, Quality Assurance & Acceptance Criteria", _render_testing, weight=60)

    # ── Section 7: Deployment & Handover Runbook ────────────────────────────────
    def _render_deployment(d, title):
        add_sec_heading(title)
        add_p(getattr(cpd, "deployment_handover_strategy", ""))

    registry.register("sec_deployment", "7. Deployment & Handover Runbook", _render_deployment, weight=70)

    # ── Section 8: Assumptions & Relevant Client Questions ──────────────────────
    def _render_assumptions_questions(d, title):
        add_sec_heading(title)
        assumptions = getattr(cpd, "assumptions", []) or []
        questions = getattr(cpd, "clarification_questions", []) or []

        if assumptions:
            sub_h1 = d.add_paragraph()
            sub_h1.paragraph_format.space_before = Pt(6)
            sub_h1.paragraph_format.space_after = Pt(2)
            r1 = sub_h1.add_run("Project Assumptions:")
            r1.font.bold = True
            r1.font.size = Pt(11)
            r1.font.color.rgb = COLOR_PRIMARY
            for a in assumptions:
                add_p(f"• {sanitize_proposal_text(a)}")

        if questions:
            sub_h2 = d.add_paragraph()
            sub_h2.paragraph_format.space_before = Pt(10)
            sub_h2.paragraph_format.space_after = Pt(2)
            r2 = sub_h2.add_run("Client Clarification Questions:")
            r2.font.bold = True
            r2.font.size = Pt(11)
            r2.font.color.rgb = COLOR_PRIMARY
            # Deduplicate questions
            seen_q = set()
            for q in questions:
                clean_q = sanitize_proposal_text(q)
                norm_q = clean_q.lower()
                if norm_q not in seen_q and clean_q:
                    seen_q.add(norm_q)
                    add_p(f"• {clean_q}")

    registry.register("sec_assumptions_questions", "8. Assumptions & Relevant Client Questions", _render_assumptions_questions, weight=80)

    # Execute structured rendering
    registry.render_all(doc)

    # Save File
    safe_job = sanitize_filename(getattr(cpd, "job_title", "Technical_Proposal"))
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    if not output_filename:
        output_filename = f"Complete_Technical_Proposal_{safe_job}_{timestamp}.docx"
    elif not output_filename.endswith(".docx"):
        output_filename = f"{output_filename}.docx"

    file_path = OUTPUT_DIR / output_filename
    doc.save(str(file_path))
    return file_path
