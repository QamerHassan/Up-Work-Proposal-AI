"""
Specialized Domain Synthesizers for Professional Upwork Proposals.

Provides comprehensive, enterprise-grade synthesizers across diverse non-software and
specialized professions, ensuring that proposals match the exact industry domain:
- Content Creation & Copywriting
- Graphic Design & Brand Identity
- Video Editing & Post-Production
- SEO & Organic Growth Strategy
- Virtual & Executive Assistance
- Universal Dynamic Synthesizer (for any unknown / unseen profession)
"""
import re
from typing import Dict, Any, List, Optional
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
from modules.jd_analyzer import UniversalJobAnalysis


def _format_sign_off(freelancer_name: str, freelancer_title: str, default_title: str) -> str:
    """Formats a truthful, professional closing without leaking test/placeholder data or mismatched titles."""
    name = (freelancer_name or "").strip()
    title = (freelancer_title or "").strip()

    software_markers = ["engineer", "developer", "programmer", "devops", "architect", "data scientist", "coder", "sysadmin", "technical specialist"]
    is_software_title = any(m in title.lower() for m in software_markers)
    default_is_software = any(m in default_title.lower() for m in software_markers)
    if not title or (is_software_title and not default_is_software):
        title = default_title

    test_names = ("david miller", "freelancer", "[freelancer name]", "n/a", "none", "your name", "[your name]")
    if not name or name.lower() in test_names:
        if title:
            return f"Best regards,\n[Your Name]\n{title}"
        return "Best regards,\n[Your Name]"

    if title:
        return f"Best regards,\n{name}\n{title}"
    return f"Best regards,\n{name}"


# =========================================================================
# 1. CONTENT CREATION & COPYWRITING SYNTHESIZER
# =========================================================================

def synthesize_content_creation_proposal(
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
    analysis: Optional[UniversalJobAnalysis] = None,
) -> CompleteProposalData:
    """High-converting proposal for Content Creation, Short-Form Videos, and Copywriting."""
    salutation = f"Hi {client_name}," if client_name else "Hello,"
    company_mention = f" for {client_company}" if client_company else ""

    cover_letter = (
        f"{salutation}\n\n"
        f"Your project{company_mention} calls for a high-retention content creation strategy that drives organic viewer engagement, "
        f"builds an active community, and delivers consistent, publishing-ready short-form assets across TikTok, Instagram Reels, and YouTube Shorts. "
        f"Rather than creating generic, uninspired videos that get lost in the feed, I engineer data-driven content tailored to current platform algorithms, "
        f"pairing strong 3-second visual hooks with structured storytelling and clear calls-to-action.\n\n"
        f"My proposed workflow begins with a comprehensive brand discovery and audience persona audit to establish your core content pillars. "
        f"I develop an editorial 30-day content calendar with fully scripted concepts before moving into video production. Every video is edited in CapCut / Premiere Pro "
        f"with high-contrast animated subtitles, calibrated audio levels (-14 LUFS), and tight pacing designed for maximum watch-time retention.\n\n"
        f"I have prepared an end-to-end proposal below outlining the content production pipeline, milestone schedule, editorial review gates, and deliverable standards.\n\n"
        f"One quick question to get started: Do you already have existing brand assets and video footage ready, or will we establish the visual direction and creative concepts from scratch in Milestone 1?\n\n"
        f"{_format_sign_off(freelancer_name, freelancer_title, 'Content Creator & Social Media Strategist')}"
    )

    executive_summary = (
        f"This proposal presents an end-to-end content creation and organic growth blueprint for '{job_title or 'Client Content Project'}'. "
        "The strategy is centered on three core performance drivers: (1) systematic audience and competitor research that isolates high-performing topics; "
        "(2) structured storytelling and scripted hooks optimized for the first 3 seconds of viewer attention; and (3) high-production editing featuring "
        "dynamic subtitles, color grading, and platform-compliant vertical (9:16) formatting. "
        "Every piece of content is organized within a transparent monthly content calendar, subjected to rigorous editorial proofing, and delivered publishing-ready "
        "with platform-optimized captions, sound choices, and conversion-focused hashtags."
    )

    understanding = (
        "Based on thorough analysis of your job description, the core deliverables and expectations are:\n"
        "1. **Strategic Content Calendar:** A structured 30-day schedule detailing publishing dates, topic pillars, and platform distribution.\n"
        "2. **Short-Form Video Scripting:** Engaging scripts featuring compelling opening hooks, concise value delivery, and high-converting CTAs.\n"
        "3. **High-Impact Video Production:** Professional vertical (9:16) video creation with dynamic motion typography, sound effects, and clean pacing.\n"
        "4. **Brand Tone & Aesthetic Consistency:** Strict adherence to your visual identity, color palettes, and audience communication voice.\n"
        "5. **Editorial Review & Quality Control:** A formal review process allowing iterative client feedback and revisions prior to final delivery."
    )

    matrix = [
        RequirementMapping(
            jd_requirement="Monthly social media content calendar & strategy",
            proposed_solution="Develop a 30-day editorial calendar in Notion/Sheets with topic pillars, hooks, and release dates",
            implementation_phase="Phase 1: Brand Discovery & Editorial Planning",
            deliverable="30-Day Master Editorial Content Calendar",
            acceptance_criteria="Calendar covers full publishing schedule with defined hooks, platform formats, and target audience angles",
            status="Confirmed"
        ),
        RequirementMapping(
            jd_requirement="High-retention short-form video scripting (TikTok / Reels)",
            proposed_solution="Write scripts with 3-second retention hooks, structured narrative, and platform-specific CTAs",
            implementation_phase="Phase 2: Creative Ideation & Scriptwriting",
            deliverable="Complete Script Bank with Hooks & Directing Notes",
            acceptance_criteria="100% of scripts approved by client prior to video recording or asset assembly",
            status="Confirmed"
        ),
        RequirementMapping(
            jd_requirement="Video editing, captions, and publishing-ready deliverables",
            proposed_solution="Edit vertical (9:16) videos in CapCut / Premiere Pro with animated captions, B-roll, and audio sweetening",
            implementation_phase="Phase 3: Production, Dynamic Editing & Proofing",
            deliverable="Full HD 1080x1920 MP4 Video Masters & Source Files",
            acceptance_criteria="Video playback seamless, subtitles 100% typo-free, audio mastered to -14 LUFS, and zero compression artifacts",
            status="Confirmed"
        ),
        RequirementMapping(
            jd_requirement="Performance optimization & platform formatting",
            proposed_solution="Draft high-engagement captions, researched hashtag clusters, and audio trend recommendations",
            implementation_phase="Phase 4: Publishing Optimization & Review",
            deliverable="Copy Bank, Hashtag Strategy & Performance Report",
            acceptance_criteria="Each video packaged with tailored caption, recommended sound, and thumbnail frame recommendation",
            status="Confirmed"
        ),
    ]

    mermaid = (
        "graph TD\n"
        "  A[Client Creative Brief & Audience Research] --> B[Topic Research & Competitor Benchmark]\n"
        "  B --> C[30-Day Content Calendar & Topic Pillars]\n"
        "  C --> D[Scriptwriting & 3-Second Hook Design]\n"
        "  D --> E{Client Script Approval}\n"
        "  E -->|Approved| F[Batch Video Production & Footage Ingestion]\n"
        "  E -->|Revisions| D\n"
        "  F --> G[Video Editing, Motion Captions & Sound Design]\n"
        "  G --> H{Final Video Quality Review}\n"
        "  H -->|Approved| I[Publishing-Ready Master Deliverables Delivered]\n"
        "  H -->|Revisions| G\n"
        "  I --> J[Post-Publishing Analytics & Growth Review]\n"
    )

    tech_arch = TechnicalArchitecture(
        overview="Structured Content Production and Distribution Pipeline engineered for social media reach and viewer retention.",
        pattern_type="Creative Production Pipeline",
        mermaid_syntax=mermaid,
        mermaid_diagram=mermaid,
        data_flow_description="Audience trends flow into scriptwriting, feeding into video production, quality review, and final multi-platform publishing.",
        system_boundaries="All original creative assets, scripts, and video masters are owned 100% by the client upon milestone delivery.",
        external_dependencies=["Client brand assets and raw video clips", "Approved audio libraries and platform accounts"],
        assumptions=["Client will provide timely script sign-off within 48 hours to maintain production velocity."],
        security_controls="All unpublished campaign concepts, client media, and scripts protected under strict confidentiality.",
        layers=[
            ArchitectureLayer("Audience & Research Layer", "Trend auditing, audience persona analysis, and competitor content benchmarks", ["Notion", "Google Trends", "AnswerThePublic"], ["Market Research"]),
            ArchitectureLayer("Editorial & Scripting Layer", "Content calendar scheduling, hook development, and narrative scriptwriting", ["Google Docs", "Notion", "Grammarly"], ["Copywriting"]),
            ArchitectureLayer("Production & Editing Layer", "Vertical video editing, animated captions, color grading, and audio mastering", ["CapCut Pro", "Adobe Premiere Pro", "Canva Pro"], ["Video Production"]),
            ArchitectureLayer("Publishing & Analytics Layer", "Multi-platform export formatting, caption copy banks, and engagement tracking", ["Meta Business Suite", "TikTok Studio", "Google Drive"], ["Distribution"]),
        ]
    )

    nodes = [
        WorkflowNode("cc_1", "Brand Discovery & Audience Research", "phase", "Phase 1: Discovery", "Audit client brand voice, target demographic, and competitor benchmarks.", ["Review client brief", "Analyze top niche content"], ["Client Brief"], ["Audience Persona & Pillar Matrix"], ["Notion"], [], "Core content pillars established", "2-3 Days"),
        WorkflowNode("cc_2", "Are Scripts Approved by Client?", "decision", "Phase 2: Ideation", "Review scripts, hooks, and visual directing notes with client.", ["Review scripts", "Collect feedback"], ["Script Drafts"], ["Approved Script Bank"], ["Google Docs"], ["cc_1"], "All scripts approved", "1-2 Days"),
        WorkflowNode("cc_3", "Batch Video Production & Editing", "task", "Phase 3: Production", "Assemble footage, cut to pacing, add motion typography and audio effects.", ["Record/source clips", "Edit vertical video"], ["Approved Scripts"], ["Rough Cut Videos"], ["CapCut", "Premiere"], ["cc_2"], "All video edits assembled", "5-7 Days"),
        WorkflowNode("cc_4", "Quality Proofing & Audio-Visual Review", "task", "Phase 4: Review", "Verify caption accuracy, color balance, aspect ratio, and audio normalization.", ["Proofread subtitles", "Check audio levels"], ["Rough Cuts"], ["Polished Video Masters"], ["Audition", "Canva"], ["cc_3"], "Zero visual or audio defects", "2-3 Days"),
        WorkflowNode("cc_5", "Final Delivery & Publishing Runbook", "deliverable", "Phase 5: Handover", "Deliver high-resolution MP4s, project files, captions, and hashtag strategy.", ["Package MP4 files", "Export project files"], ["Polished Masters"], ["Publishing-Ready Assets & Calendar"], ["Google Drive"], ["cc_4"], "Full asset package verified", "1 Day"),
    ]

    edges = [
        WorkflowEdge("cc_1", "cc_2", "Pillars & Calendar Established"),
        WorkflowEdge("cc_2", "cc_3", "Scripts Approved", "Yes"),
        WorkflowEdge("cc_2", "cc_1", "Refine Angle / Topic", "No"),
        WorkflowEdge("cc_3", "cc_4", "Batch Videos Edited"),
        WorkflowEdge("cc_4", "cc_5", "Quality Gate Passed -> Deliver"),
    ]

    exec_plan = [
        ExecutionPhase("Phase 1: Brand Discovery & Content Strategy", "cc_p1", "Establish content pillars, audience tone, and 30-day publishing schedule.", ["Audit competitor accounts", "Define 4-5 core content pillars", "Draft editorial calendar"], "Data-driven research", ["Notion", "Google Sheets"], "Brand guidelines & brief", "Kickoff", ["30-Day Master Content Calendar"], "Client approval of topics", "Changing target audience", "3 Days"),
        ExecutionPhase("Phase 2: Scriptwriting & Hook Engineering", "cc_p2", "Write retention-focused scripts with tested 3-second opening hooks.", ["Write video scripts", "Design visual scene direction", "Incorporate calls to action"], "High-retention storytelling", ["Google Docs", "Grammarly"], "Approved Calendar", "Phase 1", ["Complete Script Bank"], "All scripts approved by client", "Script revisions", "4 Days"),
        ExecutionPhase("Phase 3: Video Production & Dynamic Editing", "cc_p3", "Record or ingest footage, edit pacing, add animated captions and sound effects.", ["Cut footage to pacing", "Generate high-contrast subtitles", "Integrate B-roll and sound effects"], "Dynamic social editing", ["CapCut Pro", "Premiere Pro"], "Approved Scripts", "Phase 2", ["Full HD Video Masters"], "Clean pacing and audio sync", "Footage quality limitations", "6-8 Days"),
        ExecutionPhase("Phase 4: Quality Review, Revisions & Handover", "cc_p4", "Verify visual standards, incorporate client revisions, and package final assets.", ["Perform audio-visual proofing", "Implement client feedback", "Deliver master MP4 files and captions"], "Quality assurance protocol", ["Google Drive", "Canva Pro"], "Draft Videos", "Phase 3", ["Master Assets & Publishing Runbook"], "Final client sign-off", "Delayed review turnaround", "2-3 Days"),
    ]

    milestones = [
        MilestoneItem("Milestone 1: Brand Strategy & 30-Day Content Calendar", ["Audience & competitor analysis", "Content pillar matrix", "Complete 30-day editorial schedule"], "4-5 Days", "Kickoff", "Approved Content Calendar in Notion / Sheets", True),
        MilestoneItem("Milestone 2: Approved Script Bank & First Production Batch", ["Complete scriptwriting with hooks", "Batch video editing for first half", "Initial client review round"], "1.5 Weeks", "Milestone 1", "Batch 1 Videos with captions and sound", True),
        MilestoneItem("Milestone 3: Final Production Batch & Publishing Package", ["Remaining video batch production", "Final revisions and quality polish", "Caption bank and master export package"], "1 Week", "Milestone 2", "All final Full HD MP4 files and project assets", True),
    ]

    return CompleteProposalData(
        job_title=job_title or "Content Creation & Social Media Video Production",
        job_description=job_description,
        client_name=client_name,
        client_company=client_company,
        freelancer_name=freelancer_name,
        freelancer_title=freelancer_title or "Content Creator & Copywriting Specialist",
        freelancer_skills=freelancer_skills or "Content Creation, Scriptwriting, Video Editing, Social Media Strategy, Canva, CapCut",
        portfolio_url=portfolio_url,
        project_budget=project_budget,
        expected_timeline=expected_timeline or "3-4 Weeks Phased Delivery",
        custom_instructions=custom_instructions,
        executive_summary=executive_summary,
        understanding_of_requirements=understanding,
        client_business_objective=f"Produce high-retention, publishing-ready content for '{job_title or 'the project'}' that builds audience trust, boosts engagement, and drives consistent organic growth.",
        main_technical_problem="The primary challenge is capturing audience attention within the first 3 seconds, sustaining viewer retention through dynamic pacing, and maintaining brand consistency across multiple weekly deliverables.",
        proposed_solution="A structured content production pipeline combining deep audience trend research, psychological hook scripting, dynamic vertical video editing, and systematic quality assurance.",
        requirements_matrix=matrix,
        technical_architecture=tech_arch,
        workflow_nodes=nodes,
        workflow_edges=edges,
        execution_phases=exec_plan,
        milestones=milestones,
        testing_qa_strategy=(
            "Our editorial quality protocol verifies: (1) 3-second hook strength to maximize viewer retention; (2) vertical 9:16 safe-zone framing "
            "so UI elements on TikTok/Reels do not obscure subtitles; (3) 100% typographical accuracy on all animated captions; and (4) audio mastering "
            "calibrated to -14 LUFS to ensure speech intelligibility without digital clipping."
        ),
        deployment_handover_strategy=(
            "Final deliverables are packaged in a structured Google Drive repository including: Full HD 1080x1920 MP4 video masters, editable project files "
            "(CapCut / Premiere / Canva), a complete copy bank with formatted captions and hashtag clusters, and dedicated post-delivery support for minor adjustments."
        ),
        risks_and_mitigations=[
            "Trend Volatility: We review topic pillars weekly to incorporate emergent viral formats without derailing the core content strategy.",
            "Client Review Delays: We establish a structured 48-hour approval turnaround at each phase gate to ensure seamless weekly publishing.",
            "Algorithm Fluctuations: Content is optimized with evergreen topic angles to maintain long-term searchability alongside trending formats."
        ],
        assumptions=[
            "Client will provide existing brand identity assets (logos, color palettes) and any proprietary product media within 48 hours of kickoff.",
            "Revisions are focused on copy, pacing, and visual adjustments within the scope of approved scripts."
        ],
        clarification_questions=[
            "Do you have established brand guidelines and target audience personas, or will we define those during Phase 1 Discovery?",
            "What are your primary target platforms (e.g., TikTok, Instagram Reels, YouTube Shorts, LinkedIn Video)?"
        ],
        cover_letter=cover_letter,
        metadata={
            "archetype": "content_creation",
            "is_software_engineering": False,
            "category_display": "Content Creation & Copywriting",
            "profession": "Content Creator & Copywriting Specialist",
            "generator": "domain_synthesizer"
        }
    )


