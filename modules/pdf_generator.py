"""
PDF Proposal Generator Module.
Generates an executive-grade, client-facing PDF proposal document using ReportLab:
- Custom typography, brand headers, and clean page geometry
- Executive Summary & Project Understanding
- Requirements Traceability Matrix (styled tables)
- Technical Architecture Breakdown & Layer Specifications
- End-to-End Workflow Execution Phases
- Detailed Phase-by-Phase Implementation Plan
- Milestone Timeline & Deliverables
- Testing, QA, Deployment & Handover Protocol
- Assumptions, Risks & Clarification Questions
- Personalized Freelance Upwork Cover Letter
- Numbered canvas with running header & footer
"""
import io
import re
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
    HRFlowable,
)
from reportlab.pdfgen import canvas
from config import OUTPUT_DIR
from modules.workflow_models import CompleteProposalData


class NumberedCanvas(canvas.Canvas):
    """Adds running headers and 'Page X of Y' footers to all pages."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count: int):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))

        # Header (Pages > 1)
        if self._pageNumber > 1:
            self.drawString(54, 750, "Technical Project Proposal & Execution Plan")
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.5)
            self.line(54, 742, 558, 742)

        # Footer (All pages)
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(54, 45, 558, 45)

        footer_text = f"Confidential Client Proposal • Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 32, footer_text)
        self.drawString(54, 32, "Prepared for Client • All Rights Reserved")
        self.restoreState()


def clean_text(text: str) -> str:
    """Escapes XML entities and strips unrenderable characters."""
    if not text:
        return ""
    # XML entity escaping for ReportLab
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    # Convert markdown bold **text** to <b>text</b>
    text = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", text)
    # Convert newlines to breaks
    text = text.replace("\n", "<br/>")
    return text


def create_proposal_pdf(
    proposal_data: CompleteProposalData,
    output_filename: Optional[str] = None
) -> Path:
    """
    Generates a comprehensive, enterprise-grade PDF proposal document.
    """
    if not output_filename:
        safe_title = re.sub(r'[\/:*?"<>|\s]+', '_', proposal_data.job_title[:40]).strip('_')
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"Proposal_{safe_title}_{timestamp}.pdf"

    pdf_path = OUTPUT_DIR / output_filename

    # Page setup
    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54,
    )

    styles = getSampleStyleSheet()

    # Custom typography
    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=26,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=6,
    )

    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#0284C7"),
        spaceAfter=14,
    )

    h1_style = ParagraphStyle(
        "Heading1_Custom",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#0F172A"),
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True,
    )

    h2_style = ParagraphStyle(
        "Heading2_Custom",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True,
    )

    body_style = ParagraphStyle(
        "Body_Custom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#334155"),
        spaceAfter=6,
    )

    callout_style = ParagraphStyle(
        "Callout_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Oblique",
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#1E293B"),
    )

    table_cell_style = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=11.5,
        textColor=colors.HexColor("#1E293B"),
    )

    table_header_style = ParagraphStyle(
        "TableHeader",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=11.5,
        textColor=colors.white,
    )

    story = []

    # ================= 1. COVER / HEADER BANNER ================= #
    story.append(Paragraph(clean_text(proposal_data.job_title), title_style))
    story.append(Paragraph("TECHNICAL CLIENT PROPOSAL & EXECUTION BLUEPRINT", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#0284C7"), spaceAfter=14))

    # Metadata Grid Table
    client_display = proposal_data.client_name or "Hiring Team"
    if proposal_data.client_company:
        client_display += f" ({proposal_data.client_company})"

    meta_data = [
        [
            Paragraph("<b>Target Client:</b>", table_cell_style),
            Paragraph(clean_text(client_display), table_cell_style),
            Paragraph("<b>Date:</b>", table_cell_style),
            Paragraph(datetime.now().strftime("%B %d, %Y"), table_cell_style),
        ],
        [
            Paragraph("<b>Technical Consultant:</b>", table_cell_style),
            Paragraph(clean_text(f"{proposal_data.freelancer_name} — {proposal_data.freelancer_title}"), table_cell_style),
            Paragraph("<b>Estimated Timeline:</b>", table_cell_style),
            Paragraph(clean_text(proposal_data.expected_timeline or "Phased Milestones"), table_cell_style),
        ]
    ]
    meta_table = Table(meta_data, colWidths=[110, 160, 95, 139])
    meta_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 14))

    # ================= 2. EXECUTIVE SUMMARY & OBJECTIVES ================= #
    story.append(Paragraph("1. Executive Summary", h1_style))
    story.append(Paragraph(clean_text(proposal_data.executive_summary), body_style))
    story.append(Spacer(1, 8))

    if proposal_data.client_business_objective or proposal_data.main_technical_problem:
        obj_text = ""
        if proposal_data.client_business_objective:
            obj_text += f"<b>Primary Business Objective:</b> {proposal_data.client_business_objective}<br/><br/>"
        if proposal_data.main_technical_problem:
            obj_text += f"<b>Main Technical Challenge:</b> {proposal_data.main_technical_problem}"
        
        obj_table = Table([[Paragraph(clean_text(obj_text), callout_style)]], colWidths=[504])
        obj_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F0F9FF")),
            ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#BAE6FD")),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ]))
        story.append(obj_table)
        story.append(Spacer(1, 10))

    # ================= 3. UNDERSTANDING OF REQUIREMENTS ================= #
    story.append(Paragraph("2. Understanding Your Requirements", h1_style))
    story.append(Paragraph(clean_text(proposal_data.understanding_of_requirements), body_style))
    story.append(Spacer(1, 10))

    # ================= 4. REQUIREMENTS TRACEABILITY MATRIX ================= #
    if proposal_data.requirements_matrix:
        story.append(Paragraph("3. Requirements Traceability Matrix", h1_style))
        story.append(Paragraph("Every requirement from your job description maps directly to an architectural component, implementation phase, and verifiable acceptance criteria:", body_style))

        matrix_rows = [[
            Paragraph("JD Requirement", table_header_style),
            Paragraph("Proposed Technical Solution", table_header_style),
            Paragraph("Phase", table_header_style),
            Paragraph("Deliverable", table_header_style),
            Paragraph("Acceptance Criteria", table_header_style),
        ]]

        for r in proposal_data.requirements_matrix:
            matrix_rows.append([
                Paragraph(clean_text(r.jd_requirement), table_cell_style),
                Paragraph(clean_text(r.proposed_solution), table_cell_style),
                Paragraph(clean_text(r.implementation_phase), table_cell_style),
                Paragraph(clean_text(r.deliverable), table_cell_style),
                Paragraph(clean_text(r.acceptance_criteria), table_cell_style),
            ])

        m_table = Table(matrix_rows, colWidths=[100, 120, 80, 94, 110])
        m_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
            ("ALIGN", (0, 0), (-1, -1), "LEFT"),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(m_table)
        story.append(Spacer(1, 14))

    # ================= 5. TECHNICAL ARCHITECTURE ================= #
    if proposal_data.technical_architecture:
        arch = proposal_data.technical_architecture
        story.append(Paragraph("4. Technical Solution Architecture", h1_style))
        story.append(Paragraph(clean_text(arch.overview), body_style))

        if arch.layers:
            story.append(Paragraph("System Architectural Layers", h2_style))
            layer_rows = [[
                Paragraph("Layer Name", table_header_style),
                Paragraph("Responsibility & Purpose", table_header_style),
                Paragraph("Components & Modules", table_header_style),
                Paragraph("Technologies Used", table_header_style),
            ]]
            for l in arch.layers:
                layer_rows.append([
                    Paragraph(f"<b>{clean_text(l.name)}</b>", table_cell_style),
                    Paragraph(clean_text(l.description), table_cell_style),
                    Paragraph(clean_text(", ".join(l.components)), table_cell_style),
                    Paragraph(clean_text(", ".join(l.technologies)), table_cell_style),
                ])
            layer_table = Table(layer_rows, colWidths=[110, 150, 134, 110])
            layer_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]))
            story.append(layer_table)
            story.append(Spacer(1, 8))

        if arch.data_flow_description:
            story.append(Paragraph("<b>Data Flow Dynamics:</b>", h2_style))
            story.append(Paragraph(clean_text(arch.data_flow_description), body_style))

        if arch.system_boundaries or arch.security_controls:
            sec_text = ""
            if arch.system_boundaries:
                sec_text += f"<b>System Boundaries:</b> {arch.system_boundaries}<br/><br/>"
            if arch.security_controls:
                sec_text += f"<b>Security Controls:</b> {arch.security_controls}"
            sec_table = Table([[Paragraph(clean_text(sec_text), table_cell_style)]], colWidths=[504])
            sec_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]))
            story.append(sec_table)
            story.append(Spacer(1, 10))

    # ================= 6. DETAILED EXECUTION PLAN ================= #
    if proposal_data.execution_plan:
        story.append(PageBreak())
        story.append(Paragraph("5. Detailed Phase-by-Phase Execution Plan", h1_style))
        story.append(Paragraph("Every phase follows a disciplined execution approach with concrete deliverables and verifiable acceptance criteria:", body_style))

        for idx, phase in enumerate(proposal_data.execution_plan, 1):
            phase_story = []
            phase_title = f"{phase.phase_name}"
            phase_story.append(Paragraph(clean_text(phase_title), h2_style))
            phase_story.append(Paragraph(f"<b>Objective:</b> {clean_text(phase.objective)}", body_style))
            
            p_content = ""
            if phase.tasks:
                p_content += "<b>Tasks & Subtasks:</b><br/>"
                for t in phase.tasks:
                    p_content += f"• {t}<br/>"
                p_content += "<br/>"

            if phase.implementation_approach:
                p_content += f"<b>Implementation Approach:</b> {phase.implementation_approach}<br/><br/>"
            if phase.technologies_tools:
                p_content += f"<b>Technologies & Tools:</b> {', '.join(phase.technologies_tools)}<br/><br/>"
            if phase.deliverables:
                p_content += f"<b>Key Deliverables:</b> {', '.join(phase.deliverables)}<br/><br/>"
            if phase.acceptance_criteria:
                p_content += f"<b>Acceptance Criteria:</b> {phase.acceptance_criteria}<br/><br/>"
            if phase.estimated_duration:
                p_content += f"<b>Estimated Duration:</b> {phase.estimated_duration}"

            phase_box = Table([[Paragraph(clean_text(p_content), table_cell_style)]], colWidths=[504])
            phase_box.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FFFFFF")),
                ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor("#94A3B8")),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]))
            phase_story.append(phase_box)
            phase_story.append(Spacer(1, 10))
            story.append(KeepTogether(phase_story))

    # ================= 7. TIMELINE & MILESTONES ================= #
    if proposal_data.milestones:
        story.append(Paragraph("6. Project Timeline & Milestones", h1_style))
        story.append(Paragraph("Proposed milestone schedule with explicit approval gates to ensure transparency at every stage:", body_style))

        m_rows = [[
            Paragraph("Milestone", table_header_style),
            Paragraph("Tasks Included", table_header_style),
            Paragraph("Estimated Duration", table_header_style),
            Paragraph("Expected Deliverables", table_header_style),
            Paragraph("Client Approval", table_header_style),
        ]]
        for m in proposal_data.milestones:
            m_rows.append([
                Paragraph(f"<b>{clean_text(m.milestone_name)}</b>", table_cell_style),
                Paragraph(clean_text("<br/>• ".join([""] + m.tasks_included)).lstrip("<br/>"), table_cell_style),
                Paragraph(clean_text(m.estimated_duration), table_cell_style),
                Paragraph(clean_text(m.expected_output), table_cell_style),
                Paragraph("Required Gate" if m.client_approval_required else "Notification", table_cell_style),
            ])
        milestone_table = Table(m_rows, colWidths=[110, 140, 74, 110, 70])
        milestone_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(milestone_table)
        story.append(Spacer(1, 14))

    # ================= 8. TESTING, QA & DEPLOYMENT ================= #
    story.append(Paragraph("7. Quality Assurance, Deployment & Handover", h1_style))
    if proposal_data.testing_qa_strategy:
        story.append(Paragraph("<b>Testing & Verification Protocol:</b>", h2_style))
        story.append(Paragraph(clean_text(proposal_data.testing_qa_strategy), body_style))

    if proposal_data.deployment_handover_strategy:
        story.append(Paragraph("<b>Deployment & Handover Strategy:</b>", h2_style))
        story.append(Paragraph(clean_text(proposal_data.deployment_handover_strategy), body_style))
    story.append(Spacer(1, 10))

    # ================= 9. RISKS, ASSUMPTIONS & QUESTIONS ================= #
    story.append(Paragraph("8. Project Assumptions & Clarification Questions", h1_style))
    if proposal_data.assumptions:
        story.append(Paragraph("<b>Key Project Assumptions:</b>", h2_style))
        for a in proposal_data.assumptions:
            story.append(Paragraph(clean_text(f"• {a}"), body_style))

    if proposal_data.risks_and_mitigations:
        story.append(Paragraph("<b>Risks & Mitigation Strategies:</b>", h2_style))
        for r in proposal_data.risks_and_mitigations:
            story.append(Paragraph(clean_text(f"• {r}"), body_style))

    if proposal_data.clarification_questions:
        story.append(Paragraph("<b>Technical Clarification Questions for Kickoff:</b>", h2_style))
        for q in proposal_data.clarification_questions:
            story.append(Paragraph(clean_text(f"• {q}"), body_style))
    story.append(Spacer(1, 14))

    # ================= 10. FREELANCE UPWORK COVER LETTER ================= #
    story.append(PageBreak())
    story.append(Paragraph("9. Upwork Cover Letter & Introduction", h1_style))
    story.append(Paragraph("The following personalized cover letter introduces the proposal on Upwork:", body_style))

    letter_box = Table([[Paragraph(clean_text(proposal_data.cover_letter), body_style)]], colWidths=[504])
    letter_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
        ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#0284C7")),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(letter_box)

    # Build document
    doc.build(story, canvasmaker=NumberedCanvas)
    return pdf_path
