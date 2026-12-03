"""
Upwork Proposal AI - Modern Streamlit Web Application.
Provides an end-to-end dashboard for generating high-converting Upwork proposals,
managing freelancer profile, curating winning proposal datasets, RAG retrieval,
and model customization.
"""
import io
import os
import uuid
import logging
import traceback
import streamlit as st
import pandas as pd
from pathlib import Path
from typing import Optional, Dict, Any, List

logger = logging.getLogger("upwork_ai")

from config import (
    SUPPORTED_TONES,
    SUPPORTED_LENGTHS,
    SUPPORTED_CATEGORIES,
    get_hardware_info,
    DATA_DIR,
    OUTPUT_DIR,
    TRAINING_DIR
)
import importlib
import modules.profile_manager
import modules.ai_service
import modules.prompt_builder
import modules.evaluate_model
import modules.upwork_importer
import modules.generate_docx
import modules.workflow_generator
import modules.workflow_models
import modules.interactive_workflow
import modules.pdf_generator
importlib.reload(modules.profile_manager)
importlib.reload(modules.ai_service)
importlib.reload(modules.prompt_builder)
importlib.reload(modules.evaluate_model)
importlib.reload(modules.upwork_importer)
importlib.reload(modules.generate_docx)
importlib.reload(modules.workflow_generator)
importlib.reload(modules.workflow_models)
importlib.reload(modules.interactive_workflow)
importlib.reload(modules.pdf_generator)

from database.db_manager import DatabaseManager
from modules.profile_manager import ProfileManager
from modules.dataset_manager import DatasetManager
from modules.upwork_importer import UpworkProfileImporter
from modules.retrieval import RetrievalEngine
from modules.prompt_builder import PromptBuilder
from modules.ai_service import AIService, clean_upwork_jd, detect_job_domain, analyze_job_description, JobAnalysis

# Safety stubs — ensure these are always callable even if the module is partially loaded
if not callable(clean_upwork_jd):
    clean_upwork_jd = lambda text: (text, "Client Project")  # noqa: E731
if not callable(detect_job_domain):
    detect_job_domain = lambda text: "general_software"  # noqa: E731
if not callable(analyze_job_description):
    analyze_job_description = lambda text, *args, **kwargs: JobAnalysis(  # noqa: E731
        clean_jd=text, title="Client Project", category="general_software",
        category_display="Software Engineering", client_goal="Complete the project",
        client_questions=[], missing_profile_fields=[]
    )
from modules.generate_docx import create_proposal_docx, create_complete_proposal_docx, sanitize_filename
from modules.evaluate_model import ProposalEvaluator
from modules.training_data import TrainingDataPreparer
from modules.workflow_generator import WorkflowGeneratorEngine
from modules.workflow_models import CompleteProposalData, ProposalCompletenessValidator
from modules.interactive_workflow import render_interactive_workflow_html
from modules.pdf_generator import create_proposal_pdf
import streamlit.components.v1 as stc