# =========================================================================
# 2. GRAPHIC DESIGN & BRAND IDENTITY SYNTHESIZER
# =========================================================================

def synthesize_graphic_design_proposal(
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
    analysis: Optional[UniversalJobAnalysis] = None,
) -> CompleteProposalData:
    """High-fidelity proposal for Graphic Design, Brand Identity, and Logo Systems."""
    salutation = f"Hi {client_name}," if client_name else "Hello,"
    company_mention = f" for {client_company}" if client_company else ""

    cover_letter = (
        f"{salutation}\n\n"
        f"Your project{company_mention} requires a cohesive, memorable brand identity and visual design system that commands attention, "
        f"communicates your brand values clearly, and scales effortlessly across digital platforms and physical media. "
        f"Rather than generating generic templates, I craft bespoke visual identities grounded in brand strategy, typographical hierarchy, "
        f"harmonious color theory, and versatile vector geometry.\n\n"
        f"My proposed design process begins with a creative discovery and visual moodboard alignment phase to lock in your preferred aesthetic direction. "
        f"From there, I develop distinctive logo concepts with real-world application mockups (packaging, website, social). Once a direction is chosen, "
        f"I refine every detail and deliver a complete Brand Guidelines book alongside industry-standard vector files (AI, EPS, SVG, transparent PNG).\n\n"
        f"I have prepared an end-to-end design blueprint below outlining the conceptual phases, milestone timeline, design proofing standards, and final asset deliverables.\n\n"
        f"One quick question to get started: Do you have an existing brand deck or specific competitor aesthetics you admire, or will we explore visual moodboards from scratch during Phase 1?\n\n"
        f"{_format_sign_off(freelancer_name, freelancer_title, 'Senior Brand Identity & Graphic Designer')}"
    )

    executive_summary = (
        f"This proposal delivers a comprehensive Brand Identity and Graphic Design Blueprint for '{job_title or 'Brand Design Project'}'. "
        "A strong visual identity is the primary foundation of customer trust and market differentiation. This project follows a proven 4-stage "
        "methodology: (1) Strategic Brand Discovery & Moodboard Alignment; (2) Iterative Concept Exploration & Vector Drafting; (3) Typographical & "
        "Color Palette Systematization; and (4) Comprehensive Brand Guidelines Compilation & Master Vector Asset Export. "
        "Every delivered graphic asset is built from scratch, commercially cleared, and provided in both vector master formats and digital web/social presets."
    )

    understanding = (
        "Based on the job requirements, the project scope encompasses:\n"
        "1. **Strategic Visual Direction:** Creative discovery, competitive landscape analysis, and curated moodboards.\n"
        "2. **Logo & Identity Suite:** Primary logo, secondary mark, brand submark, and responsive favicon formats.\n"
        "3. **Color & Typography System:** Primary and accent color palettes with exact HEX, RGB, CMYK, and Pantone values, plus font pairings.\n"
        "4. **Brand Collateral & Templates:** Reusable social media and marketing templates formatted for immediate client use in Canva / Figma.\n"
        "5. **Brand Guidelines & Asset Handover:** A polished Brand Book documenting usage rules alongside high-resolution master vector files."
    )

    matrix = [
        RequirementMapping(
            jd_requirement="Brand discovery & visual direction alignment",
            proposed_solution="Conduct brand questionnaire and assemble 2 contrasting visual moodboards with color & typography inspiration",
            implementation_phase="Phase 1: Creative Discovery & Moodboards",
            deliverable="Brand Discovery Brief & Approved Visual Moodboard",
            acceptance_criteria="Client confirms one clear visual direction before vector concept drafting begins",
            status="Confirmed"
        ),
        RequirementMapping(
            jd_requirement="Logo design & visual brand identity creation",
            proposed_solution="Develop 3 distinct vector logo concepts with real-world mockups (social, print, digital)",
            implementation_phase="Phase 2: Concept Ideation & Vector Drafting",
            deliverable="3 Comprehensive Logo Concept Presentations",
            acceptance_criteria="Concepts demonstrated in monochrome and full-color across realistic mockups",
            status="Confirmed"
        ),
        RequirementMapping(
            jd_requirement="Typography system & color hierarchy documentation",
            proposed_solution="Formulate primary/secondary color schemes (HEX/RGB/CMYK/Pantone) and commercial font pairings",
            implementation_phase="Phase 3: Systematization & Refinement",
            deliverable="Typography & Color Palette Specifications",
            acceptance_criteria="Contrast ratios pass WCAG standards for digital accessibility; print CMYK values validated",
            status="Confirmed"
        ),
        RequirementMapping(
            jd_requirement="Brand guidelines document & final vector asset exports",
            proposed_solution="Compile comprehensive Brand Guidelines PDF and export master vector package (AI, EPS, SVG, PNG)",
            implementation_phase="Phase 4: Brand Book & Master Asset Handover",
            deliverable="Complete Brand Guidelines Book & Master File Package",
            acceptance_criteria="All files cleanly organized in folder hierarchy, high-res 300 DPI, full commercial copyright transferred",
            status="Confirmed"
        ),
    ]

    mermaid = (
        "graph TD\n"
        "  A[Client Creative Brief & Discovery] --> B[Visual Moodboards & Competitor Analysis]\n"
        "  B --> C{Moodboard Sign-Off}\n"
        "  C -->|Approved| D[Initial Vector Logo Concepts & Mockups]\n"
        "  C -->|Refinement| B\n"
        "  D --> E{Client Concept Selection}\n"
        "  E -->|Selected| F[Typography & Color Palette Finalization]\n"
        "  F --> G[Brand Guidelines Compilation & Collateral Templates]\n"
        "  G --> H{Final Proofing & Quality Gate}\n"
        "  H -->|Approved| I[Full Master Vector Asset Package Delivered]\n"
    )

    tech_arch = TechnicalArchitecture(
        overview="Brand Identity Architecture and Design System Framework ensuring consistent visual expression across all digital and print touchpoints.",
        pattern_type="Visual Identity Design Framework",
        mermaid_syntax=mermaid,
        mermaid_diagram=mermaid,
        data_flow_description="Creative brief informs visual moodboards, directing vector logo concepts into standardized color/typography brand guidelines.",
        system_boundaries="Full commercial copyright and source vector intellectual property are transferred unconditionally to client upon final milestone.",
        external_dependencies=["Client brief and brand preferences", "Commercial font licensing or open-source Google Fonts selection"],
        assumptions=["Client will provide consolidated feedback within 48-72 hours per milestone to maintain design momentum."],
        security_controls="All unpublished design concepts, trademark candidates, and brand strategy materials remain strictly confidential under NDA.",
        layers=[
            ArchitectureLayer("Discovery & Strategy Layer", "Brand positioning analysis, competitor benchmarking, and aesthetic moodboards", ["Figma", "Milanote"], ["Brand Strategy"]),
            ArchitectureLayer("Vector Concept Layer", "Precision vector geometry, logomark drafting, and icon design", ["Adobe Illustrator", "Figma"], ["Vector Artistry"]),
            ArchitectureLayer("Color & Typography Layer", "Color calibration (Pantone/CMYK/RGB/HEX) and typographical hierarchy systems", ["Adobe InDesign", "Illustrator"], ["Design Systems"]),
            ArchitectureLayer("Asset Delivery & Collateral Layer", "Export automation, social template creation, and Brand Guidelines document", ["Adobe Acrobat", "Canva Pro", "Photoshop"], ["Production"]),
        ]
    )

    nodes = [
        WorkflowNode("gd_1", "Creative Discovery & Visual Moodboard", "phase", "Phase 1: Discovery", "Define visual themes, competitor differentiation, and moodboard directions.", ["Conduct brand questionnaire", "Curate visual moodboards"], ["Client Brief"], ["Approved Visual Moodboard"], ["Figma"], [], "Aesthetic direction confirmed", "3-4 Days"),
        WorkflowNode("gd_2", "Are Logo Concepts Approved?", "decision", "Phase 2: Concepting", "Present 3 distinct logo directions with contextual mockups.", ["Draft vector concepts", "Apply to mockups"], ["Visual Direction"], ["3 Logo Concept Decks"], ["Illustrator"], ["gd_1"], "One primary concept selected", "4-6 Days"),
        WorkflowNode("gd_3", "Design Refinement & Systematization", "task", "Phase 3: Refinement", "Refine selected concept, establish typography hierarchy and color standards.", ["Fine-tune vector paths", "Formulate color codes"], ["Selected Concept"], ["Final Vector Identity Suite"], ["Illustrator"], ["gd_2"], "All geometric paths clean", "3-4 Days"),
        WorkflowNode("gd_4", "Brand Guidelines Compilation", "task", "Phase 4: Brand Book", "Document logo clear space, unacceptable usage, fonts, and collateral templates.", ["Write brand rules", "Design brand book"], ["Final Identity"], ["Complete Brand Guidelines PDF"], ["InDesign"], ["gd_3"], "Comprehensive 15+ page book", "3-4 Days"),
        WorkflowNode("gd_5", "Master Asset Export & IP Handover", "deliverable", "Phase 5: Delivery", "Export AI, EPS, SVG, PDF, transparent PNGs and transfer copyright.", ["Export file formats", "Organize drive folder"], ["Brand Book & Vectors"], ["Master Asset Package & Release"], ["Google Drive"], ["gd_4"], "Full package delivered", "1 Day"),
    ]

    edges = [
        WorkflowEdge("gd_1", "gd_2", "Direction Approved"),
        WorkflowEdge("gd_2", "gd_3", "Concept Selected", "Yes"),
        WorkflowEdge("gd_2", "gd_1", "Explore New Visual Angle", "No"),
        WorkflowEdge("gd_3", "gd_4", "Identity System Finalized"),
        WorkflowEdge("gd_4", "gd_5", "Guidelines Approved -> Final Handover"),
    ]

    exec_plan = [
        ExecutionPhase("Phase 1: Creative Discovery & Moodboards", "gd_p1", "Clarify brand values, target audience perception, and visual inspiration.", ["Review creative brief", "Research competitor landscape", "Create 2 contrasting visual moodboards"], "Collaborative discovery", ["Figma", "Milanote"], "Client brief & preferences", "Kickoff", ["Approved Visual Moodboard"], "Client sign-off on visual direction", "Ambiguous aesthetic goals", "3-4 Days"),
        ExecutionPhase("Phase 2: Concept Ideation & Vector Drafting", "gd_p2", "Develop 3 unique vector logo directions with real-world application mockups.", ["Sketch concept thumbnails", "Draft vector geometry in Illustrator", "Build real-world mockups (business card, web, packaging)"], "Vector craftsmanship", ["Adobe Illustrator", "Photoshop"], "Approved Moodboard", "Phase 1", ["3 Logo Concept Presentations"], "Selection of single winning direction", "Multiple revision requests", "5-7 Days"),
        ExecutionPhase("Phase 3: Systematization & Collateral Templates", "gd_p3", "Finalize primary/secondary logos, color palettes, and social media templates.", ["Calibrate color codes (HEX, RGB, CMYK, Pantone)", "Select and license typography pairings", "Design 6 reusable social media templates in Canva/Figma"], "Design system methodology", ["Adobe Illustrator", "Canva Pro"], "Selected Concept", "Phase 2", ["Color & Typography Specs, Social Templates"], "All collateral templates approved", "Color reproduction differences", "4-5 Days"),
        ExecutionPhase("Phase 4: Brand Guidelines & Asset Handover", "gd_p4", "Compile the comprehensive Brand Guidelines document and export master vector package.", ["Design multi-page Brand Book", "Export master vector package (.AI, .EPS, .SVG, .PNG)", "Organize Google Drive file hierarchy"], "Publication & delivery", ["Adobe InDesign", "Acrobat"], "Final Identity Suite", "Phase 3", ["Master Brand Guidelines & Vector Package"], "Client approval and copyright release", "File format confusion", "2-3 Days"),
    ]

    milestones = [
        MilestoneItem("Milestone 1: Creative Discovery & Visual Moodboard", ["Brand positioning audit", "2 distinct visual moodboards", "Aesthetic direction sign-off"], "4-5 Days", "Kickoff", "Approved Moodboard & Creative Direction", True),
        MilestoneItem("Milestone 2: Logo Concept Presentation & Selection", ["3 complete vector logo concept decks", "Real-world mockup demonstrations", "Client feedback and single concept selection"], "1-1.5 Weeks", "Milestone 1", "3 Concept Decks and Winner Selection", True),
        MilestoneItem("Milestone 3: Complete Brand Guidelines & Master Asset Suite", ["Typography & color system specifications", "Full Brand Guidelines PDF", "Master vector file package (AI, EPS, SVG, PNG)"], "1 Week", "Milestone 2", "Brand Guidelines Book and Master Assets", True),
    ]

    return CompleteProposalData(
        job_title=job_title or "Brand Identity & Graphic Design",
        job_description=job_description,
        client_name=client_name,
        client_company=client_company,
        freelancer_name=freelancer_name,
        freelancer_title=freelancer_title or "Senior Brand Identity & Graphic Designer",
        freelancer_skills=freelancer_skills or "Graphic Design, Brand Identity, Logo Design, Typography, Adobe Illustrator, Photoshop, Figma",
        portfolio_url=portfolio_url,
        project_budget=project_budget,
        expected_timeline=expected_timeline or "3-4 Weeks Phased Delivery",
        custom_instructions=custom_instructions,
        executive_summary=executive_summary,
        understanding_of_requirements=understanding,
        client_business_objective=f"Develop an iconic, commercially versatile brand identity for '{job_title or 'the project'}' that builds immediate credibility and differentiates your offering in the market.",
        main_technical_problem="The design challenge is formulating a logo and visual language that is simultaneously distinctive, scalable down to a 16px favicon, and reproducible across both RGB screens and 4-color offset printing.",
        proposed_solution="A rigorous 4-phase design methodology encompassing strategic moodboards, geometric vector drafting, accessible typography/color systematization, and master asset packaging.",
        requirements_matrix=matrix,
        technical_architecture=tech_arch,
        workflow_nodes=nodes,
        workflow_edges=edges,
        execution_phases=exec_plan,
        milestones=milestones,
        testing_qa_strategy=(
            "Our design proofing protocol includes: (1) vector node audit in Adobe Illustrator ensuring zero overlapping anchor points or open paths; "
            "(2) scalability stress-testing from 16x16px icon size to billboard dimensions; (3) WCAG AA color contrast verification for digital accessibility; "
            "and (4) print color separation validation checking CMYK rich black and Pantone spot color assignments."
        ),
        deployment_handover_strategy=(
            "Final deliverables are organized in an intuitive folder structure: Vector Masters (.AI, .EPS, .SVG), Print-Ready PDFs (CMYK 300 DPI), "
            "Web Graphics (.PNG transparent, .JPG, .WebP), Reusable Canva/Figma Templates, the comprehensive Brand Guidelines PDF, and full legal copyright assignment."
        ),
        risks_and_mitigations=[
            "Subjective Visual Feedback: We use structured moodboards in Phase 1 to objectively anchor aesthetic expectations before drafting logos.",
            "Color Shift Across Displays: We provide calibrated HEX codes for sRGB web use alongside exact Pantone spot colors for commercial print consistency.",
            "Font Licensing Constraints: We prioritize open-source Google Fonts or clearly document commercial desktop/web licensing requirements."
        ],
        assumptions=[
            "Client will provide existing company background, core mission statement, and any non-negotiable visual requirements during kickoff.",
            "Up to two iterative revision rounds are included for the selected logo concept before finalizing the brand book."
        ],
        clarification_questions=[
            "Do you have existing brand assets or moodboards that reflect your preferred aesthetic direction?",
            "What are the primary media formats you will be outputting to (e.g., digital web/social vs. commercial packaging/apparel print)?"
        ],
        cover_letter=cover_letter,
        metadata={
            "archetype": "graphic_design",
            "is_software_engineering": False,
            "category_display": "Graphic Design & Brand Identity",
            "profession": "Senior Brand Identity & Graphic Designer",
            "generator": "domain_synthesizer"
        }
    )


