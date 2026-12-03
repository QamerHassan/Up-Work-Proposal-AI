"""
Diagram Renderer Module.
Generates clean, high-resolution PNG architecture and workflow diagrams
using PIL (Pillow), saving them to disk for direct embedding into Word (.docx) documents.
Eliminates Mermaid code blocks, localhost URLs, and blob links from client-facing documents.
All labels are dynamically passed from the proposal data — no hardcoded MERN defaults.
"""
import os
import re
from pathlib import Path
from typing import Optional, List, Tuple
from PIL import Image, ImageDraw, ImageFont


def _get_font(size: int = 14, bold: bool = False):
    """Safely retrieves a PIL font with graceful fallback."""
    font_names = [
        "calibrib.ttf" if bold else "calibri.ttf",
        "arialbd.ttf" if bold else "arial.ttf",
        "segoeuib.ttf" if bold else "segoeui.ttf",
    ]
    # Check Windows fonts
    win_fonts = Path(os.environ.get("WINDIR", "C:\\Windows")) / "Fonts"
    for name in font_names:
        p = win_fonts / name
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size)
            except Exception:
                pass
    try:
        return ImageFont.load_default()
    except Exception:
        return None


def _wrap_text(text: str, max_chars: int) -> List[str]:
    """Wraps text to fit within max_chars per line."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        if len(current) + len(word) + 1 <= max_chars:
            current = (current + " " + word).strip()
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines or [""]


def generate_architecture_diagram_image(
    layers: Optional[List[Tuple[str, str, str]]] = None,
    output_path: Optional[str] = None,
) -> str:
    """
    Renders an enterprise-grade 2x high-resolution system architecture flowchart.

    Args:
        layers: List of (category_tag, title, description) tuples for each layer.
                If None, a generic placeholder is drawn.
        output_path: Absolute path to save the PNG. Auto-generated if None.

    Returns:
        Absolute path to the generated PNG image.
    """
    if not output_path:
        out_dir = Path("output") / "diagrams"
        out_dir.mkdir(parents=True, exist_ok=True)
        output_path = str(out_dir / "architecture_blueprint.png")
    else:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    # Default generic layers if none provided
    if not layers:
        layers = [
            ("CLIENT LAYER", "Web Browser & Client Devices", "Desktop / Mobile Responsive Viewports"),
            ("PRESENTATION LAYER", "Frontend Application", "Interactive UI, Charts, Tables, Search & Pagination"),
            ("API & SERVICE LAYER", "Backend Service Layer", "RESTful Endpoints, Authentication & Authorization"),
            ("DATA PERSISTENCE LAYER", "Database Layer", "Optimized Schemas, Indexing & Connection Pooling"),
            ("DEVOPS & INFRASTRUCTURE", "Deployment & CI/CD", "Containerization, Automated Pipeline & Health Checks"),
        ]

    # Dimensions (2x Retina scale)
    width = 1600
    box_h = 110
    box_spacing = 55
    banner_h = 90
    padding_top = 30
    padding_bottom = 30
    height = banner_h + padding_top + len(layers) * (box_h + box_spacing) + padding_bottom

    img = Image.new("RGBA", (width, height), (248, 250, 252, 255))  # #F8FAFC
    draw = ImageDraw.Draw(img)

    # Fonts
    font_title_main = _get_font(26, bold=True)
    font_box_title = _get_font(20, bold=True)
    font_box_desc = _get_font(15, bold=False)
    font_tag = _get_font(13, bold=True)

    # Banner Header
    draw.rectangle([0, 0, width, banner_h], fill=(15, 23, 42, 255))  # Slate 900
    draw.text((60, 28), "TECHNICAL ARCHITECTURE & DATA FLOW BLUEPRINT", font=font_title_main, fill=(255, 255, 255, 255))

    accent_colors = [
        (37, 99, 235),    # Blue
        (2, 132, 199),    # Cyan
        (15, 118, 110),   # Teal
        (180, 83, 9),     # Amber
        (79, 70, 229),    # Indigo
        (16, 185, 129),   # Emerald
    ]

    box_w = 1380
    start_x = (width - box_w) // 2
    curr_y = banner_h + padding_top

    for i, (tag, title, desc) in enumerate(layers):
        accent_color = accent_colors[i % len(accent_colors)]

        # Shadow
        draw.rounded_rectangle(
            [start_x + 4, curr_y + 4, start_x + box_w + 4, curr_y + box_h + 4],
            radius=12, fill=(226, 232, 240, 160)
        )
        # Main card
        draw.rounded_rectangle(
            [start_x, curr_y, start_x + box_w, curr_y + box_h],
            radius=12, fill=(255, 255, 255, 255), outline=(203, 213, 225, 255), width=2
        )
        # Accent left stripe
        draw.rounded_rectangle(
            [start_x, curr_y, start_x + 14, curr_y + box_h],
            radius=6, fill=accent_color
        )

        # Category badge
        tag_text = tag[:40]
        badge_w = len(tag_text) * 10 + 20
        draw.rounded_rectangle(
            [start_x + 30, curr_y + 12, start_x + 30 + badge_w, curr_y + 36],
            radius=5, fill=(accent_color[0], accent_color[1], accent_color[2], 25)
        )
        draw.text((start_x + 40, curr_y + 15), tag_text, font=font_tag, fill=accent_color)

        # Title
        draw.text((start_x + 30, curr_y + 44), title[:80], font=font_box_title, fill=(15, 23, 42, 255))

        # Description (truncated to fit)
        desc_text = desc[:120]
        draw.text((start_x + 30, curr_y + 76), desc_text, font=font_box_desc, fill=(100, 116, 139, 255))

        # Down arrow to next box
        if i < len(layers) - 1:
            arrow_cx = width // 2
            arrow_y1 = curr_y + box_h + 6
            arrow_y2 = arrow_y1 + box_spacing - 14
            draw.line([(arrow_cx, arrow_y1), (arrow_cx, arrow_y2)], fill=(148, 163, 184, 255), width=3)
            draw.polygon(
                [(arrow_cx - 8, arrow_y2 - 6), (arrow_cx + 8, arrow_y2 - 6), (arrow_cx, arrow_y2 + 4)],
                fill=(100, 116, 139, 255)
            )

        curr_y += box_h + box_spacing

    img.save(output_path, "PNG", dpi=(300, 300))
    return str(Path(output_path).resolve())


def generate_workflow_diagram_image(
    phases: Optional[List[Tuple[str, str]]] = None,
    output_path: Optional[str] = None,
) -> str:
    """
    Renders an enterprise project execution workflow diagram.

    Args:
        phases: List of (title, description) tuples for up to 6 phases.
                If None, generic placeholder phases are used.
        output_path: Absolute path to save PNG. Auto-generated if None.

    Returns:
        Absolute path to the generated PNG image.
    """
    if not output_path:
        out_dir = Path("output") / "diagrams"
        out_dir.mkdir(parents=True, exist_ok=True)
        output_path = str(out_dir / "project_workflow_diagram.png")
    else:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    # Default phases if none provided
    if not phases:
        phases = [
            ("1. Discovery & Specification", "Confirm Scope, Requirements & Architecture"),
            ("2. Design & Schema Planning", "Data Models, API Contracts & UI Wireframes"),
            ("3. Core Implementation", "Backend APIs + Frontend Dashboard Development"),
            ("4. Automated Testing & QA", "Unit Tests, Integration Tests & Staging Validation"),
            ("5. Deployment & Go-Live", "Production Deployment & Health Checks"),
            ("6. UAT & Handover", "Client Verification, Docs & Sign-off"),
        ]

    phase_items = phases[:8]
    n_phases = len(phase_items)

    cols_per_row = 4 if n_phases > 6 else 3
    row_count = (n_phases + cols_per_row - 1) // cols_per_row

    width = 1600
    card_w = 320 if cols_per_row == 4 else 420
    card_h = 185
    gap_x = 45 if cols_per_row == 4 else 65
    gap_y = 55
    start_x = (width - (cols_per_row * card_w + (cols_per_row - 1) * gap_x)) // 2
    start_y = 125
    height = start_y + row_count * (card_h + gap_y) + 30

    img = Image.new("RGBA", (width, height), (248, 250, 252, 255))
    draw = ImageDraw.Draw(img)

    font_title = _get_font(26, bold=True)
    font_step_num = _get_font(16, bold=True)
    font_step_title = _get_font(17 if cols_per_row == 4 else 18, bold=True)
    font_step_desc = _get_font(13 if cols_per_row == 4 else 14, bold=False)

    # Banner Header
    draw.rectangle([0, 0, width, 90], fill=(15, 23, 42, 255))
    draw.text((60, 28), "PROJECT EXECUTION & DELIVERY WORKFLOW", font=font_title, fill=(255, 255, 255, 255))

    step_colors = [
        (37, 99, 235), (2, 132, 199), (15, 118, 110),
        (217, 119, 6), (79, 70, 229), (16, 185, 129),
        (14, 165, 233), (168, 85, 247)
    ]

    for idx, (p_title, p_desc) in enumerate(phase_items):
        r = idx // cols_per_row
        c = idx % cols_per_row
        cx = start_x + c * (card_w + gap_x)
        cy = start_y + r * (card_h + gap_y)
        color = step_colors[idx % len(step_colors)]

        # Shadow
        draw.rounded_rectangle(
            [cx + 4, cy + 4, cx + card_w + 4, cy + card_h + 4],
            radius=12, fill=(226, 232, 240, 160)
        )
        # Card
        draw.rounded_rectangle(
            [cx, cy, cx + card_w, cy + card_h],
            radius=12, fill=(255, 255, 255, 255), outline=(203, 213, 225, 255), width=2
        )
        # Top color bar
        draw.rounded_rectangle([cx, cy, cx + card_w, cy + 10], radius=5, fill=color)

        # Step badge
        draw.rounded_rectangle(
            [cx + 16, cy + 22, cx + 105, cy + 48],
            radius=6, fill=(color[0], color[1], color[2], 25)
        )
        draw.text((cx + 24, cy + 26), f"STEP {idx + 1}", font=font_step_num, fill=color)

        # Title
        title_display = p_title[:32 if cols_per_row == 4 else 38]
        draw.text((cx + 16, cy + 58), title_display, font=font_step_title, fill=(15, 23, 42, 255))

        # Description (wrapped)
        desc_lines = _wrap_text(p_desc, 34 if cols_per_row == 4 else 42)
        desc_y = cy + 92
        for line in desc_lines[:3]:
            draw.text((cx + 16, desc_y), line, font=font_step_desc, fill=(100, 116, 139, 255))
            desc_y += 18

        # Connector arrow to next card in same row
        if c < cols_per_row - 1 and idx + 1 < n_phases:
            line_y = cy + card_h // 2
            x1 = cx + card_w + 4
            x2 = cx + card_w + gap_x - 4
            draw.line([(x1, line_y), (x2, line_y)], fill=(148, 163, 184, 255), width=3)
            draw.polygon(
                [(x2 - 10, line_y - 5), (x2 - 10, line_y + 5), (x2, line_y)],
                fill=(100, 116, 139, 255)
            )

    img.save(output_path, "PNG", dpi=(300, 300))
    return str(Path(output_path).resolve())


def build_architecture_layers_from_proposal(cpd: object) -> List[Tuple[str, str, str]]:
    """
    Extracts architecture layer data from a CompleteProposalData object
    and formats it for generate_architecture_diagram_image().
    Falls back to generic layers if no architecture is set.
    """
    layers = []
    arch = getattr(cpd, "technical_architecture", None)
    if arch:
        for layer in (getattr(arch, "layers", []) or []):
            tag = getattr(layer, "name", "") or getattr(layer, "layer_name", "") or "LAYER"
            techs = getattr(layer, "technologies", [])
            if isinstance(techs, list):
                tech_str = ", ".join(techs[:4])
            else:
                tech_str = str(techs)
            desc = getattr(layer, "description", "") or ""
            # Combine tech + description for display
            display_title = tech_str[:70] if tech_str else tag
            display_desc = desc[:100]
            layers.append((tag.upper()[:40], display_title, display_desc))
    return layers or []


def build_workflow_phases_from_proposal(cpd: object) -> List[Tuple[str, str]]:
    """
    Extracts execution phase data from a CompleteProposalData object
    and formats it for generate_workflow_diagram_image().
    Falls back to milestone titles if no execution phases are set.
    """
    phases = []
    # Check workflow_nodes first if available and rich
    wf_nodes = getattr(cpd, "workflow_nodes", []) or []
    if wf_nodes and len(wf_nodes) >= 4:
        for node in wf_nodes[:8]:
            title = getattr(node, "title", "") or ""
            # Strip any gen_ or step_ IDs if present in title
            title = re.sub(r"^(?:gen|step|node)_\w+[:\s-]*", "", title).strip()
            desc = getattr(node, "description", "") or ""
            if title:
                phases.append((title[:40], desc[:80]))
    if not phases:
        exec_phases = getattr(cpd, "execution_phases", []) or getattr(cpd, "execution_plan", []) or []
        for phase in exec_phases[:8]:
            title = getattr(phase, "phase_name", "") or ""
            title = re.sub(r"^Phase\s+\d+\s*[:–-]\s*", "", title).strip()
            desc = getattr(phase, "objective", "") or ""
            if title:
                phases.append((title[:40], desc[:80]))

    if not phases:
        for m in (getattr(cpd, "milestones", []) or [])[:8]:
            title = getattr(m, "milestone_name", "") or ""
            title = re.sub(r"^Milestone\s+\d+\s*[:–-]\s*", "", title).strip()
            expected = getattr(m, "expected_output", "") or ""
            if title:
                phases.append((title[:40], expected[:80]))

    return phases or []