# Set Streamlit Page Configuration
st.set_page_config(
    page_title="Upwork Proposal AI",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Modern, Premium Dark/Light UI Styling
st.markdown("""
<style>
    /* Main font and styling */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    /* Top Header Branding */
    .brand-container {
        display: flex;
        align-items: center;
        gap: 14px;
        padding: 12px 0 20px 0;
        border-bottom: 1px solid rgba(148, 163, 184, 0.2);
        margin-bottom: 24px;
    }
    .brand-title {
        font-size: 26px;
        font-weight: 800;
        letter-spacing: -0.5px;
        background: linear-gradient(135deg, #0284C7 0%, #2563EB 50%, #4F46E5 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }
    .brand-badge {
        background-color: rgba(37, 99, 235, 0.12);
        color: #2563EB;
        padding: 4px 10px;
        border-radius: 9999px;
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        border: 1px solid rgba(37, 99, 235, 0.25);
    }
    
    /* Metric Cards */
    .metric-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(148, 163, 184, 0.15);
        border-radius: 12px;
        padding: 18px 20px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.03);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        border-color: rgba(37, 99, 235, 0.4);
    }
    .metric-value {
        font-size: 28px;
        font-weight: 800;
        color: #0284C7;
        margin: 4px 0 0 0;
    }
    .metric-label {
        font-size: 13px;
        font-weight: 600;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* Status Badges */
    .status-approved {
        background-color: #10B981;
        color: white;
        padding: 3px 8px;
        border-radius: 6px;
        font-size: 11px;
        font-weight: 600;
    }
    .status-rejected {
        background-color: #EF4444;
        color: white;
        padding: 3px 8px;
        border-radius: 6px;
        font-size: 11px;
        font-weight: 600;
    }
    .status-pending {
        background-color: #F59E0B;
        color: white;
        padding: 3px 8px;
        border-radius: 6px;
        font-size: 11px;
        font-weight: 600;
    }
    
    /* Card Container */
    .content-box {
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(148, 163, 184, 0.15);
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)


# Initialize Session State Managers
@st.cache_resource
def get_db():
    return DatabaseManager()

def get_services():
    db = get_db()
    profile_mgr = ProfileManager(db=db)
    dataset_mgr = DatasetManager(db=db)
    retrieval_engine = RetrievalEngine(db=db)
    evaluator = ProposalEvaluator(profile_mgr=profile_mgr)
    return db, profile_mgr, dataset_mgr, retrieval_engine, evaluator

db, profile_mgr, dataset_mgr, retrieval_engine, evaluator = get_services()


# Persistent Session State Variables
if "current_proposal" not in st.session_state:
    st.session_state.current_proposal = ""
if "current_job_title" not in st.session_state:
    st.session_state.current_job_title = ""
if "current_jd" not in st.session_state:
    st.session_state.current_jd = ""
if "last_docx_path" not in st.session_state:
    st.session_state.last_docx_path = None
if "nav_page" not in st.session_state:
    st.session_state.nav_page = "Dashboard"
if "current_request_id" not in st.session_state:
    st.session_state.current_request_id = ""
if "last_metadata" not in st.session_state:
    st.session_state.last_metadata = {}
if "complete_proposal_data" not in st.session_state:
    st.session_state.complete_proposal_data = None
if "complete_proposal_generating" not in st.session_state:
    st.session_state.complete_proposal_generating = False
if "workflow_proposal_id" not in st.session_state:
    st.session_state.workflow_proposal_id = None


# Sidebar Navigation & Settings
with st.sidebar:
    st.markdown("""
        <div style="display: flex; align-items: center; gap: 10px; padding: 10px 0;">
            <span style="font-size: 24px;">💼</span>
            <span style="font-size: 20px; font-weight: 800; color: #0284C7;">UpworkAI</span>
        </div>
    """, unsafe_allow_html=True)
    st.caption("AI Proposal Generator & Fine-Tuning Studio")

    _nav_options = [
        "📊 Dashboard",
        "✍️ Generate Proposal",
        "🚀 Complete Proposal & Workflow",
        "👤 My Profile",
        "📁 Proposal Dataset",
        "⚙️ Model Studio & Settings",
    ]
    _nav_mapping = {
        "Dashboard": "📊 Dashboard",
        "Generate": "✍️ Generate Proposal",
        "CompleteProposal": "🚀 Complete Proposal & Workflow",
        "Profile": "👤 My Profile",
        "Dataset": "📁 Proposal Dataset",
        "Settings": "⚙️ Model Studio & Settings",
    }
    _current_nav = _nav_mapping.get(st.session_state.nav_page, "📊 Dashboard")
    selected_tab = st.radio(
        "Navigation",
        _nav_options,
        index=_nav_options.index(_current_nav) if _current_nav in _nav_options else 0
    )

    st.markdown("---")

    # Provider Quick Status in Sidebar
    provider_setting = st.session_state.get("cfg_provider", os.getenv("AI_PROVIDER", "offline"))
    st.markdown(f"**Active Engine:** `{provider_setting.upper()}`")
    hw = get_hardware_info()
    if hw["cuda_available"]:
        st.success(f"🟢 GPU: {hw['device_name']} ({hw['gpu_memory_gb']} GB)")
    else:
        st.info("💡 Running on CPU (Offline / API Mode)")

    st.markdown("---")
    st.caption("Developed for High-Converting Upwork Freelancers")


# Map selection to internal page name
if "Dashboard" in selected_tab:
    st.session_state.nav_page = "Dashboard"
elif "Complete Proposal" in selected_tab:
    st.session_state.nav_page = "CompleteProposal"
elif "Generate" in selected_tab:
    st.session_state.nav_page = "Generate"
elif "Profile" in selected_tab:
    st.session_state.nav_page = "Profile"
elif "Dataset" in selected_tab:
    st.session_state.nav_page = "Dataset"
elif "Settings" in selected_tab:
    st.session_state.nav_page = "Settings"


# Top Branding Header
st.markdown("""
<div class="brand-container">
    <div>
        <h1 class="brand-title">Upwork Proposal AI Copilot</h1>
        <p style="margin: 0; color: #64748B; font-size: 13px;">Generate authentic, personalized winning proposals based on your verified credentials and past successes.</p>
    </div>
    <div style="margin-left: auto;">
        <span class="brand-badge">Local & Private</span>
    </div>
</div>
""", unsafe_allow_html=True)


# ==============================================================================
# SECTION A: DASHBOARD
# ==============================================================================
if st.session_state.nav_page == "Dashboard":
    stats = db.get_dashboard_stats()

    # Metric Cards Row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Proposals Generated</div>
            <div class="metric-value">{stats['total_proposals']}</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Unique Job Titles</div>
            <div class="metric-value">{stats['saved_jds']}</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Approved Examples</div>
            <div class="metric-value">{stats['approved_examples']}</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Rejected / Filtered</div>
            <div class="metric-value">{stats['rejected_examples']}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Quick Access Banner
    col_cta1, col_cta2 = st.columns([3, 1])
    with col_cta1:
        st.subheader("Ready to apply for a new Upwork contract?")
        st.write("Paste the client's job description to immediately synthesize a tailored proposal with verifiable skills.")
    with col_cta2:
        if st.button("🚀 Generate New Proposal", use_container_width=True, type="primary"):
            st.session_state.nav_page = "Generate"
            st.rerun()

    st.markdown("---")

    # Recent Generated Proposals
    st.subheader("🕒 Recent Proposals")
    recent = db.get_recent_proposals(limit=6)

    if not recent:
        st.info("No proposals generated yet. Click 'Generate New Proposal' above to create your first winning proposal!")
    else:
        for p in recent:
            with st.expander(f"📌 {p['job_title']} ({p['created_at']}) - Tone: {p['tone']} | Length: {p['length']}"):
                st.markdown(f"**Model Used:** `{p['model_used']}`")
                st.text_area("Proposal Text", value=p["generated_proposal"], height=160, key=f"rec_{p['id']}", disabled=True)
                
                c_btn1, c_btn2 = st.columns([1, 1])
                with c_btn1:
                    if st.button("📥 Download Word (.docx)", key=f"dl_rec_{p['id']}"):
                        profile = profile_mgr.get_profile()
                        docx_file = create_proposal_docx(
                            proposal_text=p["generated_proposal"],
                            job_title=p["job_title"],
                            freelancer_info=profile
                        )
                        with open(docx_file, "rb") as f:
                            st.download_button(
                                label="Click here to save .docx",
                                data=f.read(),
                                file_name=docx_file.name,
                                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                                key=f"btn_dl_down_{p['id']}"
                            )
                with c_btn2:
                    if st.button("🗑️ Delete", key=f"del_rec_{p['id']}"):
                        db.delete_proposal(p["id"])
                        st.success("Proposal deleted.")
                        st.rerun()


# ==============================================================================
# SECTION B: GENERATE PROPOSAL
# ==============================================================================
elif st.session_state.nav_page == "Generate":
    st.subheader("✍️ Generate Tailored Upwork Proposal")
    st.caption("Paste the client's JD or upload a file. The AI matches your verified profile and retrieved winning examples.")

    profile = profile_mgr.get_profile()

    col_input_left, col_input_right = st.columns([3, 2])

    with col_input_left:
        job_title_input = st.text_input(
            "Project / Job Title (Used for .docx naming)",
            value=st.session_state.current_job_title or "Upwork Client Project",
            placeholder="e.g. Dynamic Python Web Scraper with PostgreSQL"
        )

        # File upload for JD (TXT, PDF, DOCX)
        uploaded_jd_file = st.file_uploader(
            "Upload Job Description (Optional: .txt, .pdf, .docx)",
            type=["txt", "pdf", "docx"],
            help="Upload an export of the job post to auto-populate the description below."
        )

        if uploaded_jd_file is not None:
            extracted_text = dataset_mgr.extract_text_from_file(uploaded_jd_file)
            if extracted_text:
                st.session_state.current_jd = extracted_text
                st.success(f"Extracted {len(extracted_text.split())} words from {uploaded_jd_file.name}!")

        jd_text = st.text_area(
            "Paste Upwork Job Description (JD) *",
            value=st.session_state.current_jd,
            height=260,
            placeholder="Paste the full client job description here...\nInclude all requirements, tech stack mentions, deliverables, and client questions."
        )

    with col_input_right:
        st.markdown("**Freelancer Credentials & Context**")
        skills_override = st.text_input("Your Core Skills for this Proposal", value=profile.get("skills", ""))
        projects_override = st.text_area(
            "Relevant Past Projects / Proof Points",
            value=profile.get("previous_projects", ""),
            height=110,
            help="Selected relevant projects from your profile. Highlight metrics and technologies."
        )

        col_tone, col_len = st.columns(2)
        with col_tone:
            selected_tone = st.selectbox("Proposal Tone", SUPPORTED_TONES, index=0)
        with col_len:
            selected_length = st.selectbox("Proposal Length", SUPPORTED_LENGTHS, index=1)

        custom_instructions = st.text_input(
            "Optional Specific Instructions",
            placeholder="e.g. Emphasize sub-second query latency and offer a 15-minute call."
        )

        use_universal_mode = st.checkbox(
            "🎯 Universal Job Proposal Architect Mode (10-Step Blueprint)",
            value=True,
            help="Enforces the Universal Job Proposal Architect 10-step execution blueprint tailored to ANY industry or profession."
        )

        enable_rag = st.checkbox("🔍 Enable RAG Retrieval (Use past approved winning proposals)", value=True)

    # Client Questions, Budget & Confirmations Helper (Section 7)
    if jd_text and jd_text.strip():
        preview_analysis = analyze_job_description(jd_text, profile_data=profile_mgr.get_profile())
        
        # Budget Mismatch Notification & Confirmation
        if preview_analysis.budget_alignment.get("has_mismatch"):
            b_info = preview_analysis.budget_alignment
            st.warning(
                f"⚠️ **{b_info.get('warning')}**\n\n"
                f"- Client Stated Budget: **{b_info.get('client_budget_str')}**\n"
                f"- Your Profile Rate: **{profile_mgr.get_profile().get('hourly_rate') or 'Not Set'}**"
            )
            st.session_state.confirm_budget_mismatch = st.checkbox(
                "I confirm I want to submit with my rate despite the client's stated budget",
                value=st.session_state.get("confirm_budget_mismatch", False),
                key="chk_budget_confirm"
            )

        if preview_analysis.client_questions or preview_analysis.category == "tradestation_trading":
            with st.expander("📋 Client Application Questions & Confirmations Detected", expanded=True):
                st.markdown("**The client requires answers to specific questions in their job description:**")
                for idx, q in enumerate(preview_analysis.client_questions, 1):
                    st.markdown(f"**{idx}.** {q}")
                missing = (
                    profile_mgr.check_missing_profile_fields(
                        preview_analysis.category,
                        preview_analysis.client_questions,
                        raw_jd=jd_text,
                        client_budget=preview_analysis.client_budget
                    )
                    if hasattr(profile_mgr, "check_missing_profile_fields")
                    else []
                )
                if missing:
                    st.warning(f"⚠️ Unverified Profile Credentials: The following are not in your saved profile: **{', '.join(missing)}**. The generator will strictly avoid fabricating licenses, URLs, or credentials.")

    # Generate Action Bar
    col_gen_a, col_gen_b = st.columns([3, 1])
    with col_gen_a:
        generate_btn = st.button("🚀 Generate Complete Proposal & Workflow Blueprint", type="primary", use_container_width=True)
    with col_gen_b:
        generate_cover_only = st.button("⚡ Quick Cover Letter Only", use_container_width=True)

    if generate_btn or generate_cover_only:
        if not jd_text or not jd_text.strip():
            st.error("Please paste an Upwork Job Description first.")
        else:
            # 1. State Reset
            st.session_state.current_proposal = ""
            current_req_id = f"req_{uuid.uuid4().hex[:8]}"
            st.session_state.current_request_id = current_req_id

            cleaned_text, auto_title = clean_upwork_jd(jd_text)
            effective_title = job_title_input.strip()
            if not effective_title or effective_title == "Upwork Client Project":
                effective_title = auto_title or "Client Project"

            st.session_state.current_jd = jd_text
            st.session_state.current_job_title = effective_title

            # Build AI service with current session configuration
            cfg_provider = st.session_state.get("cfg_provider", os.getenv("AI_PROVIDER", "offline"))
            cfg_api_key = st.session_state.get("cfg_api_key", os.getenv("OPENAI_API_KEY", ""))
            cfg_base_url = st.session_state.get("cfg_base_url", os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"))
            cfg_model = st.session_state.get("cfg_model", os.getenv("OPENAI_MODEL", "gpt-4o-mini"))
            cfg_temp = float(st.session_state.get("cfg_temp", os.getenv("DEFAULT_TEMPERATURE", "0.7")))

            ai_service = AIService(
                provider=cfg_provider,
                api_key=cfg_api_key,
                base_url=cfg_base_url,
                model_name=cfg_model,
                temperature=cfg_temp,
                profile_manager=profile_mgr,
                retrieval_engine=retrieval_engine
            )

            detected_domain = detect_job_domain(jd_text)

            final_instructions = custom_instructions
            if use_universal_mode:
                universal_prompt = PromptBuilder.get_universal_job_proposal_generator_prompt()
                final_instructions = f"{universal_prompt}\n\nUser Additional Instructions: {custom_instructions}" if custom_instructions else universal_prompt

            if generate_btn:
                # Full Complete Proposal & Workflow generation
                p_bar = st.progress(0.0)
                p_status = st.empty()

                def _progress_cb(msg: str, frac: float):
                    p_bar.progress(frac)
                    p_status.markdown(f"⚙️ **{msg}** ({int(frac * 100)}%)")

                try:
                    engine = WorkflowGeneratorEngine(ai_service=ai_service)
                    cpd = engine.generate_complete_proposal(
                        job_title=effective_title,
                        job_description=jd_text,
                        freelancer_profile=profile,
                        custom_instructions=final_instructions,
                        progress_callback=_progress_cb
                    )
                    p_bar.empty()
                    p_status.empty()

                    if cpd:
                        st.session_state.complete_proposal_data = cpd
                        st.session_state.current_proposal = cpd.cover_letter
                        st.session_state[f"display_proposal_{current_req_id}"] = cpd.cover_letter

                        metadata = {
                            "request_id": current_req_id,
                            "provider": cfg_provider,
                            "model": cfg_model,
                            "category": cpd.metadata.get("archetype", detected_domain),
                            "category_display": cpd.metadata.get("archetype", detected_domain).replace("_", " ").title(),
                            "success": True,
                            "validation_errors": []
                        }
                        st.session_state.last_metadata = metadata

                        # Generate Docx & PDF
                        docx_file = create_proposal_docx(
                            proposal_text=cpd.cover_letter,
                            job_title=effective_title,
                            freelancer_info=profile
                        )
                        st.session_state.last_docx_path = docx_file

                        comp_docx_file = create_complete_proposal_docx(cpd)
                        st.session_state.last_complete_docx_path = comp_docx_file

                        try:
                            pdf_file = create_proposal_pdf(cpd)
                            st.session_state.last_pdf_path = pdf_file
                        except Exception as pdf_err:
                            st.session_state.last_pdf_path = None

                        # Save to proposals database
                        proposal_id = db.save_proposal(
                            job_title=effective_title,
                            job_description=jd_text,
                            generated_proposal=cpd.cover_letter,
                            tone=selected_tone,
                            length=selected_length,
                            model_used=f"{cfg_provider}:{cfg_model}",
                            is_saved=1,
                            docx_path=str(docx_file),
                            proposal_data_json=cpd.to_json()
                        )
                        st.session_state.current_proposal_id = proposal_id

                        # Run completeness validation immediately after generation
                        val_result = ProposalCompletenessValidator.validate(cpd)
                        val_score = val_result["score"]
                        val_errors = val_result["errors"]
                        val_warnings = val_result["warnings"]
                        val_wc_prop = val_result["word_count_proposal"]
                        val_wc_cover = val_result["word_count_cover"]

                        if val_result["is_complete"]:
                            st.success(f"✅ Generated Complete Technical Proposal for **{metadata.get('category_display', detected_domain).upper()}** (Score: {val_score}/100 | Proposal: {val_wc_prop} words | Cover: {val_wc_cover} words)")
                        else:
                            st.warning(f"⚠️ Proposal generated but completeness score is **{val_score}/100**. Review the issues below:")
                            for err in val_errors:
                                st.error(f"  • {err}")
                            for wrn in val_warnings:
                                st.warning(f"  • {wrn}")
                    else:
                        st.error("Failed to generate complete proposal. Please check settings or switch to offline provider.")
                except Exception as e:
                    p_bar.empty()
                    p_status.empty()
                    logger.error(f"Complete proposal generation failed for domain '{detected_domain}': {e}\n{traceback.format_exc()}")
                    st.error(f"Generation error ({type(e).__name__}): {str(e)}")
                    with st.expander("Technical Diagnostic Traceback", expanded=False):
                        st.code(traceback.format_exc())
                    st.session_state.current_proposal = ""
            else:
                # Cover letter only generation (Fast fallback)
                with st.spinner(f"Analyzing requirements for {detected_domain.upper()} domain, matching winning proposals, and drafting tailored cover letter..."):
                    try:
                        generated_proposal, metadata = ai_service.generate_proposal(
                            job_description=jd_text,
                            job_title=effective_title,
                            tone=selected_tone,
                            length=selected_length,
                            custom_instructions=custom_instructions,
                            use_rag=enable_rag
                        )
                        st.session_state.current_proposal = generated_proposal
                        st.session_state.last_metadata = metadata
                        st.session_state[f"display_proposal_{current_req_id}"] = generated_proposal

                        docx_file = create_proposal_docx(
                            proposal_text=generated_proposal,
                            job_title=effective_title,
                            freelancer_info=profile
                        )
                        st.session_state.last_docx_path = docx_file

                        proposal_id = db.save_proposal(
                            job_title=effective_title,
                            job_description=jd_text,
                            generated_proposal=generated_proposal,
                            tone=selected_tone,
                            length=selected_length,
                            model_used=f"{metadata['provider']}:{metadata['model']}",
                            is_saved=1,
                            docx_path=str(docx_file)
                        )
                        st.session_state.current_proposal_id = proposal_id
                        st.success(f"Cover letter generated successfully for **{metadata.get('category_display', detected_domain).upper()}** project! (Request ID: `{current_req_id}`)")
                    except Exception as e:
                        st.session_state.current_proposal = ""
                        st.error(f"Generation error: {str(e)}")

    # Display Generated Proposal & Action Toolbar
    cpd_view: Optional[CompleteProposalData] = st.session_state.get("complete_proposal_data")
    has_output = bool(st.session_state.get("current_proposal") or cpd_view)

    if has_output:
        st.markdown("---")

        # Top Banner showing Dual Outputs
        words_count = len(st.session_state.current_proposal.split()) if st.session_state.current_proposal else 0
        archetype_lbl = (cpd_view.metadata.get("archetype", "General") if cpd_view and cpd_view.metadata else "Standard").replace("_", " ").title()

        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%); color: white; padding: 18px 24px; border-radius: 12px; margin-bottom: 20px; box-shadow: 0 4px 14px rgba(0,0,0,0.15);">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;">
                <div>
                    <span style="background: #2563EB; color: white; padding: 3px 10px; border-radius: 9999px; font-size: 11px; font-weight: 700; text-transform: uppercase;">
                        {'⚡ Dual Output Generated' if cpd_view else '✉️ Cover Letter Generated'}
                    </span>
                    <h3 style="margin: 6px 0 2px 0; color: white; font-size: 19px; font-weight: 800;">
                        {st.session_state.get("current_job_title") or "Technical Client Proposal"}
                    </h3>
                    <p style="margin: 0; color: #94A3B8; font-size: 13px;">
                        Domain: <strong>{archetype_lbl}</strong> | Cover Letter: <strong>{words_count} words</strong>
                        {f' | Technical Proposal: <strong>{len(getattr(cpd_view, "full_proposal_text", "").split())} words</strong> | Workflow: <strong>{len(cpd_view.workflow_nodes)} Nodes</strong>, <strong>{len(cpd_view.execution_phases)} Phases</strong>' if cpd_view else ''}
                    </p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Tabs for comprehensive output navigation
        tab_cover, tab_full_doc, tab_exec, tab_wf, tab_arch, tab_plan, tab_rtm, tab_qa, tab_export = st.tabs([
            "✉️ Output A: Cover Letter",
            "📄 Output B: Full Technical Proposal",
            "🎯 Output C: Executive Scope",
            "🕸️ Interactive Workflow",
            "🏛️ Architecture Blueprint",
            "📋 Execution Plan & Milestones",
            "🎯 Requirements Matrix (RTM)",
            "🛡️ Testing & Rollout Strategy",
            "📥 PDF & DOCX Downloads"
        ])

        # TAB 1: OUTPUT A - UPWORK COVER LETTER
        with tab_cover:
            col_cov_hdr1, col_cov_hdr2 = st.columns([3, 1])
            with col_cov_hdr1:
                st.markdown("**Output A: Concise Upwork Proposal (150–250 words)**")
                st.caption("Personalized cover letter addressing client pain points directly, establishing domain credibility, and posing a technical discovery question.")
            with col_cov_hdr2:
                status_color = "#10B981" if 140 <= words_count <= 280 else ("#F59E0B" if words_count < 140 else "#3B82F6")
                st.markdown(f'<div style="text-align:right;"><span style="background:{status_color}22; color:{status_color}; font-weight:700; padding:4px 10px; border-radius:6px; font-size:12px;">{words_count} words (Target: 150-250)</span></div>', unsafe_allow_html=True)

            req_id = st.session_state.get("current_request_id", "default")
            edited_proposal = st.text_area(
                "Review & refine your cover letter below before submitting:",
                value=st.session_state.current_proposal,
                height=260,
                key=f"display_proposal_{req_id}"
            )
            st.session_state.current_proposal = edited_proposal

            # Action bar for Cover letter
            c_a1, c_a2, c_a3, c_a4 = st.columns(4)
            with c_a1:
                if st.button("💾 Save Edited Cover Letter", use_container_width=True):
                    docx_file = create_proposal_docx(
                        proposal_text=st.session_state.current_proposal,
                        job_title=st.session_state.current_job_title or "Upwork Project",
                        freelancer_info=profile
                    )
                    st.session_state.last_docx_path = docx_file
                    if "current_proposal_id" in st.session_state:
                        db.update_proposal_text(
                            st.session_state.current_proposal_id,
                            st.session_state.current_proposal,
                            str(docx_file)
                        )
                    st.success("Saved edits to database and refreshed Word document!")

            with c_a2:
                if st.session_state.last_docx_path and Path(st.session_state.last_docx_path).exists():
                    with open(st.session_state.last_docx_path, "rb") as f:
                        docx_bytes = f.read()
                    st.download_button(
                        label="📥 Download Cover (.docx)",
                        data=docx_bytes,
                        file_name=Path(st.session_state.last_docx_path).name,
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        use_container_width=True
                    )

            with c_a3:
                if cpd_view and st.session_state.get("last_pdf_path") and Path(st.session_state.last_pdf_path).exists():
                    with open(st.session_state.last_pdf_path, "rb") as f:
                        pdf_bytes = f.read()
                    st.download_button(
                        label="📄 Download Proposal (PDF)",
                        data=pdf_bytes,
                        file_name=Path(st.session_state.last_pdf_path).name,
                        mime="application/pdf",
                        use_container_width=True,
                        type="primary"
                    )

            with c_a4:
                st.info("💡 Copy the cover letter text directly into Upwork message box.")

            # Quality Control Panel
            with st.expander("🔍 Pre-Submission Quality Control Panel", expanded=False):
                eval_result = evaluator.evaluate(
                    job_description=st.session_state.current_jd,
                    proposal_text=st.session_state.current_proposal
                )
                fab_risks = eval_result.get("fabrication_risks", [])
                meta = st.session_state.get("last_metadata", {})
                missing_fields = eval_result.get("missing_fields", meta.get("missing_profile_fields", []))
                budget_alignment = eval_result.get("budget_alignment", meta.get("budget_alignment", {}))
                client_qs = eval_result.get("client_questions", [])

                has_needs_confirmation = "[NEEDS USER CONFIRMATION" in st.session_state.current_proposal
                budget_mismatch_unconfirmed = (
                    budget_alignment.get("has_mismatch") and 
                    budget_alignment.get("mismatch_type") == "above_max" and 
                    not st.session_state.get("confirm_budget_mismatch", False)
                )

                if fab_risks or has_needs_confirmation:
                    qc_status = "NEEDS REVIEW"
                    qc_color = "#F59E0B"
                elif budget_mismatch_unconfirmed:
                    qc_status = "BUDGET MISMATCH"
                    qc_color = "#EF4444"
                elif missing_fields:
                    qc_status = "INCOMPLETE"
                    qc_color = "#EF4444"
                else:
                    qc_status = "READY"
                    qc_color = "#10B981"

                st.markdown(
                    f'<div style="background:{qc_color}22; border:1.5px solid {qc_color}; border-radius:8px; '
                    f'padding:10px 16px; margin-bottom:12px;">'
                    f'<strong style="color:{qc_color}; font-size:15px;">QC STATUS: {qc_status}</strong><br>'
                    f'{"✅ All verified claims checked. Safe to submit." if qc_status == "READY" else "⚠️ Action required: Review the flagged items below before submitting."}'
                    f'</div>',
                    unsafe_allow_html=True
                )

                e_col1, e_col2, e_col3, e_col4, e_col5 = st.columns(5)
                e_col1.metric("Overall Score", f"{eval_result['overall_score']}/100")
                e_col2.metric("JD Relevance", f"{eval_result['relevance_score']}%")
                e_col3.metric("Req. Coverage", f"{eval_result['coverage_score']}%")
                e_col4.metric("Personalization", f"{eval_result['personalization_score']}%")
                e_col5.metric("Word Count", f"{eval_result['word_count']} words")

                if fab_risks:
                    st.error("🚫 **Fabrication Risks Detected:**")
                    for risk in fab_risks:
                        st.markdown(f"- ❌ {risk}")

                if client_qs:
                    st.markdown("**📋 Client Questions Coverage:**")
                    for q in client_qs:
                        answered = q.lower()[:30] in st.session_state.current_proposal.lower()
                        icon = "✅" if answered else "❓"
                        st.markdown(f"{icon} {q}")

                if eval_result["warnings"]:
                    st.warning("⚠️ Improvement Opportunities:\n- " + "\n- ".join(eval_result["warnings"]))
                elif not fab_risks:
                    st.success("✅ Guardrail Check Passed: No generic clichés or fabrication flags found.")

        # TAB 2: FULL TECHNICAL PROPOSAL DOCUMENT
        with tab_full_doc:
            if not cpd_view:
                st.info("Complete Technical Proposal not generated yet. Click '🚀 Generate Complete Proposal' above.")
            else:
                val_res = ProposalCompletenessValidator.validate(cpd_view)
                v_score = val_res["score"]
                v_color = "#10B981" if v_score >= 85 else ("#F59E0B" if v_score >= 65 else "#EF4444")
                v_label = "COMPLETE" if val_res["is_complete"] else "NEEDS REVIEW"
                wc = val_res["word_count_proposal"]
                wc_cover = val_res["word_count_cover"]

                # Header with completeness badge
                st.markdown(f"""
                <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:16px; padding:12px 18px;
                     background:rgba(248,250,252,0.8); border:1px solid rgba(148,163,184,0.25); border-radius:10px;">
                    <div>
                        <span style="font-size:14px; font-weight:800; color:#0F172A;">📄 Complete Technical Proposal Document</span>
                        <span style="margin-left:10px; color:#64748B; font-size:12px;">Cover Letter: {wc_cover} words | Technical Proposal: {wc} words</span>
                    </div>
                    <span style="background:{v_color}22; color:{v_color}; padding:4px 12px; border-radius:20px; font-size:11px;
                          font-weight:800; border:1px solid {v_color}44;">{v_label} — {v_score}/100</span>
                </div>
                """, unsafe_allow_html=True)

                if val_res["errors"]:
                    with st.expander(f"⚠️ {len(val_res['errors'])} Completeness Issue(s) Detected", expanded=False):
                        for err in val_res["errors"]:
                            st.error(f"• {err}")
                        for wrn in val_res["warnings"]:
                            st.warning(f"• {wrn}")

                # Render the full proposal document as rich markdown
                full_text = getattr(cpd_view, "full_proposal_text", "") or cpd_view.build_full_technical_proposal_markdown()
                st.markdown(full_text, unsafe_allow_html=False)

                st.markdown("---")
                col_fp1, col_fp2 = st.columns([1, 3])
                with col_fp1:
                    if st.button("📋 Copy Full Proposal Text", use_container_width=True, key="copy_full_prop"):
                        st.code(full_text, language="text")
                        st.success("Select all text above and copy.")
                with col_fp2:
                    st.info("💡 Send this document to clients as a supplemental technical brief alongside your short Upwork cover letter.")

        # TAB 3: EXECUTIVE SCOPE
        with tab_exec:
            if not cpd_view:
                st.info("Complete Technical Proposal not generated yet. Use the '🚀 Generate Complete Proposal' button above.")
            else:
                st.markdown("### 1. Executive Summary")
                st.markdown(f"""<div style="background:rgba(241,245,249,0.7); border-left:4px solid #0284C7; padding:14px 18px; border-radius:6px; font-size:14.5px; line-height:1.6; margin-bottom:16px;">{cpd_view.executive_summary}</div>""", unsafe_allow_html=True)

                st.markdown("### 2. Problem Statement & Objectives")
                prob_stmt = getattr(cpd_view, "problem_statement", getattr(cpd_view, "understanding_of_requirements", ""))
                st.markdown(f"""<div style="background:rgba(248,250,252,0.7); border:1px solid #E2E8F0; padding:14px 18px; border-radius:6px; font-size:14px; line-height:1.6; margin-bottom:16px;">{prob_stmt}</div>""", unsafe_allow_html=True)

                st.markdown("### 3. Scope of Work")
                scope_stmt = getattr(cpd_view, "scope_of_work", getattr(cpd_view, "proposed_solution", ""))
                st.markdown(f"""<div style="background:rgba(248,250,252,0.7); border:1px solid #E2E8F0; padding:14px 18px; border-radius:6px; font-size:14px; line-height:1.6; margin-bottom:16px;">{scope_stmt}</div>""", unsafe_allow_html=True)

                c_ex1, c_ex2 = st.columns(2)
                with c_ex1:
                    st.markdown("### 4. Technical Assumptions")
                    for a in cpd_view.assumptions:
                        st.markdown(f"• {a}")
                with c_ex2:
                    st.markdown("### 5. Client Questions & Discovery")
                    for q in cpd_view.clarification_questions:
                        st.markdown(f"❓ **{q}**")

        # TAB 3: INTERACTIVE WORKFLOW
        with tab_wf:
            if not cpd_view:
                st.info("Interactive Workflow diagram is generated with the Complete Proposal option.")
            else:
                st.markdown("### 🕸️ Interactive Project Workflow Graph")
                st.caption("Vis.js canvas with interactive drag, zoom, and node click inspection. Color-coded by implementation phase.")

                wf_html = render_interactive_workflow_html(
                    nodes=cpd_view.workflow_nodes,
                    edges=cpd_view.workflow_edges,
                    height=620
                )
                stc.html(wf_html, height=620, scrolling=False)

                st.markdown(f"**Graph Metrics:** {len(cpd_view.workflow_nodes)} Total Nodes | {len(cpd_view.workflow_edges)} State Transitions | Interactive Vis.js Physics Engine")

        # TAB 4: TECHNICAL ARCHITECTURE
        with tab_arch:
            if not cpd_view:
                st.info("Architecture blueprint is generated with the Complete Proposal option.")
            else:
                st.markdown("### 🏛️ Technical Architecture Blueprint")
                if hasattr(cpd_view, "technical_architecture") and cpd_view.technical_architecture:
                    arch = cpd_view.technical_architecture
                    st.markdown(f"**Pattern Type:** `{getattr(arch, 'pattern_type', 'Layered Architecture')}`")
                    st.markdown(getattr(arch, "description", getattr(arch, "overview", "")))

                    m_diagram = getattr(arch, "mermaid_diagram", getattr(arch, "mermaid_syntax", ""))
                    if m_diagram:
                        st.markdown("#### Architecture Data Flow Diagram")
                        mermaid_escaped = str(m_diagram).replace("`", "")
                        html_mermaid = f"""
                        <!DOCTYPE html>
                        <html>
                        <head>
                            <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
                            <script>mermaid.initialize({{startOnLoad:true, theme:'neutral'}});</script>
                        </head>
                        <body style="margin:0; padding:10px; background:#f8fafc; font-family:sans-serif;">
                            <div class="mermaid">
                            {mermaid_escaped}
                            </div>
                        </body>
                        </html>
                        """
                        stc.html(html_mermaid, height=420, scrolling=True)

                    st.markdown("#### Architectural Layer Breakdown")
                    for layer in getattr(arch, "layers", []):
                        l_name = getattr(layer, "layer_name", getattr(layer, "name", "Layer"))
                        l_tech = getattr(layer, "technologies", [])
                        l_tech_str = ", ".join(l_tech) if isinstance(l_tech, list) else str(l_tech)
                        l_desc = getattr(layer, "description", "")
                        l_proto = getattr(layer, "protocol_data_flow", "")
                        st.markdown(f"""
                        <div style="background:white; border:1px solid #E2E8F0; border-left:4px solid #3B82F6; padding:10px 14px; border-radius:6px; margin-bottom:8px;">
                            <div style="font-weight:700; color:#0F172A; font-size:14px;">{l_name}</div>
                            <div style="color:#2563EB; font-size:12px; font-weight:600; margin:2px 0;">Technologies: {l_tech_str}</div>
                            <div style="color:#475569; font-size:13px;">{l_desc}</div>
                            <div style="color:#64748B; font-size:11px; margin-top:2px;">Protocol / Data Flow: <code>{l_proto or 'Internal Pipeline'}</code></div>
                        </div>
                        """, unsafe_allow_html=True)

        # TAB 5: EXECUTION PLAN & MILESTONES
        with tab_plan:
            if not cpd_view:
                st.info("Execution plan is generated with the Complete Proposal option.")
            else:
                st.markdown("### 📋 Implementation Phases & Deliverables")
                phases_list = getattr(cpd_view, "execution_phases", getattr(cpd_view, "execution_plan", []))
                for phase in phases_list:
                    ph_num = getattr(phase, "phase_number", getattr(phase, "phase_id", "1"))
                    ph_name = getattr(phase, "phase_name", "Phase")
                    ph_dur = getattr(phase, "estimated_duration", "")
                    raw_tools = getattr(phase, "tools_and_tech", "")
                    if not raw_tools and hasattr(phase, "technologies_tools"):
                        raw_tools = ", ".join(phase.technologies_tools) if isinstance(phase.technologies_tools, list) else str(phase.technologies_tools)
                    ph_deliv = ", ".join(getattr(phase, "deliverables", []))
                    ph_crit = getattr(phase, "acceptance_criteria", "")

                    st.markdown(f"""
                    <div style="background:white; border:1px solid #E2E8F0; border-left:4px solid #6366F1; border-radius:8px; padding:14px 18px; margin-bottom:12px;">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <h4 style="margin:0; color:#0F172A; font-size:15px;">Phase {ph_num}: {ph_name}</h4>
                            <span style="background:#EEF2FF; color:#4F46E5; font-weight:700; font-size:11px; padding:3px 8px; border-radius:4px;">{ph_dur}</span>
                        </div>
                        <div style="color:#4B5563; font-size:13px; margin:6px 0;"><strong>Tools & Technologies:</strong> {raw_tools}</div>
                        <div style="color:#4B5563; font-size:13px;"><strong>Deliverables:</strong> {ph_deliv}</div>
                        <div style="color:#059669; font-size:12px; margin-top:4px;"><strong>Acceptance Criteria:</strong> {ph_crit}</div>
                    </div>
                    """, unsafe_allow_html=True)

                st.markdown("### ⏱️ Project Timeline & Milestones")
                m_data = []
                for m in cpd_view.milestones:
                    m_data.append({
                        "Milestone": m.milestone_name,
                        "Duration": m.estimated_duration,
                        "Key Output": m.expected_output,
                        "Client Approval": "Required" if m.client_approval_required else "Standard"
                    })
                st.dataframe(m_data, use_container_width=True, hide_index=True)

        # TAB 6: REQUIREMENTS TRACEABILITY MATRIX
        with tab_rtm:
            if not cpd_view:
                st.info("Requirements Traceability Matrix is generated with the Complete Proposal option.")
            else:
                st.markdown("### 🎯 Requirements Traceability Matrix (RTM)")
                st.caption("Demonstrates 100% direct coverage of client specifications to architectural components and deliverables.")
                rtm_rows = []
                matrix_list = getattr(cpd_view, "requirements_traceability", getattr(cpd_view, "requirements_matrix", []))
                for rtm in matrix_list:
                    rtm_rows.append({
                        "JD Requirement": rtm.jd_requirement,
                        "Proposed Solution": rtm.proposed_solution,
                        "Phase": rtm.implementation_phase,
                        "Deliverable": rtm.deliverable,
                        "Acceptance Criteria": rtm.acceptance_criteria
                    })
                st.dataframe(rtm_rows, use_container_width=True, hide_index=True)

        # TAB 7: TESTING & ROLLOUT STRATEGY
        with tab_qa:
            if not cpd_view:
                st.info("Testing & Rollout Strategy is generated with the Complete Proposal option.")
            else:
                st.markdown("### 🛡️ Testing, QA & Validation Strategy")
                st.markdown(f"""<div style="background:rgba(240,253,244,0.7); border:1px solid #BBF7D0; border-left:4px solid #16A34A; padding:14px 18px; border-radius:6px; font-size:14px; line-height:1.6; margin-bottom:16px;">{cpd_view.testing_qa_strategy}</div>""", unsafe_allow_html=True)

                st.markdown("### 🚀 Deployment & Rollout Plan")
                st.markdown(f"""<div style="background:rgba(240,249,255,0.7); border:1px solid #BAE6FD; border-left:4px solid #0284C7; padding:14px 18px; border-radius:6px; font-size:14px; line-height:1.6; margin-bottom:16px;">{cpd_view.deployment_handover_strategy}</div>""", unsafe_allow_html=True)

                st.markdown("### ⚠️ Risk Management & Mitigation Matrix")
                for rk in cpd_view.risks_and_mitigations:
                    st.markdown(f"• {rk}")

        # TAB 8: EXPORT & DOWNLOAD CENTER
        with tab_export:
            st.markdown("### 📥 Client Proposal Download Center")
            st.caption("Export your complete technical proposal and cover letter in professional formats ready for client submission.")

            col_exp1, col_exp2, col_exp3 = st.columns(3)
            with col_exp1:
                st.markdown("#### 📄 Complete Technical Proposal (PDF)")
                st.write("Full multi-page client document with cover page, Executive Summary, Scope, RTM, Architecture, Phases, Milestones, and QA.")
                if cpd_view and st.session_state.get("last_pdf_path") and Path(st.session_state.last_pdf_path).exists():
                    with open(st.session_state.last_pdf_path, "rb") as f:
                        pdf_data = f.read()
                    st.download_button(
                        label="📥 Download Proposal PDF",
                        data=pdf_data,
                        file_name=Path(st.session_state.last_pdf_path).name,
                        mime="application/pdf",
                        use_container_width=True,
                        type="primary"
                    )
                else:
                    if st.button("Generate PDF Now", use_container_width=True):
                        if cpd_view:
                            pdf_p = create_proposal_pdf(cpd_view)
                            st.session_state.last_pdf_path = pdf_p
                            st.rerun()

            with col_exp2:
                st.markdown("#### 📝 Complete Technical Proposal (.docx)")
                st.write("Fully formatted Microsoft Word proposal containing all 15 sections and tables, ready for custom styling or client delivery.")
                if cpd_view and st.session_state.get("last_complete_docx_path") and Path(st.session_state.last_complete_docx_path).exists():
                    with open(st.session_state.last_complete_docx_path, "rb") as f:
                        cdocx_data = f.read()
                    st.download_button(
                        label="📥 Download Full Word (.docx)",
                        data=cdocx_data,
                        file_name=Path(st.session_state.last_complete_docx_path).name,
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        use_container_width=True
                    )
                else:
                    if st.button("Generate Full Word Doc Now", use_container_width=True):
                        if cpd_view:
                            cdocx_p = create_complete_proposal_docx(cpd_view)
                            st.session_state.last_complete_docx_path = cdocx_p
                            st.rerun()

            with col_exp3:
                st.markdown("#### ✉️ Upwork Cover Letter (.docx)")
                st.write("Concise 150-250 word formatted proposal document for direct client upload.")
                if st.session_state.last_docx_path and Path(st.session_state.last_docx_path).exists():
                    with open(st.session_state.last_docx_path, "rb") as f:
                        docx_data = f.read()
                    st.download_button(
                        label="📥 Download Cover Letter (.docx)",
                        data=docx_data,
                        file_name=Path(st.session_state.last_docx_path).name,
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        use_container_width=True
                    )

            if cpd_view:
                st.markdown("---")
                st.markdown("#### 💾 Export Raw Proposal Data (JSON)")
                json_str = cpd_view.to_json(indent=2)
                st.download_button(
                    label="Export Complete Proposal JSON",
                    data=json_str,
                    file_name=f"proposal_{cpd_view.metadata.get('archetype', 'project')}.json",
                    mime="application/json"
                )

        # Developer Debug Panel
        with st.expander("🛠️ Developer Debug Panel", expanded=False):
            meta = st.session_state.get("last_metadata", {})
            col_d1, col_d2 = st.columns(2)
            with col_d1:
                st.markdown(f"**Current Request ID:** `{meta.get('request_id', 'N/A')}`")
                st.markdown(f"**Current JD Character Count:** `{len(st.session_state.current_jd)} chars`")
                st.markdown(f"**First 150 Characters of Current JD:**")
                st.code(st.session_state.current_jd[:150] if st.session_state.current_jd else "None", language="text")
                st.markdown(f"**Detected Job Category:** `{meta.get('category', 'N/A')} ({meta.get('category_display', 'N/A')})`")
                st.markdown(f"**Selected Provider & Model:** `{meta.get('provider', 'N/A')} : {meta.get('model', 'N/A')}`")
            with col_d2:
                st.markdown(f"**Retrieved Portfolio Examples:** `{meta.get('retrieved_examples_count', 0)}` (IDs: `{meta.get('retrieved_job_ids', [])}`)")
                st.markdown(f"**Cached Response Used:** `{meta.get('cached', False)}`")
                st.markdown(f"**Generation Status:** `{'Success' if meta.get('success', False) else 'Error / Incomplete'}`")
                st.markdown(f"**Validation Errors:** `{meta.get('validation_errors', []) or 'None'}`")
                st.markdown(f"**Missing Profile Fields:** `{meta.get('missing_profile_fields', []) or 'None'}`")



# ==============================================================================
# SECTION B2: COMPLETE PROPOSAL & WORKFLOW VISUALIZATION
# ==============================================================================
elif st.session_state.nav_page == "CompleteProposal":
    import json as _json
    import streamlit.components.v1 as _stc

    st.markdown("""
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:6px;">
        <span style="font-size:32px;">🚀</span>
        <div>
            <h2 style="margin:0;font-size:22px;font-weight:800;color:#0F172A;">Complete Proposal & Workflow Visualization</h2>
            <p style="margin:0;color:#64748B;font-size:13px;">Generate a full client-facing technical proposal with interactive workflow diagram, technical architecture, phase execution plan, milestones, and PDF export.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    profile = profile_mgr.get_profile()

    # ---- CSS for this page ----
    st.markdown("""
    <style>
    .cpw-card {
        background: linear-gradient(135deg, rgba(255,255,255,0.03) 0%, rgba(255,255,255,0.01) 100%);
        border: 1px solid rgba(148,163,184,0.18);
        border-radius: 14px;
        padding: 20px 22px;
        margin-bottom: 18px;
    }
    .cpw-section-header {
        font-size:17px; font-weight:800; color:#0F172A; margin:22px 0 8px 0; padding-bottom:8px;
        border-bottom: 2px solid rgba(2,132,199,0.3);
    }
    .cpw-phase-card {
        background: rgba(248,250,252,0.7);
        border: 1px solid rgba(148,163,184,0.25);
        border-left: 4px solid #6366F1;
        border-radius: 8px;
        padding: 14px 18px;
        margin-bottom: 14px;
    }
    .cpw-milestone-card {
        background: rgba(240,249,255,0.6);
        border: 1px solid rgba(186,230,253,0.6);
        border-radius: 10px;
        padding: 14px 18px;
        margin-bottom: 10px;
    }
    .cpw-req-row-alt {
        background: rgba(241,245,249,0.5);
    }
    .cpw-badge {
        display: inline-block;
        padding: 3px 9px;
        border-radius: 9999px;
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .cpw-badge-servicenow { background: #EFF6FF; color: #1D4ED8; border: 1px solid #BFDBFE; }
    .cpw-badge-rag        { background: #F0FDF4; color: #15803D; border: 1px solid #BBF7D0; }
    .cpw-badge-automation  { background: #FFF7ED; color: #C2410C; border: 1px solid #FED7AA; }
    .cpw-badge-general    { background: #F5F3FF; color: #6D28D9; border: 1px solid #DDD6FE; }
    .cpw-arch-layer {
        background: white;
        border: 1px solid rgba(148,163,184,0.2);
        border-radius: 8px;
        padding: 12px 16px;
        margin-bottom: 8px;
        display: flex;
        align-items: flex-start;
        gap: 12px;
    }
    .progress-stage {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 8px 14px;
        border-radius: 8px;
        margin: 4px 0;
        font-size: 13px;
        font-weight: 600;
    }
    .stage-active {
        background: rgba(2,132,199,0.12);
        border: 1px solid rgba(2,132,199,0.4);
        color: #0284C7;
    }
    .stage-pending {
        background: rgba(148,163,184,0.08);
        border: 1px solid rgba(148,163,184,0.2);
        color: #94A3B8;
    }
    .stage-done {
        background: rgba(16,185,129,0.1);
        border: 1px solid rgba(16,185,129,0.3);
        color: #059669;
    }
    </style>
    """, unsafe_allow_html=True)

    # ======================================================================
    # INPUT FORM
    # ======================================================================
    with st.form("complete_proposal_form", clear_on_submit=False):
        st.markdown('<p class="cpw-section-header">📋 Project & Freelancer Input</p>', unsafe_allow_html=True)

        col_f1, col_f2 = st.columns([3, 2])
        with col_f1:
            cpw_job_title = st.text_input(
                "Job Title *",
                value=st.session_state.get("current_job_title", "") or "",
                placeholder="e.g. ServiceNow Developer & ITSM Integration Specialist"
            )
            cpw_jd = st.text_area(
                "Complete Job Description * (paste entire JD here)",
                value=st.session_state.get("current_jd", "") or "",
                height=280,
                placeholder="Paste the full client job description including responsibilities, qualifications, tech stack, and deliverables..."
            )
            col_client1, col_client2 = st.columns(2)
            with col_client1:
                cpw_client_name = st.text_input("Client Name (optional)", placeholder="e.g. John")
            with col_client2:
                cpw_client_company = st.text_input("Client Company (optional)", placeholder="e.g. Acme Corp")

        with col_f2:
            st.markdown("**My Freelancer Context**")
            cpw_skills = st.text_area(
                "My Relevant Skills & Technologies",
                value=profile.get("skills", ""),
                height=100,
                placeholder="e.g. ServiceNow ITSM, Flow Designer, REST APIs, Python, React"
            )
            cpw_portfolio = st.text_input(
                "Portfolio / Upwork Profile URL",
                value=profile.get("upwork_profile_url", "") or profile.get("portfolio_links", ""),
                placeholder="https://www.upwork.com/freelancers/~..."
            )
            col_misc1, col_misc2 = st.columns(2)
            with col_misc1:
                cpw_budget = st.text_input("Project Budget (optional)", placeholder="e.g. $2,000-$5,000")
            with col_misc2:
                cpw_timeline = st.text_input("Expected Timeline (optional)", placeholder="e.g. 4-6 Weeks")
            cpw_instructions = st.text_area(
                "Additional Instructions (optional)",
                height=80,
                placeholder="e.g. Emphasize ServiceNow ATF experience. Include HRSD scope. Propose phased discovery approach."
            )

        st.markdown("")
        generate_complete_btn = st.form_submit_button(
            "⚡ Generate Complete Proposal & Workflow",
            type="primary",
            use_container_width=True
        )

    # ======================================================================
    # GENERATION PIPELINE
    # ======================================================================
    if generate_complete_btn:
        if not cpw_jd or not cpw_jd.strip():
            st.error("Please paste the Job Description before generating the proposal.")
        else:
            st.session_state.complete_proposal_data = None

            cfg_provider = st.session_state.get("cfg_provider", os.getenv("AI_PROVIDER", "offline"))
            cfg_api_key = st.session_state.get("cfg_api_key", os.getenv("OPENAI_API_KEY", ""))
            cfg_base_url = st.session_state.get("cfg_base_url", os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"))
            cfg_model = st.session_state.get("cfg_model", os.getenv("OPENAI_MODEL", "gpt-4o-mini"))
            cfg_temp = float(st.session_state.get("cfg_temp", os.getenv("DEFAULT_TEMPERATURE", "0.7")))

            ai_service_instance = AIService(
                provider=cfg_provider,
                api_key=cfg_api_key,
                base_url=cfg_base_url,
                model_name=cfg_model,
                temperature=cfg_temp,
                profile_manager=profile_mgr,
                retrieval_engine=retrieval_engine
            )

            generator = WorkflowGeneratorEngine(ai_service=ai_service_instance)

            stages = [
                ("Analyzing Job Description & Extracting Requirements...", 0.12),
                ("Mapping Requirements to Technical Solution...", 0.25),
                ("Designing Technical Architecture Layers...", 0.40),
                ("Generating Interactive Workflow Diagram...", 0.55),
                ("Building Detailed Phase-by-Phase Execution Plan...", 0.68),
                ("Composing Milestone Timeline & Deliverables...", 0.78),
                ("Preparing Testing, Deployment & Handover Protocol...", 0.86),
                ("Writing Personalized Upwork Cover Letter...", 0.94),
                ("Finalizing & Validating Complete Proposal...", 1.0),
            ]

            progress_bar = st.progress(0, text="Initializing generation pipeline...")
            stage_placeholder = st.empty()

            def update_progress(label, pct):
                progress_bar.progress(min(pct, 1.0), text=label)
                stage_placeholder.markdown(
                    f'<div class="progress-stage stage-active">⚡ {label}</div>',
                    unsafe_allow_html=True
                )

            try:
                freelancer_profile_for_gen = profile.copy()
                if cpw_skills:
                    freelancer_profile_for_gen["skills"] = cpw_skills
                if cpw_portfolio:
                    freelancer_profile_for_gen["upwork_profile_url"] = cpw_portfolio

                complete_data = generator.generate_complete_proposal(
                    job_title=cpw_job_title.strip() or "Client Project",
                    job_description=cpw_jd.strip(),
                    client_name=cpw_client_name.strip(),
                    client_company=cpw_client_company.strip(),
                    freelancer_profile=freelancer_profile_for_gen,
                    custom_instructions=cpw_instructions.strip(),
                    expected_timeline=cpw_timeline.strip(),
                    project_budget=cpw_budget.strip(),
                    progress_callback=update_progress,
                )

                # Simulate staged progress display
                for label, pct in stages:
                    update_progress(label, pct)

                st.session_state.complete_proposal_data = complete_data

                # Save to proposals DB
                proposal_id = db.save_proposal(
                    job_title=complete_data.job_title,
                    job_description=complete_data.job_description,
                    generated_proposal=complete_data.cover_letter,
                    tone="Professional",
                    length="Detailed",
                    model_used=f"{cfg_provider}:{cfg_model} [Complete Workflow]",
                    is_saved=1,
                    proposal_data_json=complete_data.to_json()
                )
                st.session_state.workflow_proposal_id = proposal_id

                progress_bar.progress(1.0, text="✅ Complete proposal generated successfully!")
                stage_placeholder.markdown(
                    '<div class="progress-stage stage-done">✅ Proposal ready — scroll down to review, explore workflow, and export.</div>',
                    unsafe_allow_html=True
                )
                st.rerun()

            except Exception as gen_err:
                progress_bar.empty()
                stage_placeholder.empty()
                st.error(f"Generation error: {str(gen_err)}")
                st.info("Tip: Ensure your AI provider is correctly configured in Settings or the sidebar. The engine will also work with the Offline generator.")

    # ======================================================================
    # PROPOSAL DISPLAY
    # ======================================================================
    cpd: CompleteProposalData | None = st.session_state.get("complete_proposal_data")
    if cpd:
        st.markdown("---")

        # ---- Top-level Proposal Header & Actions ----
        archetype = cpd.metadata.get("archetype", "general")
        badge_class_map = {
            "servicenow": "cpw-badge-servicenow",
            "ai_rag": "cpw-badge-rag",
            "scraping_automation": "cpw-badge-automation",
        }
        badge_class = badge_class_map.get(archetype, "cpw-badge-general")
        badge_label = {
            "servicenow": "ServiceNow",
            "ai_rag": "AI / RAG",
            "scraping_automation": "Automation",
        }.get(archetype, "Technical")

        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%); border-radius: 16px; padding: 24px 28px; margin-bottom: 20px; border: 1px solid rgba(99,102,241,0.3);">
            <div style="display:flex; align-items:flex-start; justify-content:space-between; flex-wrap:wrap; gap:12px;">
                <div>
                    <span class="cpw-badge {badge_class}" style="margin-bottom:8px; display:inline-block;">{badge_label} Domain</span>
                    <h2 style="margin:6px 0 4px; color:#FFFFFF; font-size:21px; font-weight:800;">{cpd.job_title}</h2>
                    <p style="margin:0; color:#94A3B8; font-size:13px;">Client: {cpd.client_name or 'Hiring Team'} {('| Company: ' + cpd.client_company) if cpd.client_company else ''} | Generated by {cpd.metadata.get('generator', 'engine').replace('_', ' ').title()}</p>
                </div>
                <div style="display:flex; gap:8px; flex-wrap:wrap;">
                    {'<span style="background:rgba(245,158,11,0.2); color:#FCD34D; padding:4px 10px; border-radius:6px; font-size:11px; font-weight:700; border:1px solid rgba(245,158,11,0.4);">Budget: ' + cpd.project_budget + '</span>' if cpd.project_budget else ''}
                    {'<span style="background:rgba(16,185,129,0.2); color:#6EE7B7; padding:4px 10px; border-radius:6px; font-size:11px; font-weight:700; border:1px solid rgba(16,185,129,0.4);">Timeline: ' + cpd.expected_timeline + '</span>' if cpd.expected_timeline else ''}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ---- Export & Action Toolbar ----
        act_col1, act_col2, act_col3, act_col4, act_col5 = st.columns(5)
        with act_col1:
            try:
                pdf_path = create_proposal_pdf(cpd)
                with open(pdf_path, "rb") as f:
                    st.download_button(
                        label="📄 Export PDF",
                        data=f.read(),
                        file_name=pdf_path.name,
                        mime="application/pdf",
                        use_container_width=True,
                        type="primary"
                    )
            except Exception as pdf_err:
                st.button(f"📄 PDF Error", disabled=True, use_container_width=True)
                st.caption(str(pdf_err)[:80])

        with act_col2:
            docx_file = create_proposal_docx(
                proposal_text=cpd.cover_letter or cpd.executive_summary,
                job_title=cpd.job_title,
                freelancer_info=profile
            )
            with open(docx_file, "rb") as f:
                st.download_button(
                    label="📝 Export DOCX",
                    data=f.read(),
                    file_name=docx_file.name,
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True
                )

        with act_col3:
            if st.button("🔄 Regenerate Workflow", use_container_width=True):
                generator_regen = WorkflowGeneratorEngine()
                updated = generator_regen.regenerate_workflow(cpd)
                st.session_state.complete_proposal_data = updated
                st.rerun()

        with act_col4:
            if st.button("✉️ Regen Cover Letter", use_container_width=True):
                generator_regen = WorkflowGeneratorEngine()
                updated = generator_regen.regenerate_cover_letter(cpd)
                st.session_state.complete_proposal_data = updated
                st.rerun()

        with act_col5:
            if st.button("🗑️ Clear Proposal", use_container_width=True):
                st.session_state.complete_proposal_data = None
                st.rerun()

        # ======================================================================
        # SECTIONS: Tab-based layout
        # ======================================================================
        cpw_tab_names = [
            "📋 Proposal Overview",
            "📄 Full Proposal Document",
            "⚡ Interactive Workflow",
            "🏗️ Architecture",
            "📅 Execution Plan",
            "🗓️ Timeline",
            "✉️ Cover Letter",
        ]
        cpw_tabs = st.tabs(cpw_tab_names)

        # ================================================================
        # TAB 1: PROPOSAL OVERVIEW
        # ================================================================
        with cpw_tabs[0]:
            col_ov1, col_ov2 = st.columns([3, 2])

            with col_ov1:
                st.markdown('<p class="cpw-section-header">🎯 Executive Summary</p>', unsafe_allow_html=True)
                st.markdown(cpd.executive_summary or "Not generated.")

                st.markdown('<p class="cpw-section-header">🔍 Understanding Your Requirements</p>', unsafe_allow_html=True)
                st.markdown(cpd.understanding_of_requirements or "Not generated.")

                st.markdown('<p class="cpw-section-header">💡 Proposed Technical Solution</p>', unsafe_allow_html=True)
                st.markdown(cpd.proposed_solution or "Not generated.")

            with col_ov2:
                st.markdown('<p class="cpw-section-header">🎯 Project Objectives</p>', unsafe_allow_html=True)
                if cpd.client_business_objective:
                    st.info(f"**Business Goal:** {cpd.client_business_objective}")
                if cpd.main_technical_problem:
                    st.warning(f"**Core Challenge:** {cpd.main_technical_problem}")

                if cpd.clarification_questions:
                    st.markdown('<p class="cpw-section-header">❓ Technical Clarification Questions</p>', unsafe_allow_html=True)
                    for i, q in enumerate(cpd.clarification_questions, 1):
                        st.markdown(f"**{i}.** {q}")

                if cpd.assumptions:
                    st.markdown('<p class="cpw-section-header">📌 Key Assumptions</p>', unsafe_allow_html=True)
                    for a in cpd.assumptions:
                        st.markdown(f"• {a}")

                if cpd.risks_and_mitigations:
                    st.markdown('<p class="cpw-section-header">⚠️ Risks & Mitigations</p>', unsafe_allow_html=True)
                    for r in cpd.risks_and_mitigations:
                        st.markdown(f"• {r}")

            if cpd.requirements_matrix:
                st.markdown('<p class="cpw-section-header">📊 Requirements Traceability Matrix</p>', unsafe_allow_html=True)
                matrix_data = []
                for r in cpd.requirements_matrix:
                    matrix_data.append({
                        "JD Requirement": r.jd_requirement,
                        "Proposed Solution": r.proposed_solution,
                        "Implementation Phase": r.implementation_phase,
                        "Deliverable": r.deliverable,
                        "Acceptance Criteria": r.acceptance_criteria,
                        "Status": r.status,
                    })
                df_matrix = pd.DataFrame(matrix_data)
                st.dataframe(df_matrix, use_container_width=True, height=min(320, 52 + len(matrix_data)*40))

        # ================================================================
        # TAB 2: FULL PROPOSAL DOCUMENT
        # ================================================================
        with cpw_tabs[1]:
            # Completeness badge
            cpw_val = ProposalCompletenessValidator.validate(cpd)
            cpw_vs = cpw_val["score"]
            cpw_vc = "#10B981" if cpw_vs >= 85 else ("#F59E0B" if cpw_vs >= 65 else "#EF4444")
            cpw_vl = "COMPLETE" if cpw_val["is_complete"] else "NEEDS REVIEW"
            cpw_wc = cpw_val["word_count_proposal"]
            cpw_wc_cl = cpw_val["word_count_cover"]

            st.markdown(f"""
            <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:14px; padding:12px 18px;
                 background:rgba(248,250,252,0.6); border:1px solid rgba(148,163,184,0.2); border-radius:10px;">
                <div>
                    <span style="font-size:14px; font-weight:800; color:#0F172A;">📄 Complete Technical Proposal — Client-Ready Document</span>
                    <span style="display:block; color:#64748B; font-size:12px; margin-top:2px;">Cover Letter: {cpw_wc_cl} words | Technical Proposal: {cpw_wc} words</span>
                </div>
                <span style="background:{cpw_vc}22; color:{cpw_vc}; padding:4px 14px; border-radius:20px; font-size:12px;
                      font-weight:800; border:1px solid {cpw_vc}44;">{cpw_vl} — {cpw_vs}/100</span>
            </div>
            """, unsafe_allow_html=True)

            if cpw_val["errors"]:
                with st.expander(f"⚠️ {len(cpw_val['errors'])} Completeness Issue(s) — Click to expand", expanded=False):
                    for err in cpw_val["errors"]:
                        st.error(f"• {err}")
                    for wrn in cpw_val["warnings"]:
                        st.warning(f"• {wrn}")
            else:
                st.success("✅ All required proposal sections validated successfully.")

            # Render full proposal text
            cpw_full_text = getattr(cpd, "full_proposal_text", "") or cpd.build_full_technical_proposal_markdown()
            st.markdown(cpw_full_text, unsafe_allow_html=False)

            st.markdown("---")
            cpw_fc1, cpw_fc2 = st.columns([1, 3])
            with cpw_fc1:
                if st.button("📋 Copy Full Proposal", use_container_width=True, key="cpw_copy_full"):
                    st.code(cpw_full_text, language="text")
                    st.success("Select all and copy!")
            with cpw_fc2:
                st.info("💡 Paste this document as an attachment, send via email, or share directly with your client alongside the Upwork cover letter.")

        # ================================================================
        # TAB 3: INTERACTIVE WORKFLOW DIAGRAM
        # ================================================================
        with cpw_tabs[2]:
            st.markdown('<p class="cpw-section-header">⚡ Interactive End-to-End Project Workflow</p>', unsafe_allow_html=True)
            st.caption("🖱️ Click any node to view detailed tasks, inputs/outputs, tools, acceptance criteria & risks. Use filters, zoom, and Export PNG buttons in the toolbar.")

            if cpd.workflow_nodes:
                workflow_html = render_interactive_workflow_html(
                    nodes=cpd.workflow_nodes,
                    edges=cpd.workflow_edges,
                    height=680
                )
                stc.html(workflow_html, height=720, scrolling=False)
            else:
                st.info("No workflow nodes were generated. Try clicking 'Regenerate Workflow'.")

            # Node/Edge Summary
            st.markdown("---")
            col_wf1, col_wf2, col_wf3, col_wf4 = st.columns(4)
            col_wf1.metric("Total Workflow Nodes", len(cpd.workflow_nodes))
            col_wf2.metric("Directed Transitions", len(cpd.workflow_edges))
            decision_count = sum(1 for n in cpd.workflow_nodes if n.type == 'decision')
            col_wf3.metric("Decision Gates", decision_count)
            deliverable_count = sum(1 for n in cpd.workflow_nodes if n.type == 'deliverable')
            col_wf4.metric("Key Deliverables", deliverable_count)

        # ================================================================
        # TAB 4: TECHNICAL ARCHITECTURE
        # ================================================================
        with cpw_tabs[3]:
            st.markdown('<p class="cpw-section-header">🏗️ Technical Solution Architecture</p>', unsafe_allow_html=True)

            if cpd.technical_architecture:
                arch = cpd.technical_architecture
                st.markdown(arch.overview or "")

                # Mermaid Architecture Diagram
                if arch.mermaid_syntax:
                    st.markdown('<p class="cpw-section-header" style="font-size:15px;">📐 Architecture Diagram (Mermaid)</p>', unsafe_allow_html=True)
                    st.code(arch.mermaid_syntax, language="mermaid")

                    mermaid_html = f"""
                    <!DOCTYPE html><html><head>
                    <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
                    <style>
                    body {{ background: transparent; margin: 0; }}
                    .mermaid {{ font-family: 'Plus Jakarta Sans', sans-serif; }}
                    .mermaid svg {{ max-width: 100%; }}
                    </style>
                    </head><body>
                    <div class="mermaid">
                    {arch.mermaid_syntax}
                    </div>
                    <script>mermaid.initialize({{ startOnLoad: true, theme: 'base', themeVariables: {{ primaryColor: '#3b82f6', primaryTextColor: '#fff', lineColor: '#38bdf8' }} }});</script>
                    </body></html>
                    """
                    stc.html(mermaid_html, height=520, scrolling=True)

                # Architecture Layers
                if arch.layers:
                    st.markdown('<p class="cpw-section-header" style="font-size:15px;">🏛️ System Architecture Layers</p>', unsafe_allow_html=True)
                    for layer in arch.layers:
                        ln = layer.name
                        ld = layer.description
                        lc = layer.components
                        lt = layer.technologies
                        st.markdown(f"""
                        <div class="cpw-arch-layer">
                            <div style="min-width:140px;">
                                <div style="font-weight:700; color:#1E293B; font-size:13px;">{ln}</div>
                                <div style="font-size:11px; color:#64748B; margin-top:2px;">{', '.join(lt)}</div>
                            </div>
                            <div>
                                <div style="font-size:12px; color:#334155;">{ld}</div>
                                <div style="font-size:11px; color:#64748B; margin-top:4px;">Components: {', '.join(lc)}</div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

                col_arch1, col_arch2 = st.columns(2)
                with col_arch1:
                    if arch.data_flow_description:
                        st.markdown('<p class="cpw-section-header" style="font-size:14px;">🔄 Data Flow</p>', unsafe_allow_html=True)
                        st.markdown(arch.data_flow_description)
                    if arch.security_controls:
                        st.markdown('<p class="cpw-section-header" style="font-size:14px;">🔐 Security Controls</p>', unsafe_allow_html=True)
                        st.markdown(arch.security_controls)

                with col_arch2:
                    if arch.external_dependencies:
                        st.markdown('<p class="cpw-section-header" style="font-size:14px;">🔗 External Dependencies</p>', unsafe_allow_html=True)
                        for d in arch.external_dependencies:
                            st.markdown(f"• {d}")
                    if arch.assumptions:
                        st.markdown('<p class="cpw-section-header" style="font-size:14px;">📌 Architecture Assumptions</p>', unsafe_allow_html=True)
                        for a in arch.assumptions:
                            st.markdown(f"• {a}")
            else:
                st.info("Technical architecture not generated. Try clicking 'Regenerate Architecture'.")

        # ================================================================
        # TAB 5: DETAILED EXECUTION PLAN
        # ================================================================
        with cpw_tabs[4]:
            st.markdown('<p class="cpw-section-header">📅 Phase-by-Phase Implementation Plan</p>', unsafe_allow_html=True)

            if cpd.execution_plan:
                for phase in cpd.execution_plan:
                    pn = phase.phase_name
                    po = phase.objective
                    pt = phase.tasks
                    ptech = phase.technologies_tools
                    pdel = phase.deliverables
                    pac = phase.acceptance_criteria
                    pdur = phase.estimated_duration
                    papp = phase.implementation_approach
                    prisk = phase.risks_mitigation

                    with st.expander(f"**{pn}** {'— ' + pdur if pdur else ''}", expanded=False):
                        if po:
                            st.info(f"**🎯 Objective:** {po}")

                        ep_col1, ep_col2 = st.columns([2, 1])
                        with ep_col1:
                            if pt:
                                st.markdown("**🔧 Tasks & Subtasks:**")
                                for t in pt:
                                    st.markdown(f"  • {t}")
                            if papp:
                                st.markdown(f"**💡 Implementation Approach:** {papp}")
                        with ep_col2:
                            if ptech:
                                st.markdown("**⚙️ Technologies & Tools:**")
                                st.markdown(", ".join([f"`{t}`" for t in ptech]))
                            if pdel:
                                st.markdown("**📦 Key Deliverables:**")
                                for d in pdel:
                                    st.markdown(f"  ✅ {d}")
                            if pac:
                                st.success(f"**Acceptance Criteria:** {pac}")
                            if prisk:
                                st.warning(f"**Risks:** {prisk}")
            else:
                st.info("Execution plan not available.")

            # Testing & Deployment
            st.markdown("---")
            col_tq1, col_tq2 = st.columns(2)
            with col_tq1:
                if cpd.testing_qa_strategy:
                    st.markdown('<p class="cpw-section-header">🧪 Testing & QA Strategy</p>', unsafe_allow_html=True)
                    st.markdown(cpd.testing_qa_strategy)
            with col_tq2:
                if cpd.deployment_handover_strategy:
                    st.markdown('<p class="cpw-section-header">🚀 Deployment & Handover</p>', unsafe_allow_html=True)
                    st.markdown(cpd.deployment_handover_strategy)

        # ================================================================
        # TAB 6: MILESTONE TIMELINE
        # ================================================================
        with cpw_tabs[5]:
            st.markdown('<p class="cpw-section-header">🗓️ Milestone-Based Project Timeline</p>', unsafe_allow_html=True)
            st.caption("Preliminary timeline — subject to detailed scope confirmation and client discovery.")

            if cpd.milestones:
                for idx_m, m in enumerate(cpd.milestones):
                    mn = m.milestone_name
                    mt = m.tasks_included
                    md = m.estimated_duration
                    mdep = m.dependencies
                    mo = m.expected_output
                    mar = m.client_approval_required

                    # Allow editing milestone duration
                    with st.container():
                        ms_col1, ms_col2 = st.columns([3, 1])
                        with ms_col1:
                            st.markdown(f"""
                            <div class="cpw-milestone-card">
                                <div style="font-weight:800; color:#0F172A; font-size:14px; margin-bottom:6px;">{'🏁' if idx_m == len(cpd.milestones)-1 else '⏱️'} {mn}</div>
                                <div style="font-size:12px; color:#334155; margin-bottom:4px;">{'• '.join([''] + mt)}</div>
                                <div style="font-size:12px; color:#64748B;">📦 <strong>Output:</strong> {mo}</div>
                                {'<div style="font-size:11px; color:#6366F1; margin-top:4px;">🔒 Client Approval Gate Required</div>' if mar else ''}
                            </div>
                            """, unsafe_allow_html=True)
                        with ms_col2:
                            new_dur = st.text_input(
                                f"Duration",
                                value=md,
                                key=f"ms_dur_{idx_m}",
                                label_visibility="visible"
                            )
                            if new_dur != md:
                                m.estimated_duration = new_dur

                # Gantt-style visual timeline
                st.markdown("---")
                st.markdown('<p class="cpw-section-header" style="font-size:14px;">📊 Visual Timeline Overview</p>', unsafe_allow_html=True)
                timeline_data = []
                for idx_m, m in enumerate(cpd.milestones):
                    mn = m.milestone_name
                    md = m.estimated_duration
                    timeline_data.append({"Milestone": mn, "Estimated Duration": md})
                st.dataframe(pd.DataFrame(timeline_data), use_container_width=True, hide_index=True)
            else:
                st.info("Milestone timeline not available.")

        # ================================================================
        # TAB 7: COVER LETTER
        # ================================================================
        with cpw_tabs[6]:
            st.markdown('<p class="cpw-section-header">✉️ Personalized Upwork Cover Letter</p>', unsafe_allow_html=True)
            st.caption("Edit directly below. This is the opening message for your Upwork application.")

            edited_cover = st.text_area(
                "Cover Letter (Editable)",
                value=cpd.cover_letter or "",
                height=380,
                key="cpw_cover_letter_editor"
            )
            if edited_cover != cpd.cover_letter:
                cpd.cover_letter = edited_cover
                st.session_state.complete_proposal_data = cpd

            col_cl1, col_cl2, col_cl3 = st.columns([1, 1, 2])
            with col_cl1:
                if st.button("📋 Copy to Clipboard", use_container_width=True):
                    st.code(cpd.cover_letter or "", language="text")
                    st.success("Cover letter shown above — select all and copy.")

            with col_cl2:
                if st.button("💾 Save Edits", use_container_width=True):
                    if st.session_state.get("workflow_proposal_id"):
                        db.update_proposal_full(
                            proposal_id=st.session_state.workflow_proposal_id,
                            generated_proposal=cpd.cover_letter,
                            proposal_data_json=cpd.to_json()
                        )
                    st.success("Saved!")

# ==============================================================================
# SECTION C: MY PROFILE
# ==============================================================================
elif st.session_state.nav_page == "Profile":
    st.subheader("👤 Freelancer Verified Profile")
    st.caption("Your verified skills, achievements, and past projects are stored in SQLite and automatically injected into generated proposals.")

    profile = profile_mgr.get_profile()

    # Warn user if profile is still blank
    is_empty = (
        profile_mgr.is_profile_empty()
        if hasattr(profile_mgr, "is_profile_empty")
        else (not profile.get("name", "").strip() and not profile.get("skills", "").strip())
    )
    if is_empty:
        st.warning(
            "⚠️ **Your profile is empty.** Fill in your real skills and experience below or import from your Upwork profile. "
            "The AI will not fabricate credentials — it can only use what you enter here."
        )

    # --------------------------------------------------------------------------
    # Upwork Profile Import Feature
    # --------------------------------------------------------------------------
    with st.expander("🌐 Import Profile from Upwork", expanded=is_empty or "imported_profile_staging" in st.session_state):
        st.markdown(
            "Provide your public Upwork profile URL to automatically import your verified skills, title, "
            "hourly rate, work experience, certifications, client feedback, and achievements."
        )
        col_url, col_import_btn = st.columns([3, 1])
        with col_url:
            upwork_url_input = st.text_input(
                "Upwork Profile URL",
                value=profile.get("upwork_profile_url", ""),
                placeholder="https://www.upwork.com/freelancers/~0123456789abcdef",
                help="Enter your public Upwork profile link (e.g. https://www.upwork.com/freelancers/~... or https://www.upwork.com/fl/...)",
                key="upwork_profile_url_input"
            )
        with col_import_btn:
            st.write("")
            st.write("")
            import_btn = st.button("📥 Import Profile", type="primary", use_container_width=True)

        if import_btn:
            if not upwork_url_input.strip():
                st.warning("Please provide an Upwork profile URL.")
            else:
                with st.spinner("Connecting to Upwork and extracting public profile details..."):
                    fetch_res = UpworkProfileImporter.fetch_profile_url(upwork_url_input.strip())
                if fetch_res.get("success"):
                    st.session_state["imported_profile_staging"] = fetch_res.get("profile_data", {})
                    st.session_state["import_status"] = "success"
                    st.session_state["import_msg"] = "✅ Successfully extracted public profile data! Review and confirm below."
                    st.rerun()
                else:
                    st.session_state["import_status"] = fetch_res.get("status", "error")
                    st.session_state["import_msg"] = fetch_res.get("error_message", "Could not retrieve profile.")

        # Show status messages and automated bot protection notice
        if st.session_state.get("import_status") == "success":
            st.success(st.session_state.get("import_msg", "Profile retrieved!"))
        elif st.session_state.get("import_status"):
            status_val = st.session_state.get("import_status")
            err_msg = st.session_state.get("import_msg", "")
            if status_val == "bot_protection":
                st.warning(
                    f"🛡️ **Anti-Bot Challenge Detected:** {err_msg}\n\n"
                    "Upwork's automated protection (Cloudflare) restricts direct backend scraping. "
                    "**Use the manual fallback below to paste your profile text or HTML directly.**"
                )
            elif status_val == "login_required":
                st.warning(
                    f"🔒 **Authentication / Private Profile:** {err_msg}\n\n"
                    "This Upwork profile is private or requires login. "
                    "**Use the manual fallback below to paste your profile text directly.**"
                )
            elif status_val == "access_restricted":
                st.warning(
                    f"🚫 **Access Restricted (HTTP 403):** {err_msg}\n\n"
                    "Upwork blocked automated server requests. "
                    "**Use the manual fallback below to paste your profile text directly.**"
                )
            elif status_val == "invalid_url":
                st.error(f"❌ **Invalid URL:** {err_msg}")
            else:
                st.error(f"⚠️ **Import Notice:** {err_msg}")

        # Manual Fallback Option (Always available, expanded if scraping was restricted)
        show_fallback = st.session_state.get("import_status") in ["bot_protection", "access_restricted", "login_required"]
        with st.expander("📋 Manual Fallback: Paste Profile Text or HTML", expanded=show_fallback):
            st.markdown(
                "Copy your profile content from your Upwork profile page (Name, Title, Overview, Skills, "
                "Work History, Feedback, Certifications) and paste it below. "
                "Our parser extracts all verified fields without inventing any missing information."
            )
            pasted_text = st.text_area(
                "Paste Profile Text or HTML",
                height=130,
                placeholder="Paste your copied Upwork profile text or page source here...",
                key="manual_fallback_text"
            )
            if st.button("⚙️ Parse Pasted Profile", key="btn_parse_pasted_profile"):
                if not pasted_text.strip():
                    st.warning("Please paste your profile text or HTML first.")
                else:
                    parsed_data = UpworkProfileImporter.parse_profile_text(
                        pasted_text,
                        source_url=upwork_url_input.strip() if upwork_url_input else profile.get("upwork_profile_url", "")
                    )
                    st.session_state["imported_profile_staging"] = parsed_data
                    st.session_state["import_status"] = "success"
                    st.session_state["import_msg"] = "✅ Successfully parsed pasted profile! Review and confirm your information below."
                    st.rerun()

        # Staging & Review Screen: Review, edit, and confirm before saving
        if "imported_profile_staging" in st.session_state and st.session_state["imported_profile_staging"]:
            st.markdown("---")
            st.markdown("#### 🔍 Review, Edit & Confirm Imported Profile")
            st.info(
                "Review the extracted information below. Note that missing fields are strictly left empty "
                "and will **never** be fabricated. You can edit any field before saving to your profile database."
            )
            staging = st.session_state["imported_profile_staging"]
            with st.form("staging_review_form"):
                sc1, sc2 = st.columns(2)
                with sc1:
                    stg_name = st.text_input("Name", value=staging.get("name", profile.get("name", "")))
                    stg_title = st.text_input("Title / Headline", value=staging.get("title", profile.get("title", "")))
                    stg_years = st.number_input(
                        "Years of Experience", min_value=0.0, max_value=40.0,
                        value=float(staging.get("years_experience", profile.get("years_experience", 0.0))),
                        step=0.5
                    )
                    stg_rate = st.text_input("Hourly Rate", value=staging.get("hourly_rate", profile.get("hourly_rate", "")))
                    stg_skills = st.text_area("Skills (comma-separated)", value=staging.get("skills", profile.get("skills", "")), height=80)
                with sc2:
                    stg_portfolio = st.text_input("Portfolio / GitHub Links", value=staging.get("portfolio_links", profile.get("portfolio_links", "")))
                    stg_achievements = st.text_area("Verified Achievements (JSS, Badges)", value=staging.get("verified_achievements", profile.get("verified_achievements", "")), height=80)
                    stg_certs = st.text_input("Certifications", value=staging.get("certifications", profile.get("certifications", "")))
                    stg_url = st.text_input("Upwork Profile URL", value=staging.get("upwork_profile_url", upwork_url_input or profile.get("upwork_profile_url", "")))

                stg_overview = st.text_area("Overview / Summary", value=staging.get("overview", profile.get("overview", "")), height=100)
                stg_work = st.text_area("Employment / Work History", value=staging.get("work_experience", profile.get("work_experience", "")), height=80)
                stg_projects = st.text_area("Completed Projects", value=staging.get("previous_projects", profile.get("previous_projects", "")), height=80)
                stg_feedback = st.text_area("Client Feedback & Reviews", value=staging.get("client_feedback", profile.get("client_feedback", "")), height=80)

                col_save_stg, col_discard_stg = st.columns([2, 1])
                with col_save_stg:
                    confirm_stg_btn = st.form_submit_button("💾 Confirm & Save to Profile Database", type="primary", use_container_width=True)
                with col_discard_stg:
                    discard_stg_btn = st.form_submit_button("❌ Discard Staged Data", use_container_width=True)

                if confirm_stg_btn:
                    save_payload = {
                        "name": stg_name.strip(),
                        "title": stg_title.strip(),
                        "skills": stg_skills.strip(),
                        "years_experience": stg_years,
                        "technical_expertise": (stg_overview[:300].strip() if stg_overview else profile.get("technical_expertise", "")),
                        "previous_projects": stg_projects.strip(),
                        "portfolio_links": stg_portfolio.strip(),
                        "verified_achievements": stg_achievements.strip(),
                        "preferred_style": profile.get("preferred_style", "Professional and concise"),
                        "hourly_rate": stg_rate.strip(),
                        "availability": profile.get("availability", ""),
                        "platform_access": profile.get("platform_access", ""),
                        "certifications": stg_certs.strip(),
                        "work_experience": stg_work.strip(),
                        "technologies_cannot_use": profile.get("technologies_cannot_use", ""),
                        "timezone": profile.get("timezone", ""),
                        "communication_prefs": profile.get("communication_prefs", ""),
                        "verification_status": profile.get("verification_status", "{}"),
                        "upwork_profile_url": stg_url.strip(),
                        "client_feedback": stg_feedback.strip(),
                    }
                    profile_mgr.update_profile(save_payload)
                    del st.session_state["imported_profile_staging"]
                    st.session_state.pop("import_status", None)
                    st.session_state.pop("import_msg", None)
                    st.success("🎉 Profile updated and saved in SQLite database! All future proposals will automatically use your verified credentials.")
                    st.rerun()

                if discard_stg_btn:
                    del st.session_state["imported_profile_staging"]
                    st.session_state.pop("import_status", None)
                    st.session_state.pop("import_msg", None)
                    st.rerun()

    st.markdown("### ✏️ Manual Profile Editor")
    with st.form("profile_form"):
        col_p1, col_p2 = st.columns(2)
        with col_p1:
            name = st.text_input("Full Name *", value=profile.get("name", ""),
                                  placeholder="e.g. Jane Smith")
            title = st.text_input("Professional Title *", value=profile.get("title", ""),
                                   placeholder="e.g. Senior Python & WordPress Developer")
            years_exp = st.number_input(
                "Years of Professional Experience *",
                min_value=0.0, max_value=40.0,
                value=float(profile.get("years_experience", 0.0)), step=0.5,
                help="Enter 0 if you prefer not to state years in proposals."
            )
            skills = st.text_area(
                "Verified Technical Skills (comma-separated) *",
                value=profile.get("skills", ""),
                height=90,
                placeholder="e.g. WordPress, Python, FastAPI, PostgreSQL",
                help="Enter only technologies you have genuinely used."
            )
            hourly_rate = st.text_input(
                "Hourly Rate (used verbatim in proposals)",
                value=profile.get("hourly_rate", ""),
                placeholder="Enter your real hourly rate, e.g. $50/hr (leave blank if unconfirmed)",
                help="If blank, the AI will output [NEEDS USER CONFIRMATION] for rate questions."
            )

        with col_p2:
            portfolio = st.text_input(
                "Portfolio / GitHub / Live Links",
                value=profile.get("portfolio_links", ""),
                placeholder="Enter your verified portfolio or GitHub link (leave blank if none)"
            )
            achievements = st.text_area(
                "Verified Achievements & Social Proof",
                value=profile.get("verified_achievements", ""),
                height=80,
                placeholder="e.g. Top Rated Freelancer, 100% JSS, 20 completed projects"
            )
            certifications = st.text_area(
                "Certifications (leave blank if none)",
                value=profile.get("certifications", ""),
                height=60,
                placeholder="e.g. AWS Certified Developer, Google Analytics, none"
            )
            availability = st.text_input(
                "Weekly Availability & Start Date",
                value=profile.get("availability", ""),
                placeholder="e.g. 20 hrs/week, available immediately",
                help="If blank, the AI will output [NEEDS USER CONFIRMATION] for availability questions."
            )
            preferred_style = st.text_input(
                "Preferred Proposal Style",
                value=profile.get("preferred_style", "Professional and concise"),
                placeholder="e.g. Problem-first, concise, no bullet spam"
            )

        platform_access = st.text_area(
            "Platform / Software / Account Access (crucial for TradeStation, trading, broker jobs)",
            value=profile.get("platform_access", ""),
            height=70,
            placeholder=(
                "e.g. TradeStation Desktop v10.0, EasyLanguage, SIM account active — "
                "or leave blank if you do not have these."
            ),
            help=(
                "Only enter platforms/software you actually have access to. "
                "If blank, the AI will NOT claim access to TradeStation, SIM, broker accounts, or market data."
            )
        )

        expertise = st.text_area(
            "Core Technical Expertise & Specialisations",
            value=profile.get("technical_expertise", ""),
            height=70,
            placeholder="e.g. WordPress custom development, REST APIs, data pipelines"
        )

        projects = st.text_area(
            "Key Previous Projects & Proof Points (include real metrics)",
            value=profile.get("previous_projects", ""),
            height=130,
            placeholder=(
                "1. E-commerce store on WooCommerce for a fashion brand (2024).\n"
                "2. Python automation pipeline for Excel reporting (saved 8 hrs/week).\n"
                "Enter real projects only — the AI will use these verbatim."
            ),
            help="The AI weaves these into proposals without inventing additional results or clients."
        )

        work_experience = st.text_area(
            "Work Experience (employment history)",
            value=profile.get("work_experience", ""),
            height=90,
            placeholder=(
                "e.g.\n"
                "- Software Engineer @ Acme Corp (2021–2023)\n"
                "- Freelance WordPress Developer (2019–2021)"
            ),
            help="Used only if explicitly verified here. Leave blank rather than guessing."
        )

        client_feedback = st.text_area(
            "Public Client Feedback & Work History (from Upwork)",
            value=profile.get("client_feedback", ""),
            height=80,
            placeholder=(
                "e.g. 5.0 Star Client Review: 'Outstanding developer, fast turnaround on our Python backend!'"
            ),
            help="Real client feedback imported or verified. The AI will never fabricate feedback or ratings."
        )

        technologies_cannot_use = st.text_input(
            "Technologies You CANNOT or Do NOT Work With (comma-separated)",
            value=profile.get("technologies_cannot_use", ""),
            placeholder="e.g. WordPress, PHP, TradeStation, Ruby",
            help="The AI will NEVER claim experience with these, and any mention will be flagged for review."
        )

        col_tz, col_comm, col_upw = st.columns(3)
        with col_tz:
            timezone = st.text_input(
                "Timezone & Working Hours",
                value=profile.get("timezone", ""),
                placeholder="e.g. UTC+5 (PKT), Mon–Fri 9 AM–6 PM"
            )
        with col_comm:
            communication_prefs = st.text_input(
                "Communication Preferences",
                value=profile.get("communication_prefs", ""),
                placeholder="e.g. Slack, Loom video updates, daily standups"
            )
        with col_upw:
            upwork_url = st.text_input(
                "Upwork Profile URL",
                value=profile.get("upwork_profile_url", ""),
                placeholder="https://www.upwork.com/freelancers/~..."
            )

        save_profile_btn = st.form_submit_button("💾 Save Profile Updates", type="primary")

        if save_profile_btn:
            profile_data = {
                "name": name,
                "title": title,
                "years_experience": years_exp,
                "skills": skills,
                "portfolio_links": portfolio,
                "verified_achievements": achievements,
                "preferred_style": preferred_style,
                "technical_expertise": expertise,
                "previous_projects": projects,
                "hourly_rate": hourly_rate,
                "availability": availability,
                "platform_access": platform_access,
                "certifications": certifications,
                "work_experience": work_experience,
                "technologies_cannot_use": technologies_cannot_use,
                "timezone": timezone,
                "communication_prefs": communication_prefs,
                "upwork_profile_url": upwork_url,
                "client_feedback": client_feedback,
            }
            profile_mgr.update_profile(profile_data)
            st.success("✅ Profile saved! Your verified credentials will be used for all future proposals.")
            st.info(
                "💡 Tip: The more complete your profile, the fewer [NEEDS USER CONFIRMATION] placeholders "
                "will appear in generated proposals."
            )


# ==============================================================================
# SECTION D: PROPOSAL DATASET MANAGEMENT
# ==============================================================================
elif st.session_state.nav_page == "Dataset":
    st.subheader("📁 Proposal Dataset Management")
    st.caption("Upload and curate winning proposals. Only **approved** examples are retrieved for RAG and used for model fine-tuning.")

    tab_view, tab_upload_csv, tab_add_single = st.tabs([
        "📚 View & Filter Examples",
        "📤 Bulk Upload CSV",
        "➕ Add Single Example"
    ])

    with tab_view:
        # Filter controls
        f_col1, f_col2, f_col3 = st.columns([2, 2, 2])
        with f_col1:
            status_filter = st.selectbox("Filter by Status", ["All", "approved", "rejected", "pending"], index=0)
        with f_col2:
            cat_filter = st.selectbox("Filter by Category", ["All"] + SUPPORTED_CATEGORIES, index=0)
        with f_col3:
            # Export CSV Button
            csv_export = dataset_mgr.export_to_csv(status=None if status_filter == "All" else status_filter)
            st.download_button(
                label="📥 Export Dataset as CSV",
                data=csv_export,
                file_name="upwork_proposal_dataset.csv",
                mime="text/csv",
                use_container_width=True
            )

        examples = dataset_mgr.get_all_examples(status=None if status_filter == "All" else status_filter)
        if cat_filter != "All":
            examples = [ex for ex in examples if ex.get("category") == cat_filter]

        st.write(f"Showing **{len(examples)}** dataset examples:")

        if not examples:
            st.info("No examples found matching criteria.")
        else:
            for ex in examples:
                status_color = "status-approved" if ex["status"] == "approved" else "status-rejected" if ex["status"] == "rejected" else "status-pending"
                header_title = f"{ex['job_id']} | {ex['category']} | Status: {ex['status'].upper()}"
                
                with st.expander(header_title):
                    st.markdown(f"**Job ID:** `{ex['job_id']}` | **Category:** `{ex['category']}` | <span class='{status_color}'>{ex['status'].upper()}</span>", unsafe_allow_html=True)
                    st.markdown(f"**Job Description:**\n{ex['job_description']}")
                    st.markdown(f"**Freelancer Angle / Experience:**\n{ex['relevant_experience']}")
                    st.markdown(f"**Approved Proposal:**\n{ex['good_proposal']}")

                    c_act1, c_act2, c_act3 = st.columns([2, 2, 2])
                    with c_act1:
                        new_status = st.selectbox(
                            "Update Status",
                            ["approved", "rejected", "pending"],
                            index=["approved", "rejected", "pending"].index(ex["status"]),
                            key=f"status_sel_{ex['id']}"
                        )
                        if new_status != ex["status"]:
                            dataset_mgr.update_example_status(ex["id"], new_status)
                            st.success(f"Status updated to {new_status}!")
                            st.rerun()
                    with c_act3:
                        if st.button("🗑️ Delete Example", key=f"del_ex_{ex['id']}"):
                            dataset_mgr.delete_example(ex["id"])
                            st.success(f"Example {ex['job_id']} deleted.")
                            st.rerun()

    with tab_upload_csv:
        st.markdown("#### Upload CSV Dataset")
        st.markdown("""
        The CSV file must contain the following columns:
        - `job_id`: Unique identifier (e.g. `JOB-101`)
        - `category`: Category (e.g. `Python`, `AI / Machine Learning`, `Web Development`)
        - `job_description`: Full Upwork job description text
        - `relevant_experience`: Freelancer skills and past experience angle
        - `good_proposal`: Winning proposal text
        """)

        uploaded_csv = st.file_uploader("Select CSV file", type=["csv"], key="csv_bulk_upload")
        default_import_status = st.selectbox("Default status for imported proposals", ["approved", "pending"], index=0)

        if uploaded_csv is not None:
            if st.button("Import & Validate CSV", type="primary"):
                with st.spinner("Validating and importing dataset..."):
                    success_count, errors = dataset_mgr.import_csv(uploaded_csv, default_status=default_import_status)
                    if success_count > 0:
                        st.success(f"Successfully imported {success_count} proposal examples into database!")
                    if errors:
                        st.warning("Import notices/errors:\n- " + "\n- ".join(errors))
                    st.rerun()

    with tab_add_single:
        st.markdown("#### Add Individual Proposal Example")
        with st.form("single_example_form"):
            col_s1, col_s2 = st.columns(2)
            with col_s1:
                new_job_id = st.text_input("Job ID", value=f"JOB-{db.get_dataset_count() + 1:04d}")
                new_category = st.selectbox("Category", SUPPORTED_CATEGORIES)
                new_status = st.selectbox("Status", ["approved", "pending", "rejected"], index=0)
            with col_s2:
                new_exp = st.text_area("Relevant Experience Angle", height=120, placeholder="e.g. 5 years building Playwright crawlers...")

            new_jd = st.text_area("Job Description *", height=150, placeholder="Paste the job description...")
            new_proposal = st.text_area("Good / Winning Proposal *", height=200, placeholder="Paste the proposal text...")

            submit_single = st.form_submit_button("Add to Dataset", type="primary")

            if submit_single:
                if not new_jd or not new_proposal:
                    st.error("Job Description and Proposal fields are required.")
                else:
                    dataset_mgr.import_single_example(
                        job_id=new_job_id,
                        category=new_category,
                        job_description=new_jd,
                        relevant_experience=new_exp,
                        good_proposal=new_proposal,
                        status=new_status
                    )
                    st.success(f"Example {new_job_id} successfully added to database!")
                    st.rerun()


# ==============================================================================
# SECTION E: MODEL STUDIO & SETTINGS
# ==============================================================================
elif st.session_state.nav_page == "Settings":
    st.subheader("⚙️ AI Model Studio & Provider Settings")
    st.caption("Configure your AI inference engine, test connectivity, prepare LoRA fine-tuning datasets, or test model comparisons.")

    tab_provider, tab_finetune, tab_compare = st.tabs([
        "🔌 AI Provider Configuration",
        "🎯 LoRA Fine-Tuning Studio",
        "⚖️ Model Evaluation & Comparison"
    ])

    with tab_provider:
        st.markdown("#### Select Inference Provider")

        current_provider = st.session_state.get("cfg_provider", os.getenv("AI_PROVIDER", "offline"))
        provider_options = [
            "offline",
            "openai_compatible",
            "ollama",
            "huggingface"
        ]
        provider_labels = {
            "offline": "Offline Intelligent Generator (100% Free, Zero-Cost, No GPU or Key Needed)",
            "openai_compatible": "OpenAI-Compatible API (OpenAI, Groq, OpenRouter, Together AI, vLLM)",
            "ollama": "Local Ollama Instance (e.g. http://localhost:11434/v1)",
            "huggingface": "Local Hugging Face Transformers Pipeline"
        }

        selected_provider = st.selectbox(
            "Active AI Engine",
            provider_options,
            index=provider_options.index(current_provider) if current_provider in provider_options else 0,
            format_func=lambda x: provider_labels.get(x, x)
        )
        st.session_state.cfg_provider = selected_provider

        st.markdown("---")

        if selected_provider == "offline":
            st.info("""
            **Offline Generator Selected:**
            - **Cost:** $0.00 (No credit card or paid API required)
            - **Hardware Requirements:** Runs on standard Windows CPU
            - **Privacy:** 100% local, no data leaves your computer
            - **Logic:** Extracts pain points, matches verified profile skills & projects, uses 5-point proposal blueprint with anti-hallucination guardrails.
            """)
        elif selected_provider == "openai_compatible":
            st.markdown("##### OpenAI-Compatible Endpoint Settings")
            api_key = st.text_input(
                "API Key *",
                value=st.session_state.get("cfg_api_key", os.getenv("OPENAI_API_KEY", "")),
                type="password",
                help="Your API key from OpenAI, Groq, OpenRouter, or other provider."
            )
            st.session_state.cfg_api_key = api_key

            col_o1, col_o2 = st.columns(2)
            with col_o1:
                base_url = st.text_input(
                    "Base URL",
                    value=st.session_state.get("cfg_base_url", os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")),
                    help="Default: https://api.openai.com/v1. For Groq: https://api.groq.com/openai/v1"
                )
                st.session_state.cfg_base_url = base_url
            with col_o2:
                model_name = st.text_input(
                    "Model Name",
                    value=st.session_state.get("cfg_model", os.getenv("OPENAI_MODEL", "gpt-4o-mini")),
                    help="e.g. gpt-4o-mini, gpt-4o, llama-3.3-70b-versatile"
                )
                st.session_state.cfg_model = model_name
        elif selected_provider == "ollama":
            st.markdown("##### Ollama Local Server Settings")
            col_ol1, col_ol2 = st.columns(2)
            with col_ol1:
                base_url = st.text_input(
                    "Ollama Base URL",
                    value=st.session_state.get("cfg_base_url", os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"))
                )
                st.session_state.cfg_base_url = base_url
            with col_ol2:
                model_name = st.text_input(
                    "Ollama Model Name",
                    value=st.session_state.get("cfg_model", os.getenv("OLLAMA_MODEL", "llama3.2:latest"))
                )
                st.session_state.cfg_model = model_name
        elif selected_provider == "huggingface":
            st.markdown("##### Local Hugging Face Model Settings")
            model_name = st.text_input(
                "Model ID or Path",
                value=st.session_state.get("cfg_model", os.getenv("HF_MODEL_NAME", "meta-llama/Llama-3.2-1B-Instruct")),
                help="Can be a Hugging Face repo ID or a local path to fine-tuned weights."
            )
            st.session_state.cfg_model = model_name

        # Generation Hyperparameters
        col_hp1, col_hp2 = st.columns(2)
        with col_hp1:
            temperature = st.slider("Generation Temperature", 0.0, 1.2, float(st.session_state.get("cfg_temp", 0.7)), 0.05)
            st.session_state.cfg_temp = temperature
        with col_hp2:
            max_tokens = st.number_input("Max Output Tokens", 200, 4000, int(st.session_state.get("cfg_tokens", 1000)), 50)
            st.session_state.cfg_tokens = max_tokens

        # Test Connection Button
        if st.button("🧪 Test Connection & Model Availability", type="secondary"):
            test_svc = AIService(
                provider=selected_provider,
                api_key=st.session_state.get("cfg_api_key", ""),
                base_url=st.session_state.get("cfg_base_url", ""),
                model_name=st.session_state.get("cfg_model", ""),
                profile_manager=profile_mgr
            )
            with st.spinner("Checking provider connectivity..."):
                ok, msg = test_svc.test_connection()
                if ok:
                    st.success(f"✅ Success: {msg}")
                else:
                    st.error(f"❌ Connection Failed: {msg}")

    with tab_finetune:
        st.markdown("#### Fine-Tuning Studio (LoRA / QLoRA)")
        st.write("Convert your approved proposal examples into clean training datasets and train or export custom LoRA adapters.")

        stats = db.get_dashboard_stats()
        st.info(f"Approved proposals available for training: **{stats['approved_examples']}** (Unapproved/rejected proposals are automatically excluded).")

        col_ft1, col_ft2 = st.columns(2)
        with col_ft1:
            st.markdown("##### 1. Prepare Training Dataset (JSONL)")
            train_ratio = st.slider("Train Split %", 50, 90, 80)
            
            if st.button("📦 Export JSONL Training Files", type="primary"):
                with st.spinner("Processing approved pairs into ChatML instruction format..."):
                    preparer = TrainingDataPreparer(db=db, profile_mgr=profile_mgr)
                    res = preparer.prepare_and_export_jsonl(train_ratio=train_ratio / 100.0)
                    st.success(f"Generated {res['train_count']} train, {res['val_count']} val, and {res['test_count']} test examples!")
                    st.markdown(f"- **Train file:** `{res['train_path']}`\n- **Val file:** `{res['val_path']}`\n- **Test file:** `{res['test_path']}`")

        with col_ft2:
            st.markdown("##### 2. Hardware Resource Verification")
            hw = get_hardware_info()
            st.write(f"- **Device:** {hw['device_name']}")
            st.write(f"- **CUDA Available:** {'Yes' if hw['cuda_available'] else 'No'}")
            st.write(f"- **GPU VRAM:** {hw['gpu_memory_gb']} GB")

            if not hw["cuda_available"]:
                st.warning("⚠️ No local NVIDIA CUDA GPU detected. Local CPU fine-tuning is extremely slow. We recommend training on Google Colab for free.")
            elif hw["gpu_memory_gb"] < 6.0:
                st.warning(f"⚠️ GPU has {hw['gpu_memory_gb']} GB VRAM. Recommend QLoRA 4-bit quantization or Colab.")
            else:
                st.success("✅ GPU resources are sufficient for local LoRA fine-tuning!")

        st.markdown("---")
        st.markdown("##### 🚀 Free Google Colab Training Workflow")
        st.markdown("""
        If you don't have an expensive GPU, fine-tune your model on Google Colab's free T4 GPU:
        1. Click below to copy the ready-to-run Colab code.
        2. Upload `training/train.jsonl` and `training/val.jsonl` to Colab.
        3. Run training and download the resulting `fine_tuned_lora` weights into your `models/` directory.
        """)

        with st.expander("View Copy-Paste Google Colab Fine-Tuning Code"):
            st.code("""
# Install fine-tuning packages on Colab
!pip install -q transformers peft trl datasets bitsandbytes accelerate

import torch
from datasets import load_dataset
from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments
from peft import LoraConfig, get_peft_model
from trl import SFTTrainer

# Load your exported JSONL files
dataset = load_dataset("json", data_files={"train": "train.jsonl", "validation": "val.jsonl"})
model_id = "meta-llama/Llama-3.2-1B-Instruct"

tokenizer = AutoTokenizer.from_pretrained(model_id)
tokenizer.pad_token = tokenizer.eos_token

peft_config = LoraConfig(
    r=16,
    lora_alpha=32,
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM",
    target_modules=["q_proj", "v_proj"]
)

training_args = TrainingArguments(
    output_dir="./lora_upwork_proposal",
    num_train_epochs=3,
    per_device_train_batch_size=2,
    learning_rate=2e-4,
    logging_steps=10,
    save_strategy="epoch",
    fp16=True,
)

trainer = SFTTrainer(
    model=model_id,
    train_dataset=dataset["train"],
    eval_dataset=dataset["validation"],
    peft_config=peft_config,
    dataset_text_field="text",
    args=training_args
)
trainer.train()
trainer.model.save_pretrained("./fine_tuned_lora")
tokenizer.save_pretrained("./fine_tuned_lora")
print("Training complete! Download fine_tuned_lora folder.")
            """, language="python")

    with tab_compare:
        st.markdown("#### Side-by-Side Model Proposal Evaluator")
        st.caption("Compare baseline vs. fine-tuned model outputs on the same JD across relevance, personalization, and cleanliness.")

        cmp_jd = st.text_area("Test Job Description", height=120, placeholder="Paste a test JD here...")
        c_p1, c_p2 = st.columns(2)
        with c_p1:
            prop_a = st.text_area("Baseline Proposal Text", height=180, placeholder="Paste baseline proposal here...")
        with c_p2:
            prop_b = st.text_area("Fine-Tuned / Candidate Proposal Text", height=180, placeholder="Paste fine-tuned proposal here...")

        if st.button("⚖️ Run Comparative Evaluation", type="primary"):
            if not cmp_jd or not prop_a or not prop_b:
                st.error("Please supply the Job Description and both proposal texts to compare.")
            else:
                comp_res = evaluator.compare_proposals(cmp_jd, prop_a, prop_b)
                m_a = comp_res["model_a"]["scores"]
                m_b = comp_res["model_b"]["scores"]

                col_res1, col_res2, col_res3 = st.columns(3)
                col_res1.metric("Baseline Overall", f"{m_a['overall_score']}/100")
                col_res2.metric("Candidate Overall", f"{m_b['overall_score']}/100", delta=f"{comp_res['delta_overall']}")
                col_res3.metric("Relevance Delta", f"{m_b['relevance_score']}%", delta=f"{comp_res['delta_relevance']}")

                st.markdown("---")
                st.write("**Evaluation Breakdown:**")
                st.dataframe(pd.DataFrame({
                    "Metric": ["Relevance", "Coverage", "Personalization", "Accuracy", "Cleanliness", "Readability"],
                    "Baseline": [m_a["relevance_score"], m_a["coverage_score"], m_a["personalization_score"], m_a["factual_accuracy_score"], m_a["repetition_cleanliness_score"], m_a["readability_score"]],
                    "Candidate": [m_b["relevance_score"], m_b["coverage_score"], m_b["personalization_score"], m_b["factual_accuracy_score"], m_b["repetition_cleanliness_score"], m_b["readability_score"]]
                }))
                st.caption(m_b["disclaimer"])