# =========================================================================
# 3. SEO & ORGANIC GROWTH SYNTHESIZER
# =========================================================================

def synthesize_seo_proposal(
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
    analysis: Optional[UniversalJobAnalysis] = None,
) -> CompleteProposalData:
    """High-converting proposal for Technical SEO, Keyword Research, and Organic Search Growth."""
    salutation = f"Hi {client_name}," if client_name else "Hello,"
    company_mention = f" for {client_company}" if client_company else ""

    cover_letter = (
        f"{salutation}\n\n"
        f"Your project{company_mention} calls for a data-driven SEO strategy that diagnoses underlying technical crawling bottlenecks, "
        f"identifies high-intent commercial keyword opportunities, and executes on-page optimization to capture sustainable organic rankings. "
        f"Rather than relying on outdated keyword stuffing or risky shortcuts, I implement modern white-hat search architecture aligned with "
        f"Google's Helpful Content Guidelines, Search Quality Rater standards, and Core Web Vitals performance benchmarks.\n\n"
        f"My proposed approach begins with a comprehensive technical crawl audit (Screaming Frog / Google Search Console) to resolve indexation, "
        f"schema markup, and duplicate content issues. In parallel, I map high-intent keyword clusters based on search volume and ranking difficulty, "
        f"optimizing page title tags, meta descriptions, header structures, and internal linking to drive qualified organic traffic.\n\n"
        f"I have prepared an end-to-end SEO execution plan below covering the technical audit framework, milestone schedule, keyword matrix, and reporting dashboard.\n\n"
        f"One quick question to get started: Do you currently have Google Search Console and Google Analytics 4 configured on the domain, or will auditing your analytics tracking be part of Milestone 1?\n\n"
        f"{_format_sign_off(freelancer_name, freelancer_title, 'SEO Strategist & Technical Optimization Specialist')}"
    )

    executive_summary = (
        f"This proposal delivers a data-driven Search Engine Optimization (SEO) blueprint for '{job_title or 'SEO Optimization Project'}'. "
        "Organic search visibility depends on technical crawlability, content relevance, and domain authority. This engagement operates on four "
        "disciplined pillars: (1) Exhaustive Technical Site Audit resolving crawl errors, canonical loops, and Core Web Vitals issues; (2) Commercial-Intent "
        "Keyword Research mapping search queries to corresponding landing pages; (3) On-Page Content & Schema Optimization establishing semantic topical authority; "
        "and (4) Transparent Rank Tracking and Performance Reporting using Google Search Console and GA4 metrics."
    )

    understanding = (
        "Based on your job description, the primary objectives include:\n"
        "1. **Full Technical SEO Audit:** Identifying 404 errors, redirect chains, crawl budget waste, and mobile Core Web Vitals issues.\n"
        "2. **Keyword Opportunity Matrix:** Uncovering high-intent, low-to-medium difficulty keywords with clear buyer intent.\n"
        "3. **On-Page Implementation:** Optimizing title tags, meta descriptions, H1/H2 header hierarchies, and internal linking architecture.\n"
        "4. **Structured Data Markup:** Deploying JSON-LD schema (Organization, Article, FAQ, LocalBusiness) to capture rich snippets.\n"
        "5. **Performance Tracking & Reporting:** Establishing benchmark KPIs and delivering monthly organic traffic and ranking reports."
    )

    matrix = [
        RequirementMapping(
            jd_requirement="Comprehensive technical SEO & crawl audit",
            proposed_solution="Perform deep site crawl using Screaming Frog and audit Google Search Console indexation coverage",
            implementation_phase="Phase 1: Technical Crawl Audit & Diagnostics",
            deliverable="Technical SEO Audit Report with Prioritized Action Plan",
            acceptance_criteria="All critical crawl errors, canonical duplicates, and broken redirects cataloged with remediation steps",
            status="Confirmed"
        ),
        RequirementMapping(
            jd_requirement="High-intent keyword research & competitor gap analysis",
            proposed_solution="Analyze search intent, search volume, and keyword difficulty across top 3 competitors via Ahrefs / Semrush",
            implementation_phase="Phase 2: Keyword Strategy & Content Mapping",
            deliverable="Keyword Intent Matrix & Landing Page Mapping Sheet",
            acceptance_criteria="Matrix identifies 30+ validated target keywords organized by search intent and target URL",
            status="Confirmed"
        ),
        RequirementMapping(
            jd_requirement="On-page optimization & semantic schema markup",
            proposed_solution="Optimize meta tags, header hierarchy, alt text, and deploy custom JSON-LD schema markup",
            implementation_phase="Phase 3: On-Page Optimization & Schema Deployment",
            deliverable="On-Page Implementation Sheets & Validated JSON-LD Code",
            acceptance_criteria="Schema passes Google Rich Results Test without warnings; all target URLs fully optimized",
            status="Confirmed"
        ),
        RequirementMapping(
            jd_requirement="Monthly ranking tracking & organic performance reporting",
            proposed_solution="Configure Google Search Console keyword tracking and custom GA4 organic traffic dashboard",
            implementation_phase="Phase 4: Rank Tracking & Monthly Reporting",
            deliverable="GA4 / GSC Performance Dashboard & Monthly Report",
            acceptance_criteria="Transparent reporting dashboard delivered with verified keyword ranking baselines",
            status="Confirmed"
        ),
    ]

    mermaid = (
        "graph TD\n"
        "  A[Target Domain Crawl & GSC Audit] --> B[Technical Error Identification & Remediation]\n"
        "  B --> C[Keyword Intent Research & Competitor Gap Analysis]\n"
        "  C --> D{Keyword Strategy Review}\n"
        "  D -->|Approved| E[On-Page Content & Meta Tag Optimization]\n"
        "  D -->|Refine Focus| C\n"
        "  E --> F[Internal Linking & JSON-LD Schema Deployment]\n"
        "  F --> G[Google Search Console Re-Indexing Submission]\n"
        "  G --> H[Rank Tracking & Monthly Performance Dashboard]\n"
    )

    tech_arch = TechnicalArchitecture(
        overview="Search Engine Architecture and Organic Discovery Framework built for indexing efficiency, semantic relevance, and ranking growth.",
        pattern_type="Search Optimization Architecture",
        mermaid_syntax=mermaid,
        mermaid_diagram=mermaid,
        data_flow_description="Technical site audits identify crawl hurdles, leading to keyword-targeted on-page optimization, validated schema, and ranking gains.",
        system_boundaries="All optimizations follow 100% white-hat Google Webmaster guidelines with zero automated PBNs or manipulative link tactics.",
        external_dependencies=["Access to Google Search Console and Google Analytics 4", "CMS admin access for meta tag implementation"],
        assumptions=["Client CMS allows customization of title tags, meta descriptions, and header elements."],
        security_controls="All website access credentials managed securely; zero sharing of proprietary analytics or commercial data.",
        layers=[
            ArchitectureLayer("Technical Infrastructure Layer", "Crawlability, indexability, site speed, and Core Web Vitals optimization", ["Screaming Frog", "PageSpeed Insights"], ["Technical SEO"]),
            ArchitectureLayer("Semantic Keyword Layer", "Search intent classification, keyword volume clustering, and competitor gap research", ["Ahrefs", "Semrush"], ["Keyword Intelligence"]),
            ArchitectureLayer("On-Page Optimization Layer", "Title tags, meta descriptions, semantic header hierarchies, and JSON-LD structured data", ["Google Rich Results", "Schema.org"], ["On-Page SEO"]),
            ArchitectureLayer("Measurement & Reporting Layer", "SERP ranking tracking, organic click monitoring, and conversion attribution", ["Google Search Console", "Google Analytics 4"], ["Analytics"]),
        ]
    )

    nodes = [
        WorkflowNode("seo_1", "Technical Crawl Audit & Diagnostics", "phase", "Phase 1: Audit", "Crawl all domain URLs and identify indexation, 404, and redirect bottlenecks.", ["Run Screaming Frog crawl", "Analyze GSC coverage"], ["Domain URL"], ["Technical Audit Report"], ["Screaming Frog"], [], "Crawl errors identified", "3-4 Days"),
        WorkflowNode("seo_2", "Are Target Keywords Approved?", "decision", "Phase 2: Keywords", "Review high-intent keyword targets and target URL mapping with client.", ["Research keyword search volume", "Map to URLs"], ["Audit Data"], ["Keyword Mapping Matrix"], ["Ahrefs"], ["seo_1"], "Target keyword set confirmed", "3-4 Days"),
        WorkflowNode("seo_3", "On-Page Meta & Schema Optimization", "task", "Phase 3: Optimization", "Deploy optimized title tags, meta descriptions, headers, and JSON-LD schema.", ["Write meta tags", "Implement JSON-LD"], ["Keyword Matrix"], ["Optimized Pages & Schema"], ["GSC", "CMS"], ["seo_2"], "Schema passes Google Rich Results", "5-7 Days"),
        WorkflowNode("seo_4", "Internal Linking & Crawl Budget Tune-up", "task", "Phase 4: Architecture", "Build contextual internal links and submit updated sitemap for re-crawling.", ["Audit link equity", "Submit sitemap"], ["Optimized Pages"], ["Updated XML Sitemap"], ["GSC"], ["seo_3"], "Sitemap indexation confirmed", "2-3 Days"),
        WorkflowNode("seo_5", "Performance Dashboard & Monthly Report", "deliverable", "Phase 5: Reporting", "Deliver custom GA4 tracking dashboard, ranking baseline, and growth runbook.", ["Configure dashboard", "Draft report"], ["All SEO assets"], ["Monthly SEO Dashboard & Runbook"], ["GA4"], ["seo_4"], "Dashboard operational", "1-2 Days"),
    ]

    edges = [
        WorkflowEdge("seo_1", "seo_2", "Audit Complete"),
        WorkflowEdge("seo_2", "seo_3", "Keywords Approved", "Yes"),
        WorkflowEdge("seo_2", "seo_1", "Adjust Keyword Themes", "No"),
        WorkflowEdge("seo_3", "seo_4", "On-Page Implemented"),
        WorkflowEdge("seo_4", "seo_5", "Re-Indexing Complete -> Handover"),
    ]

    exec_plan = [
        ExecutionPhase("Phase 1: Technical SEO Audit & Crawl Diagnostics", "seo_p1", "Diagnose indexation roadblocks, status code errors, and Core Web Vitals metrics.", ["Execute deep crawl via Screaming Frog", "Audit canonical tags, robots.txt, and XML sitemaps", "Analyze Mobile Usability and PageSpeed scores"], "Technical diagnostics", ["Screaming Frog", "GSC"], "Domain access", "Kickoff", ["Comprehensive Technical SEO Audit Report"], "All critical crawl hurdles cataloged", "CMS access limitations", "3-4 Days"),
        ExecutionPhase("Phase 2: Keyword Research & Competitive Content Mapping", "seo_p2", "Identify commercially valuable search terms and map them to designated site pages.", ["Research search volumes and keyword difficulty", "Perform competitor keyword gap analysis", "Map keywords to specific landing URLs"], "Search intent analysis", ["Ahrefs", "Semrush"], "Audit Report", "Phase 1", ["Keyword Intent Matrix & Mapping Sheet"], "Client approval of target keyword clusters", "Broad keyword focus", "4-5 Days"),
        ExecutionPhase("Phase 3: On-Page Optimization & Structured Data Markup", "seo_p3", "Implement compelling meta tags, header hierarchies, and JSON-LD rich snippet schema.", ["Craft CTR-optimized title tags and meta descriptions", "Refactor H1, H2, and H3 header hierarchy", "Deploy and test JSON-LD structured data"], "On-page implementation", ["Google Rich Results", "CMS Admin"], "Keyword Matrix", "Phase 2", ["Live On-Page Optimizations & Schema"], "Validation in Google Rich Results Test", "CMS layout constraints", "5-7 Days"),
        ExecutionPhase("Phase 4: Rank Tracking, Indexing & Monthly Dashboard", "seo_p4", "Submit updated sitemaps, establish rank tracking, and deliver monthly KPI dashboard.", ["Submit URLs via Google Search Console", "Set up rank tracking for target keyword clusters", "Configure custom GA4 traffic dashboard"], "Analytics & reporting", ["Google Search Console", "GA4"], "Live Optimizations", "Phase 3", ["Live Dashboard & Monthly SEO Report"], "Accurate reporting operational", "Delayed Google re-indexing", "2-3 Days"),
    ]

    milestones = [
        MilestoneItem("Milestone 1: Technical SEO Audit & Issue Remediation Plan", ["Complete domain crawl", "Indexation and canonical audit", "Prioritized technical action checklist"], "4-5 Days", "Kickoff", "Technical SEO Audit Report & Fix Checklist", True),
        MilestoneItem("Milestone 2: Keyword Strategy & On-Page Implementation Plan", ["Competitor keyword gap analysis", "Validated 30+ keyword intent matrix", "Complete meta tag copy & schema code"], "1-1.5 Weeks", "Milestone 1", "Keyword Matrix & On-Page Implementation Document", True),
        MilestoneItem("Milestone 3: Execution Sign-Off & Performance Dashboard", ["Live CMS implementation verification", "Google Search Console sitemap submission", "GA4 / GSC Performance Tracking Dashboard"], "1 Week", "Milestone 2", "Live Reporting Dashboard & Handover Guide", True),
    ]

    return CompleteProposalData(
        job_title=job_title or "Technical SEO & Search Optimization",
        job_description=job_description,
        client_name=client_name,
        client_company=client_company,
        freelancer_name=freelancer_name,
        freelancer_title=freelancer_title or "SEO Strategist & Technical Optimization Specialist",
        freelancer_skills=freelancer_skills or "Technical SEO, Keyword Research, On-Page Optimization, Google Search Console, Ahrefs, Semrush, GA4",
        portfolio_url=portfolio_url,
        project_budget=project_budget,
        expected_timeline=expected_timeline or "3-4 Weeks Phased Delivery",
        custom_instructions=custom_instructions,
        executive_summary=executive_summary,
        understanding_of_requirements=understanding,
        client_business_objective=f"Maximize organic search traffic, keyword rankings, and qualified inbound leads for '{job_title or 'the client website'}' through structured technical and on-page optimization.",
        main_technical_problem="The core challenge is resolving technical crawl inefficiencies and thin metadata that prevent search engine bots from properly indexing and ranking your high-value landing pages.",
        proposed_solution="A rigorous 4-phase search optimization protocol covering deep crawl audits, commercial keyword clustering, rich snippet schema deployment, and ongoing analytics tracking.",
        requirements_matrix=matrix,
        technical_architecture=tech_arch,
        workflow_nodes=nodes,
        workflow_edges=edges,
        execution_phases=exec_plan,
        milestones=milestones,
        testing_qa_strategy=(
            "Our SEO quality assurance protocol includes: (1) Screaming Frog post-implementation re-crawl confirming zero broken links or canonical loops; "
            "(2) Google Rich Results Test verification ensuring JSON-LD structured data contains zero syntax errors; (3) mobile-friendly rendering checks; "
            "and (4) Google Search Console URL Inspection testing to verify successful live page indexing."
        ),
        deployment_handover_strategy=(
            "Final deliverables include: The Complete Technical SEO Audit Report, Keyword Intent & URL Mapping Matrix, On-Page Optimization Code Sheet, "
            "Google Search Console Verification Runbook, and a customized Google Analytics 4 Organic Traffic Dashboard with structured post-launch handover support."
        ),
        risks_and_mitigations=[
            "Search Engine Algorithm Updates: We adhere strictly to Google's Helpful Content and Quality Guidelines to insulate rankings against core updates.",
            "Indexation Latency: We expedite page discovery through XML sitemap submission and direct Google Search Console URL inspection requests.",
            "Competitor Volatility: We focus on high-intent long-tail keywords that provide resilient, defensible search traffic."
        ],
        assumptions=[
            "Client will grant Viewer or Admin access to Google Search Console and Google Analytics 4 at project start.",
            "Client CMS permits editing of page titles, meta descriptions, image alt tags, and header tags."
        ],
        clarification_questions=[
            "Do you currently have active access to Google Search Console and Google Analytics 4 for this domain?",
            "Are there specific competitor domains or geographic target markets you want prioritized during the analysis?"
        ],
        cover_letter=cover_letter,
        metadata={
            "archetype": "seo_marketing",
            "is_software_engineering": False,
            "category_display": "SEO & Digital Marketing",
            "profession": "SEO Strategist & Technical Optimization Specialist",
            "generator": "domain_synthesizer"
        }
    )


# =========================================================================
# 4. VIDEO EDITING & POST-PRODUCTION SYNTHESIZER
# =========================================================================

def synthesize_video_editing_proposal(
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
    analysis: Optional[UniversalJobAnalysis] = None,
) -> CompleteProposalData:
    """Specialized proposal for Video Editing, Color Grading, and Post-Production."""
    salutation = f"Hi {client_name}," if client_name else "Hello,"
    company_mention = f" for {client_company}" if client_company else ""

    cover_letter = (
        f"{salutation}\n\n"
        f"Your project{company_mention} requires professional video editing that elevates raw footage into polished, dynamic content "
        f"with compelling pacing, clean audio mixing, color correction, and engaging visual graphics. "
        f"Rather than basic jump cuts, I craft seamless edits in Adobe Premiere Pro and DaVinci Resolve that sustain viewer retention, "
        f"emphasize your key messaging, and meet the highest broadcast and digital delivery standards.\n\n"
        f"My post-production pipeline begins with footage ingestion, media organization, and a narrative rough cut for story flow approval. "
        f"Once the cut is locked, I handle fine color grading, audio leveling (dialogue de-noising and music ducking), motion typography, "
        f"and export master deliverables in your required aspect ratios (16:9 widescreen or 9:16 vertical).\n\n"
        f"I have prepared an end-to-end post-production proposal below detailing the editing workflow, milestone review gates, and deliverable specifications.\n\n"
        f"One quick question to get started: How will raw footage be transferred (e.g., Google Drive, Dropbox, Frame.io), and what is the typical raw runtime per video?\n\n"
        f"{_format_sign_off(freelancer_name, freelancer_title, 'Video Editor & Post-Production Specialist')}"
    )

    executive_summary = (
        f"This proposal presents a professional Post-Production and Video Editing blueprint for '{job_title or 'Video Editing Project'}'. "
        "High-performing video requires disciplined editing: tight narrative pacing that eliminates dead air, color grading that creates a cohesive aesthetic, "
        "crystal-clear audio engineering, and dynamic graphics that reinforce core concepts. The project follows an industry-standard 4-phase "
        "workflow: (1) Ingestion, B-Roll Sorting & Story Assembly; (2) Rough Cut Review & Narrative Pacing; (3) Color Grading, Sound Design & Motion Graphics; "
        "and (4) Final Master Export, Quality Review & Archive Handover."
    )

    understanding = (
        "Based on your project description, the key deliverables and post-production requirements are:\n"
        "1. **Footage Organization & Rough Cut:** Ingesting raw footage, selecting the best takes, and assembling a compelling story cut.\n"
        "2. **Pacing & Trimming:** Cutting dead air, filler words, and awkward pauses to keep video dynamic and engaging.\n"
        "3. **Color Correction & Grading:** Balancing skin tones, matching multi-cam shots, and applying an intentional color grade.\n"
        "4. **Audio Engineering:** De-noising dialogue, leveling voices, and dynamically ducking licensed background music.\n"
        "5. **Motion Graphics & Subtitles:** Custom lower-thirds, animated icons, callouts, and accurate open/closed captions.\n"
        "6. **Multi-Format Export:** High-bitrate 1080p/4K master files formatted for YouTube, social media, or web."
    )

    matrix = [
        RequirementMapping(
            jd_requirement="Raw footage sorting, assembly, and narrative pacing",
            proposed_solution="Ingest, organize, and edit narrative rough cut with tight pacing and B-roll placement",
            implementation_phase="Phase 1: Ingestion & Assembly Rough Cut",
            deliverable="Assembly Rough Cut for Pacing & Story Approval",
            acceptance_criteria="Story flow approved by client prior to color grading and sound design",
            status="Confirmed"
        ),
        RequirementMapping(
            jd_requirement="Color correction & camera grading",
            proposed_solution="Balance exposure, correct skin tones, and grade shots cohesively in DaVinci Resolve / Lumetri",
            implementation_phase="Phase 2: Fine Editing & Color Grading",
            deliverable="Color-Graded Fine Cut with Matched Cameras",
            acceptance_criteria="Consistent skin tones across scenes; zero clipping in highlights or crushed blacks",
            status="Confirmed"
        ),
        RequirementMapping(
            jd_requirement="Sound design, dialogue cleaning, and music mixing",
            proposed_solution="Clean background noise, level vocal dialogue, and mix background music with ducking",
            implementation_phase="Phase 3: Sound Design & Motion Typography",
            deliverable="Master Audio Mix & Motion Graphics Overlays",
            acceptance_criteria="Dialogue crystal clear at -6 dB; music ducked smoothly under speech; zero audio distortion",
            status="Confirmed"
        ),
        RequirementMapping(
            jd_requirement="Final high-resolution exports and multi-format delivery",
            proposed_solution="Render master MP4/ProRes files in required aspect ratios with organized project archive",
            implementation_phase="Phase 4: Final Master Export & Handover",
            deliverable="High-Resolution Master Video Files & Project Archive",
            acceptance_criteria="All files pass quality control for video bitrate, audio sync, and correct aspect ratios",
            status="Confirmed"
        ),
    ]

    mermaid = (
        "graph TD\n"
        "  A[Raw Media Ingestion & Project Organization] --> B[A-Roll Assembly & Story Cutting]\n"
        "  B --> C{Rough Cut Review Gate}\n"
        "  C -->|Approved| D[B-Roll Integration, Motion Graphics & Titles]\n"
        "  C -->|Pacing Edits| B\n"
        "  D --> E[Color Grading & Audio Mixing / Mastering]\n"
        "  E --> F{Final Quality Review}\n"
        "  F -->|Approved| G[Full Resolution Master Exports Delivered]\n"
        "  F -->|Minor Revisions| E\n"
    )

    tech_arch = TechnicalArchitecture(
        overview="Post-Production Pipeline and Media Asset Architecture for high-fidelity video editing.",
        pattern_type="Post-Production Workflow",
        mermaid_syntax=mermaid,
        mermaid_diagram=mermaid,
        data_flow_description="Raw footage is organized, edited into rough cuts, refined through color and audio grading, and rendered into final video masters.",
        system_boundaries="All master video renders and project sequences are the exclusive property of the client upon final milestone.",
        external_dependencies=["Raw footage delivery from client", "Commercially licensed audio tracks and graphic assets"],
        assumptions=["Raw footage is delivered with clean audio and adequate resolution for the target output format."],
        security_controls="All unreleased footage, b-roll, and client proprietary content stored on encrypted local storage under NDA.",
        layers=[
            ArchitectureLayer("Media Ingestion Layer", "Raw footage transcoding, audio syncing, and asset bin organization", ["Premiere Pro", "Frame.io"], ["Media Management"]),
            ArchitectureLayer("Editorial Assembly Layer", "Pacing, narrative assembly, B-roll integration, and cut trimming", ["Adobe Premiere Pro", "DaVinci Resolve"], ["Video Editing"]),
            ArchitectureLayer("Finishing & Polish Layer", "Color grading, dialogue de-noising, dynamic music ducking, and motion graphics", ["DaVinci Resolve", "After Effects"], ["Post-Production"]),
            ArchitectureLayer("Master Delivery Layer", "High-bitrate H.264/ProRes rendering, subtitle burning, and cloud delivery", ["Adobe Media Encoder"], ["Mastering"]),
        ]
    )

    nodes = [
        WorkflowNode("ve_1", "Media Ingestion & Assembly Rough Cut", "phase", "Phase 1: Ingestion", "Ingest raw media, sync multi-cam/audio, and assemble the primary story cut.", ["Ingest media", "Assemble rough cut"], ["Raw Media"], ["Story Rough Cut"], ["Premiere Pro"], [], "Story narrative established", "2-3 Days"),
        WorkflowNode("ve_2", "Is Story & Pacing Approved?", "decision", "Phase 2: Review", "Client reviews rough cut for story flow, dialogue retention, and pacing.", ["Review rough cut", "Collect feedback"], ["Rough Cut"], ["Approved Cut Lock"], ["Frame.io"], ["ve_1"], "Pacing and cut locked", "1-2 Days"),
        WorkflowNode("ve_3", "B-Roll, Motion Graphics & Subtitles", "task", "Phase 3: Graphics", "Add relevant B-roll clips, animated lower thirds, callouts, and captions.", ["Add B-roll", "Animate titles"], ["Locked Cut"], ["Polished Cut"], ["After Effects"], ["ve_2"], "All visual graphics integrated", "3-4 Days"),
        WorkflowNode("ve_4", "Color Grading & Audio Mastering", "task", "Phase 4: Finishing", "Grade shot colors, remove background hiss, and level audio dynamically.", ["Grade colors", "Mix audio"], ["Polished Cut"], ["Graded Master Cut"], ["DaVinci Resolve"], ["ve_3"], "Color and audio balanced", "2-3 Days"),
        WorkflowNode("ve_5", "Final Master Render & Handover", "deliverable", "Phase 5: Delivery", "Export high-resolution master MP4/ProRes files and archive project assets.", ["Render masters", "Upload to Drive"], ["Graded Cut"], ["Master Video Files"], ["Media Encoder"], ["ve_4"], "All exports verified", "1 Day"),
    ]

    edges = [
        WorkflowEdge("ve_1", "ve_2", "Rough Cut Assembled"),
        WorkflowEdge("ve_2", "ve_3", "Cut Locked", "Yes"),
        WorkflowEdge("ve_2", "ve_1", "Adjust Pacing / Narrative", "No"),
        WorkflowEdge("ve_3", "ve_4", "Graphics Integrated"),
        WorkflowEdge("ve_4", "ve_5", "Finishing Complete -> Master Delivery"),
    ]

    exec_plan = [
        ExecutionPhase("Phase 1: Media Ingestion & Narrative Assembly", "ve_p1", "Organize all footage, synchronize audio, and assemble the initial rough cut.", ["Ingest and label raw footage", "Sync multi-cam tracks and external audio", "Assemble narrative A-roll rough cut"], "Story-first assembly", ["Premiere Pro", "DaVinci"], "Raw footage & brief", "Kickoff", ["Narrative Rough Cut"], "Story flow and structure approved", "Missing footage / audio drift", "2-3 Days"),
        ExecutionPhase("Phase 2: Visual Enhancement & Motion Graphics", "ve_p2", "Integrate relevant B-roll, motion graphic callouts, lower thirds, and animated subtitles.", ["Select and position dynamic B-roll", "Design on-brand motion graphics and titles", "Add animated captions with subtitle safe margins"], "Dynamic visual pacing", ["After Effects", "Premiere"], "Approved Rough Cut", "Phase 1", ["Enhanced Visual Cut"], "All visual elements placed and approved", "Client brand asset delays", "3-4 Days"),
        ExecutionPhase("Phase 3: Color Grading & Audio Engineering", "ve_p3", "Execute professional color correction, shot matching, dialogue cleaning, and music ducking.", ["Balance camera exposure and match skin tones", "Apply cohesive cinematic or clean commercial grade", "De-noise dialogue and mix audio (-14 LUFS)"], "Audio-visual finishing", ["DaVinci Resolve", "Audition"], "Enhanced Cut", "Phase 2", ["Graded & Mastered Cut"], "Color and audio meet broadcast standards", "Severely degraded audio", "2-3 Days"),
        ExecutionPhase("Phase 4: Master Exports & Client Handover", "ve_p4", "Render high-bitrate video masters in designated formats and organize cloud archives.", ["Export full-resolution MP4/ProRes masters", "Quality check compression and audio sync", "Upload to client cloud storage with project archive"], "Delivery & archival", ["Adobe Media Encoder", "Google Drive"], "Master Cut", "Phase 3", ["Master Video Package & Project Archive"], "Final client verification and sign-off", "Upload/bandwidth latency", "1-2 Days"),
    ]

    milestones = [
        MilestoneItem("Milestone 1: Media Ingestion & Narrative Rough Cut", ["Footage organization and audio sync", "Assembly rough cut with story pacing", "Initial client review round"], "3-4 Days", "Kickoff", "Rough Cut Video for Story Sign-off", True),
        MilestoneItem("Milestone 2: B-Roll, Motion Graphics & Audio-Visual Polish", ["B-roll integration and motion graphics", "Professional color grading and shot matching", "Complete audio mixing and subtitle styling"], "1-1.5 Weeks", "Milestone 1", "Full Polished Cut with Graphics & Color", True),
        MilestoneItem("Milestone 3: Final High-Resolution Masters & Project Handover", ["Client revision adjustments", "Final high-bitrate master renders (MP4 / ProRes)", "Complete project sequence archive transfer"], "3-5 Days", "Milestone 2", "All Final Master Video Files & Cloud Archive", True),
    ]

    return CompleteProposalData(
        job_title=job_title or "Professional Video Editing & Post-Production",
        job_description=job_description,
        client_name=client_name,
        client_company=client_company,
        freelancer_name=freelancer_name,
        freelancer_title=freelancer_title or "Video Editor & Post-Production Specialist",
        freelancer_skills=freelancer_skills or "Video Editing, Color Grading, Audio Mixing, Premiere Pro, DaVinci Resolve, Motion Graphics",
        portfolio_url=portfolio_url,
        project_budget=project_budget,
        expected_timeline=expected_timeline or "2-3 Weeks Phased Delivery",
        custom_instructions=custom_instructions,
        executive_summary=executive_summary,
        understanding_of_requirements=understanding,
        client_business_objective=f"Transform raw video footage into an engaging, high-retention video asset for '{job_title or 'the project'}' that communicates your message clearly and hooks the viewer.",
        main_technical_problem="The primary post-production challenge is pacing the story effectively to prevent viewer drop-off, while balancing multi-camera color inconsistencies and achieving broadcast-clean audio.",
        proposed_solution="An industry-standard post-production workflow utilizing Adobe Premiere Pro and DaVinci Resolve for narrative assembly, motion typography, color grading, and audio mastering.",
        requirements_matrix=matrix,
        technical_architecture=tech_arch,
        workflow_nodes=nodes,
        workflow_edges=edges,
        execution_phases=exec_plan,
        milestones=milestones,
        testing_qa_strategy=(
            "Our post-production quality assurance includes: (1) frame-by-frame inspection checking for black frames or flash cuts; "
            "(2) broadcast-standard waveform and vectorscope analysis ensuring video levels remain within safe legal limits; "
            "(3) audio loudness normalization calibrated to platform standards (-14 LUFS for web/social, -24 LKFS for broadcast); "
            "and (4) multi-device playback verification testing across mobile, tablet, and desktop displays."
        ),
        deployment_handover_strategy=(
            "Master video files are delivered in high-bitrate H.264/H.265 MP4 formats alongside uncompressed ProRes 422 masters. "
            "All assets, fonts, graphics, and project sequence files are cleanly archived in Google Drive with dedicated support for minor adjustments."
        ),
        risks_and_mitigations=[
            "Audio Quality Limitations: If raw audio has severe room echo or background noise, we apply AI spectral repair (iZotope RX) during assembly.",
            "Pacing Alignment: We lock the rough cut structure in Milestone 1 before investing hours into color grading and motion graphics.",
            "Format Variations: We establish required aspect ratios (16:9 widescreen vs 9:16 vertical) in the initial brief to optimize framing."
        ],
        assumptions=[
            "Client will provide raw footage and any required brand assets (logos, fonts, style guides) via cloud transfer at project kickoff.",
            "Two iterative revision rounds are included on the locked cut for fine-tuning pacing, color, and graphics."
        ],
        clarification_questions=[
            "How will raw media be transferred (e.g. Google Drive, Dropbox, Frame.io), and what is the estimated raw duration?",
            "What is your target delivery format and aspect ratio (e.g. 16:9 4K for YouTube, 9:16 1080p for Reels/TikTok)?"
        ],
        cover_letter=cover_letter,
        metadata={
            "archetype": "video_editing",
            "is_software_engineering": False,
            "category_display": "Video Editing & Post-Production",
            "profession": "Video Editor & Motion Graphics Specialist",
            "generator": "domain_synthesizer"
        }
    )


# =========================================================================
# 5. VIRTUAL & EXECUTIVE ASSISTANCE SYNTHESIZER
# =========================================================================

def synthesize_virtual_assistant_proposal(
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
    analysis: Optional[UniversalJobAnalysis] = None,
) -> CompleteProposalData:
    """Specialized proposal for Executive Virtual Assistance and Operations Coordination."""
    salutation = f"Hi {client_name}," if client_name else "Hello,"
    company_mention = f" for {client_company}" if client_company else ""

    cover_letter = (
        f"{salutation}\n\n"
        f"Your project{company_mention} calls for reliable, proactive executive virtual assistance to streamline your daily operations, "
        f"eliminate administrative friction, manage calendar scheduling, organize inbox communication, and keep your business running smoothly. "
        f"Rather than reactive support, I operate as a detail-oriented operations partner who anticipates executive needs, implements structured "
        f"Standard Operating Procedures (SOPs), and protects your high-value time.\n\n"
        f"My proposed workflow begins with an operations audit to understand your current communication preferences, tool stack (Google Workspace, Slack, Notion, Asana), "
        f"and priority routines. I establish clear inbox zero protocols, calendar buffer rules to prevent meeting fatigue, and a daily executive summary report "
        f"so you always have full visibility with zero operational drag.\n\n"
        f"I have prepared an end-to-end operational support plan below detailing the workflow organization, daily execution rhythms, and confidentiality standards.\n\n"
        f"One quick question to get started: What primary communication channels and productivity tools does your team use daily, and are there specific recurring hours you require live coordination?\n\n"
        f"{_format_sign_off(freelancer_name, freelancer_title, 'Executive Virtual Assistant & Operations Coordinator')}"
    )

    executive_summary = (
        f"This proposal presents an Executive Operations and Virtual Assistance blueprint for '{job_title or 'Executive Virtual Assistant'}'. "
        "High-performing executives require dependable, proactive administrative support to focus on strategic growth. This engagement establishes "
        "four structured operational pillars: (1) Operational Onboarding & Communications Audit; (2) Inbox Zero & Calendar Management Systems; "
        "(3) Standard Operating Procedure (SOP) Formulation & Task Automation; and (4) Daily Executive Briefings & Operations Reporting. "
        "All client correspondence, proprietary data, and sensitive credentials are handled under strict confidentiality and zero-leakage security protocols."
    )

    understanding = (
        "Based on your job description, the primary administrative needs include:\n"
        "1. **Inbox Triage & Management:** Categorizing incoming emails, resolving standard requests, and flagging high-priority messages for executive review.\n"
        "2. **Calendar & Meeting Coordination:** Scheduling appointments across time zones, setting buffer times, and managing meeting conflicts.\n"
        "3. **Task & Project Tracking:** Organizing ongoing team deliverables in tools such as Notion, Asana, or Trello.\n"
        "4. **SOP Documentation:** Documenting recurring administrative procedures into clear, reusable step-by-step guides.\n"
        "5. **Daily Executive Briefing:** Delivering a concise daily end-of-day summary of completed items, pending decisions, and next-day priorities."
    )

    matrix = [
        RequirementMapping(
            jd_requirement="Executive calendar management & meeting coordination",
            proposed_solution="Establish structured scheduling calendar with buffer protocols and multi-time-zone synchronization",
            implementation_phase="Phase 1: Operational Onboarding & Scheduling Setup",
            deliverable="Optimized Executive Calendar & Scheduling Ruleset",
            acceptance_criteria="Zero double-bookings, meeting buffers strictly maintained, all invites contain agendas",
            status="Confirmed"
        ),
        RequirementMapping(
            jd_requirement="Inbox zero triage & professional email correspondence",
            proposed_solution="Create email label/filter system, draft routine replies, and escalate high-priority items daily",
            implementation_phase="Phase 2: Inbox Architecture & Triage Protocol",
            deliverable="Inbox Triage Playbook & Email Filter Architecture",
            acceptance_criteria="Inbox zero achieved daily; urgent inquiries acknowledged within agreed SLA",
            status="Confirmed"
        ),
        RequirementMapping(
            jd_requirement="Administrative organization & SOP documentation",
            proposed_solution="Document routine administrative workflows into structured Standard Operating Procedures (SOPs)",
            implementation_phase="Phase 3: SOP Creation & Workflow Organization",
            deliverable="Standard Operating Procedures (SOP) Knowledge Base",
            acceptance_criteria="All standard administrative tasks documented with step-by-step instructions in Notion/Docs",
            status="Confirmed"
        ),
        RequirementMapping(
            jd_requirement="Task coordination & daily executive briefings",
            proposed_solution="Track active deliverables in project boards and deliver concise daily EOD summary reports",
            implementation_phase="Phase 4: Ongoing Operations & Daily Briefings",
            deliverable="Daily Executive Briefings & Task Status Board",
            acceptance_criteria="Daily briefing delivered on time detailing completed tasks, blockers, and upcoming deadlines",
            status="Confirmed"
        ),
    ]

    mermaid = (
        "graph TD\n"
        "  A[Executive Task & Communication Ingestion] --> B[Priority Triage: Urgent vs Routine]\n"
        "  B --> C[Calendar & Inbox Action Protocol]\n"
        "  C --> D{Requires Executive Input?}\n"
        "  D -->|Yes| E[Escalate with Context in Daily Briefing]\n"
        "  D -->|No| F[Execute According to Approved SOPs]\n"
        "  F --> G[Task Verification & Logging]\n"
        "  G --> H[Daily Executive Summary & Progress Report]\n"
    )

    tech_arch = TechnicalArchitecture(
        overview="Executive Operations Architecture establishing reliable administrative workflows and communication hygiene.",
        pattern_type="Operational Coordination Framework",
        mermaid_syntax=mermaid,
        mermaid_diagram=mermaid,
        data_flow_description="Incoming communications and tasks are triaged by priority, routed to approved SOPs or executive escalation, and summarized daily.",
        system_boundaries="All executive access, credentials, and correspondence are strictly isolated and protected under NDA.",
        external_dependencies=["Access to client Google Workspace / Microsoft 365", "Slack / Asana team workspace accounts"],
        assumptions=["Client will conduct an initial 30-minute orientation to align on communication preferences and delegation boundaries."],
        security_controls="Two-factor authentication (2FA) enforced on all tools; sensitive credentials managed via 1Password/Bitwarden.",
        layers=[
            ArchitectureLayer("Communication Triage Layer", "Email filtering, inbox zero categorization, and priority escalation", ["Google Workspace", "Outlook"], ["Email Management"]),
            ArchitectureLayer("Scheduling & Calendar Layer", "Appointment scheduling, time-zone buffer management, and meeting logistics", ["Google Calendar", "Calendly"], ["Calendar Coordination"]),
            ArchitectureLayer("Task & Project Tracking Layer", "Task tracking, milestone status boards, and deliverable follow-ups", ["Notion", "Asana", "Trello"], ["Task Management"]),
            ArchitectureLayer("SOP & Documentation Layer", "Standard operating procedures, executive preference logs, and daily briefings", ["Notion", "Slack", "Docs"], ["Operations Documentation"]),
        ]
    )

    nodes = [
        WorkflowNode("va_1", "Operational Onboarding & Systems Audit", "phase", "Phase 1: Onboarding", "Audit current workflows, calendar preferences, and communication tools.", ["Review tool access", "Document executive preferences"], ["Client Instructions"], ["Operations Alignment Document"], ["Notion"], [], "Workflow preferences established", "2-3 Days"),
        WorkflowNode("va_2", "Are Delegation SOPs Approved?", "decision", "Phase 2: Procedures", "Review email response macros and calendar scheduling rules with client.", ["Draft response templates", "Review calendar rules"], ["Draft SOPs"], ["Approved Operations Playbook"], ["Google Docs"], ["va_1"], "Playbook confirmed by executive", "1-2 Days"),
        WorkflowNode("va_3", "Daily Inbox & Calendar Management", "task", "Phase 3: Execution", "Execute daily inbox triage, calendar scheduling, and administrative coordination.", ["Process inbox to zero", "Schedule meetings"], ["Daily Requests"], ["Clean Inbox & Calendar"], ["Google Workspace"], ["va_2"], "Inbox zero maintained", "Ongoing"),
        WorkflowNode("va_4", "Task Tracking & Project Follow-ups", "task", "Phase 4: Coordination", "Update task boards, follow up with internal team members, and track deadlines.", ["Update Asana/Notion", "Follow up on action items"], ["Project Boards"], ["Updated Deliverables Tracker"], ["Asana"], ["va_3"], "All task statuses accurate", "Ongoing"),
        WorkflowNode("va_5", "Daily Executive Briefing & Handover", "deliverable", "Phase 5: Reporting", "Deliver concise daily EOD summary of completed tasks, escalations, and next-day priorities.", ["Compile daily summary", "Deliver via Slack/Email"], ["Daily Logs"], ["Daily Executive Summary Report"], ["Slack"], ["va_4"], "Daily briefing delivered", "Daily"),
    ]

    edges = [
        WorkflowEdge("va_1", "va_2", "Onboarding Complete"),
        WorkflowEdge("va_2", "va_3", "SOPs Approved", "Yes"),
        WorkflowEdge("va_2", "va_1", "Refine Preference Rules", "No"),
        WorkflowEdge("va_3", "va_4", "Communications Handled"),
        WorkflowEdge("va_4", "va_5", "Tasks Logged -> Daily Briefing"),
    ]

    exec_plan = [
        ExecutionPhase("Phase 1: Onboarding & Workflow Systems Audit", "va_p1", "Align on communication channels, access permissions, and priority scheduling rules.", ["Configure 2FA tool logins and password vault", "Document executive preferences and meeting buffer rules", "Audit current inbox volume and recurring commitments"], "Systematic onboarding", ["Notion", "Google Workspace"], "Tool logins & instructions", "Kickoff", ["Operations Alignment Charter"], "All accesses verified and preferences logged", "Access permission delays", "2-3 Days"),
        ExecutionPhase("Phase 2: Inbox Architecture & Scheduling System", "va_p2", "Implement inbox label filters, email templates, and calendar buffer protocols.", ["Create email label architecture (Action, Read, Follow-Up)", "Draft response macro templates for recurring inquiries", "Configure scheduling calendar with buffer intervals"], "Workflow systematization", ["Google Workspace", "Calendly"], "Alignment Charter", "Phase 1", ["Approved Operations Playbook"], "Inbox and calendar workflows tested", "Complex meeting rescheduling", "3-4 Days"),
        ExecutionPhase("Phase 3: Ongoing Administrative Operations", "va_p3", "Execute daily email triage, meeting coordination, and administrative research.", ["Maintain daily inbox zero", "Coordinate meetings across international time zones", "Conduct ad-hoc administrative research and travel booking"], "Proactive execution", ["Google Workspace", "Slack"], "Daily communications", "Phase 2", ["Clean Inbox & Organized Calendar"], "Zero missed meetings or neglected emails", "Unclear priority tasks", "Ongoing"),
        ExecutionPhase("Phase 4: SOP Documentation & Daily Reporting", "va_p4", "Document recurring procedures into SOPs and deliver structured daily briefings.", ["Write step-by-step SOP guides for recurring tasks", "Maintain Notion knowledge base", "Send daily EOD briefing with action items"], "Knowledge management", ["Notion", "Slack"], "Daily tasks", "Phase 3", ["Standard Operating Procedures & Daily Reports"], "Complete SOP library delivered", "Shifting team responsibilities", "Ongoing"),
    ]

    milestones = [
        MilestoneItem("Milestone 1: Operational Onboarding & Scheduling Framework", ["Tool access setup and 2FA configuration", "Executive preferences and calendar buffer rules", "Initial inbox triage and label architecture"], "3-4 Days", "Kickoff", "Operations Setup & Inbox Filter System", True),
        MilestoneItem("Milestone 2: First 2 Weeks Operations & SOP Documentation", ["Daily inbox zero and calendar management", "Drafting step-by-step administrative SOPs", "Daily executive EOD summary reporting"], "2 Weeks", "Milestone 1", "SOP Knowledge Base & First 10 Daily Reports", True),
        MilestoneItem("Milestone 3: Full Operations Integration & Monthly Review", ["Sustained operational coordination", "Refined SOP playbook", "Monthly time-saving and efficiency review"], "2 Weeks", "Milestone 2", "Complete Operations Playbook & Monthly Review", True),
    ]

    return CompleteProposalData(
        job_title=job_title or "Executive Virtual Assistant & Operations Coordinator",
        job_description=job_description,
        client_name=client_name,
        client_company=client_company,
        freelancer_name=freelancer_name,
        freelancer_title=freelancer_title or "Executive Virtual Assistant & Operations Coordinator",
        freelancer_skills=freelancer_skills or "Virtual Assistance, Executive Support, Calendar Management, Inbox Zero, Notion, Slack, Google Workspace",
        portfolio_url=portfolio_url,
        project_budget=project_budget,
        expected_timeline=expected_timeline or "Ongoing Monthly Phased Support",
        custom_instructions=custom_instructions,
        executive_summary=executive_summary,
        understanding_of_requirements=understanding,
        client_business_objective=f"Provide seamless, dependable executive support for '{job_title or 'the client'}' to eliminate daily administrative friction and optimize executive productivity.",
        main_technical_problem="The primary operational bottleneck is managing heavy daily email volume and fragmented meeting schedules without missing critical business communications.",
        proposed_solution="A structured operations framework combining proactive inbox zero protocols, calendar buffer synchronization, clear SOP documentation, and daily executive briefing summaries.",
        requirements_matrix=matrix,
        technical_architecture=tech_arch,
        workflow_nodes=nodes,
        workflow_edges=edges,
        execution_phases=exec_plan,
        milestones=milestones,
        testing_qa_strategy=(
            "Our operational quality control includes: (1) daily double-check of calendar invites verifying correct time-zone translation and meeting links; "
            "(2) draft email review ensuring professional tone and zero typographical errors; (3) end-of-day task verification ensuring all open action items "
            "are either resolved or explicitly escalated; and (4) strict adherence to privacy and data protection standards."
        ),
        deployment_handover_strategy=(
            "Deliverables are delivered continuously via dedicated communication channels (Slack / Email) accompanied by: A comprehensive Notion SOP Knowledge Base, "
            "Cleaned and labeled inbox and calendar systems, organized cloud document archives, and a formal monthly operations review."
        ),
        risks_and_mitigations=[
            "Time Zone Discrepancies: All scheduling confirmed with explicit time-zone stamps (e.g. EST/PST/UTC) to prevent miscommunication.",
            "Urgent Escalations: Clear communication hierarchy established (e.g. Slack @mention for urgent matters vs daily summary for routine items).",
            "Credential Security: All shared credentials managed strictly via encrypted password managers (Bitwarden / 1Password) with 2FA."
        ],
        assumptions=[
            "Client will provide timely guidance on ambiguous requests during the initial 1-2 week onboarding period.",
            "All administrative tasks will be conducted within agreed business hours and designated tool environments."
        ],
        clarification_questions=[
            "What primary software tools and communication channels does your team currently use (e.g., Slack, Notion, Asana, Google Workspace)?",
            "Are there specific recurring hours or time zones in which you require live daily coordination?"
        ],
        cover_letter=cover_letter,
        metadata={
            "archetype": "virtual_assistant",
            "is_software_engineering": False,
            "category_display": "Virtual & Executive Assistance",
            "profession": "Executive Virtual Assistant & Operations Coordinator",
            "generator": "domain_synthesizer"
        }
    )


# =========================================================================
# 6. UNIVERSAL DYNAMIC SYNTHESIZER (FOR ANY UNSEEN / UNKNOWN PROFESSION)
# =========================================================================

def synthesize_universal_dynamic_proposal(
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
    analysis: UniversalJobAnalysis,
) -> CompleteProposalData:
    """
    Dynamically generates a 100% relevant, high-fidelity professional proposal for ANY
    unseen, unknown, or specialized profession, using extracted tasks, tools, and deliverables.
    Guarantees zero irrelevant software engineering buzzwords.
    """
    salutation = f"Hi {client_name}," if client_name else "Hello,"
    company_mention = f" for {client_company}" if client_company else ""

    profession = analysis.profession
    category_display = analysis.category_display
    effective_title = analysis.job_title or job_title or "Client Project"
    # Use ALL required tools so no technology is omitted from proposal text
    tools_str = ", ".join(analysis.required_tools) if analysis.required_tools else "industry-standard tools"

    # Tasks formatting
    task_highlights = analysis.specific_tasks[:3]
    task_bullets = "\n".join([f"• {t}" for t in task_highlights]) if task_highlights else f"• Deliver {effective_title} to professional standards"

    # Dynamic Cover Letter
    cover_letter = (
        f"{salutation}\n\n"
        f"Your project{company_mention} calls for an experienced {profession} to execute '{effective_title}' with precision, "
        f"clear milestone tracking, and high-quality deliverables. Rather than applying generic one-size-fits-all templates, "
        f"I tailor my professional methodology directly to your project scope and quality expectations.\n\n"
        f"My proposed approach begins with a comprehensive alignment phase to clarify all specific requirements, followed by structured "
        f"execution using {tools_str}. I maintain transparent progress updates with clear verification gates at every phase boundary, "
        f"ensuring the final deliverables meet your exact specifications:\n"
        f"{task_bullets}\n\n"
        f"I have prepared an end-to-end execution blueprint below covering the operational framework, phase-by-phase implementation plan, "
        f"requirements matrix, and deliverable standards.\n\n"
        f"One quick question to get started: {analysis.clarification_questions[0] if analysis.clarification_questions else 'Do you have existing documentation or reference materials ready for the kickoff phase?'}\n\n"
        f"{_format_sign_off(freelancer_name, freelancer_title, profession)}"
    )

    executive_summary = (
        f"This proposal delivers a comprehensive execution blueprint for '{effective_title}' in the domain of {category_display}. "
        f"The engagement is designed around structured professional excellence: (1) thorough discovery and requirement validation to eliminate ambiguity; "
        f"(2) disciplined execution utilizing {tools_str}; (3) rigorous quality assurance and client review gates before milestone sign-off; "
        f"and (4) complete asset delivery and knowledge handover. Every phase is directly mapped to the requirements stated in your job description, "
        f"ensuring transparent progress and measurable results."
    )

    understanding = (
        f"Based on thorough analysis of your job description for {effective_title}, the core deliverables and expectations encompass:\n" +
        "\n".join([f"{i+1}. **{d.split(' - ')[0] if ' - ' in d else d}:** {d}" for i, d in enumerate(analysis.deliverables[:5])])
    )

    # Dynamic RTM — each row must have a UNIQUE proposed_solution to prevent duplicate-paragraph errors
    _all_tools = analysis.required_tools if analysis.required_tools else ["specialized tools"]
    n_tools = len(_all_tools)
    matrix = []
    for i, d in enumerate(analysis.deliverables[:4], 1):
        task_label = analysis.specific_tasks[i-1] if i-1 < len(analysis.specific_tasks) else f"Execute requirement {i} of {effective_title}"
        # Spread tools evenly: each row gets a different non-overlapping 2-tool slice
        step = max(1, n_tools // 4)
        start = ((i - 1) * step) % n_tools
        slice_end = start + 2
        if slice_end <= n_tools:
            tool_subset = ", ".join(_all_tools[start:slice_end])
        else:
            tool_subset = ", ".join((_all_tools[start:] + _all_tools[:slice_end - n_tools])[:2])
        # Use the deliverable label to anchor the sentence uniquely per row
        d_label = d.split(" - ")[0] if " - " in d else d
        unique_solution = f"Deliver '{d_label[:55]}' by applying {profession.lower()} methodology using {tool_subset}"
        matrix.append(
            RequirementMapping(
                jd_requirement=task_label,
                proposed_solution=unique_solution,
                implementation_phase=f"Phase {i}: Execution & Milestone {i}",
                deliverable=d,
                acceptance_criteria=f"Deliverable meets agreed quality criteria and passes client review at milestone gate {i}",
                status="Confirmed"
            )
        )
    if len(matrix) < 3:
        matrix.append(
            RequirementMapping(
                jd_requirement=f"Quality assurance and final handover for {effective_title}",
                proposed_solution="Conduct comprehensive quality review, formatting validation, and asset delivery",
                implementation_phase="Phase 4: Final Handover & Review",
                deliverable="Master Deliverables Package & Handover Documentation",
                acceptance_criteria="100% of agreed deliverables verified by client and signed off",
                status="Confirmed"
            )
        )

    # Dynamic Mermaid
    mermaid = (
        "graph TD\n"
        "  A[Client Brief & Discovery Alignment] --> B[Research, Planning & Strategy Formulation]\n"
        "  B --> C[Phase 1 Deliverable Draft & Execution]\n"
        "  C --> D{Client Milestone Review Gate}\n"
        "  D -->|Approved| E[Core Execution & Asset Production]\n"
        "  D -->|Refinements| C\n"
        "  E --> F[Quality Assurance & Verification Check]\n"
        "  F --> G{Final Client Sign-Off}\n"
        "  G -->|Approved| H[Final Master Deliverables Package Delivered]\n"
    )

    tech_arch = TechnicalArchitecture(
        overview=f"Professional Methodology and Operational Framework designed specifically for {category_display} and {effective_title}.",
        pattern_type="Professional Operational Framework",
        mermaid_syntax=mermaid,
        mermaid_diagram=mermaid,
        data_flow_description=f"Client requirements flow into disciplined planning, structured execution using {tools_str}, quality review, and final deliverable handover.",
        system_boundaries="All created assets, reports, deliverables, and intellectual property transfer 100% to the client upon milestone completion.",
        external_dependencies=["Client brief, background assets, and feedback approvals"],
        assumptions=["Client will provide timely milestone feedback to maintain project velocity."],
        security_controls="All client documents, communications, and business materials protected under strict confidentiality and NDA standards.",
        layers=[
            ArchitectureLayer("Discovery & Planning Layer", f"Scope validation, background research, and roadmap formulation", analysis.required_tools[:2] or ["Notion", "Docs"], ["Discovery"]),
            ArchitectureLayer("Execution & Production Layer", f"Core deliverable execution using {tools_str}", analysis.required_tools or ["Specialized Tools"], ["Execution"]),
            ArchitectureLayer("Quality & Review Layer", "Rigorous quality control, formatting verification, and client feedback integration", ["Review Protocols"], ["Quality Assurance"]),
            ArchitectureLayer("Handover & Support Layer", "Final asset packaging, master documentation, and post-delivery assistance", ["Cloud Drive"], ["Delivery"]),
        ]
    )

    nodes = [
        WorkflowNode("uni_1", "Project Discovery & Requirements Alignment", "phase", "Phase 1: Discovery", f"Review project scope and establish execution standards for {effective_title}.", ["Review brief", "Formulate plan"], ["Client Brief"], ["Project Execution Charter"], analysis.required_tools[:2] or ["Notion"], [], "Scope and roadmap confirmed", "2-3 Days"),
        WorkflowNode("uni_2", "Are Initial Deliverables Approved?", "decision", "Phase 2: Review", "Client reviews initial drafts or milestone progress.", ["Review deliverables", "Collect feedback"], ["Initial Drafts"], ["Approved Milestone 1"], analysis.required_tools[:2] or ["Docs"], ["uni_1"], "Initial deliverables approved", "1-2 Days"),
        WorkflowNode("uni_3", "Core Production & Execution", "task", "Phase 3: Production", f"Execute primary deliverables matching {effective_title} specifications.", ["Execute tasks", "Build deliverables"], ["Approved Plan"], ["Completed Work"], analysis.required_tools or ["Specialized Tools"], ["uni_2"], "All core work produced", "5-8 Days"),
        WorkflowNode("uni_4", "Quality Assurance & Deliverable Polish", "task", "Phase 4: QA", "Conduct thorough quality review and implement client revisions.", ["Proof/verify work", "Apply revisions"], ["Completed Work"], ["Polished Deliverables"], ["QA Checklist"], ["uni_3"], "Zero defects or formatting flaws", "2-3 Days"),
        WorkflowNode("uni_5", "Final Handover & Project Closure", "deliverable", "Phase 5: Handover", "Deliver complete master asset package and documentation.", ["Package files", "Deliver runbook"], ["Polished Deliverables"], ["Master Deliverables Package"], ["Cloud Storage"], ["uni_4"], "Client sign-off achieved", "1 Day"),
    ]

    edges = [
        WorkflowEdge("uni_1", "uni_2", "Roadmap Established"),
        WorkflowEdge("uni_2", "uni_3", "Milestone 1 Approved", "Yes"),
        WorkflowEdge("uni_2", "uni_1", "Clarify Project Scope", "No"),
        WorkflowEdge("uni_3", "uni_4", "Core Execution Completed"),
        WorkflowEdge("uni_4", "uni_5", "Quality Gate Passed -> Deliver"),
    ]

    exec_plan = [
        ExecutionPhase(f"Phase 1: Discovery & Strategy Alignment", "uni_p1", f"Clarify scope, define success criteria, and establish milestone roadmap for {effective_title}.", ["Review client documentation", "Confirm deliverable formats and standards", "Establish milestone timeline"], "Structured discovery", analysis.required_tools[:2] or ["Notion"], "Client instructions", "Kickoff", ["Project Charter & Roadmap"], "Client sign-off on plan", "Ambiguous scope", "3-4 Days"),
        ExecutionPhase(f"Phase 2: Core Execution & Initial Deliverables", "uni_p2", f"Execute the primary deliverables using {tools_str}.", [f"Execute: {t}" for t in analysis.specific_tasks[:3]] or ["Produce first milestone deliverables"], "Professional methodology", analysis.required_tools or ["Specialized Tools"], "Project Charter", "Phase 1", ["First Batch Deliverables"], "Milestone deliverables pass review", "Revision iterations", "5-7 Days"),
        ExecutionPhase(f"Phase 3: Quality Review & Client Feedback Integration", "uni_p3", "Verify deliverable quality against acceptance criteria and incorporate client adjustments.", ["Conduct thorough quality and accuracy check", "Incorporate client review feedback", "Polish final outputs"], "Quality verification", ["Quality Checklist"], "Draft Deliverables", "Phase 2", ["Polished Master Deliverables"], "All acceptance criteria verified", "Feedback delays", "3-4 Days"),
        ExecutionPhase(f"Phase 4: Final Handover & Knowledge Transfer", "uni_p4", "Package all master files, provide operating documentation, and complete project closure.", ["Organize clean folder hierarchy", "Deliver operating guidelines", "Conduct handover walkthrough"], "Project closure", ["Cloud Storage"], "Polished Deliverables", "Phase 3", ["Master Deliverables Package"], "Final client acceptance and sign-off", "Delivery questions", "1-2 Days"),
    ]

    milestones = [
        MilestoneItem("Milestone 1: Project Alignment & Initial Deliverables", ["Project charter and roadmap sign-off", "First batch of deliverables executed", "Initial client feedback review"], "4-5 Days", "Kickoff", f"Approved Initial Deliverables for {effective_title}", True),
        MilestoneItem("Milestone 2: Complete Execution & Quality Polish", ["Full execution of remaining project scope", "Comprehensive quality review", "Client revision integration"], "1.5 Weeks", "Milestone 1", "Complete Draft Deliverables Suite", True),
        MilestoneItem("Milestone 3: Final Master Package & Project Handover", ["Final adjustments and quality sign-off", "Master files and documentation delivery", "Project closure and handover walkthrough"], "3-5 Days", "Milestone 2", "Final Master Deliverables Package & Handover Guide", True),
    ]

    return CompleteProposalData(
        job_title=effective_title,
        job_description=job_description,
        client_name=client_name,
        client_company=client_company,
        freelancer_name=freelancer_name,
        freelancer_title=freelancer_title or profession,
        freelancer_skills=freelancer_skills or ", ".join(analysis.required_skills[:5]),
        portfolio_url=portfolio_url,
        project_budget=project_budget,
        expected_timeline=expected_timeline or "3-4 Weeks Phased Delivery",
        custom_instructions=custom_instructions,
        executive_summary=executive_summary,
        understanding_of_requirements=understanding,
        client_business_objective=analysis.client_business_objective,
        main_technical_problem=analysis.main_problem,
        proposed_solution=f"A disciplined professional approach combining thorough discovery, expert execution using {tools_str}, rigorous quality control, and structured milestone sign-offs.",
        requirements_matrix=matrix,
        technical_architecture=tech_arch,
        workflow_nodes=nodes,
        workflow_edges=edges,
        execution_phases=exec_plan,
        milestones=milestones,
        testing_qa_strategy=(
            f"Our quality assurance protocol includes: (1) rigorous verification of all deliverables against the job description specifications; "
            f"(2) formatting and accuracy proofing ensuring zero unaddressed client requirements; (3) structured client feedback integration; "
            f"and (4) professional standards compliance for {category_display}."
        ),
        deployment_handover_strategy=(
            f"Final master deliverables are provided in a clean, organized cloud repository accompanied by written operating guidelines, "
            f"source files, and structured handover support for any follow-up questions."
        ),
        risks_and_mitigations=[
            "Scope Ambiguity: We define unambiguous acceptance criteria for each deliverable in Phase 1 before execution begins.",
            "Turnaround Delays: Structured milestone dates and agreed review windows keep delivery on schedule.",
            "Format Mismatches: Deliverable specifications are confirmed in the kickoff phase to ensure immediate usability."
        ],
        assumptions=[
            "Client will provide timely access to reference materials and feedback at each milestone gate.",
            "All work will be conducted within agreed scope boundaries with clear change management if requirements expand."
        ],
        clarification_questions=analysis.clarification_questions or [
            "Do you have existing documentation or reference materials ready for the kickoff phase?",
            "What is your target completion timeline or preferred review schedule for key milestones?"
        ],
        cover_letter=cover_letter,
        metadata={
            "archetype": analysis.primary_category,
            "is_software_engineering": analysis.is_software_engineering,
            "category_display": analysis.category_display,
            "profession": profession,
            "generator": "universal_dynamic_synthesizer"
        }
    )
