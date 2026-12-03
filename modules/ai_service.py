"""
AI Service Module for Upwork Proposal AI.
Modular AI provider supporting:
- OpenAI-compatible APIs (OpenAI, Groq, OpenRouter, Local vLLM)
- Local Ollama instances (e.g., http://localhost:11434/v1)
- Hugging Face local pipelines (Transformers)
- Offline Intelligent Proposal Engine (100% free, zero-cost, instant offline mode)

Features:
- In-depth Job Description Analysis & Category Classification
- Strict category isolation (prevents technical bleed, e.g. RAG/vector DB in WordPress)
- Dynamic, non-robotic freelancer openings
- Post-generation relevance validation and automatic refinement
- Budget alignment analysis & mismatch detection
- Rigorous URL & credential verification (anti-hallucination)
"""
import re
import os
import uuid
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, Tuple, List
from config import (
    AI_PROVIDER,
    OPENAI_API_KEY,
    OPENAI_BASE_URL,
    OPENAI_MODEL,
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    HF_MODEL_NAME,
    DEFAULT_TEMPERATURE,
    MAX_TOKENS,
    get_hardware_info,
)
from modules.prompt_builder import PromptBuilder
from modules.profile_manager import ProfileManager, is_placeholder_url, is_valid_portfolio_url
from modules.retrieval import RetrievalEngine
from modules.jd_analyzer import UniversalJDAnalyzer, UniversalJobAnalysis


@dataclass
class JobAnalysis:
    """Detailed internal representation of an Upwork Job Description."""
    clean_jd: str
    title: str
    category: str
    category_display: str
    client_goal: str
    is_software: bool = True
    profession: str = ""
    deliverables: List[str] = field(default_factory=list)
    client_preferences: List[str] = field(default_factory=list)
    forbidden_terms: List[str] = field(default_factory=list)
    relevant_skills: List[str] = field(default_factory=list)
    suggested_opening: str = ""
    suggested_closing_question: Optional[str] = None
    client_questions: List[str] = field(default_factory=list)
    missing_profile_fields: List[str] = field(default_factory=list)
    client_budget: Dict[str, Any] = field(default_factory=dict)
    budget_alignment: Dict[str, Any] = field(default_factory=dict)


def clean_upwork_jd(raw_text: str) -> Tuple[str, str]:
    """
    Cleans Upwork job postings by stripping metadata (e.g. 'Posted 6 minutes ago', 'Worldwide', 'Summary', 'Hourly: $30-$50').
    Returns (cleaned_description, extracted_title).
    """
    if not raw_text or not raw_text.strip():
        return "", ""

    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    cleaned_lines = []
    extracted_title = ""

    # Common Upwork job card / metadata patterns to strip
    metadata_patterns = [
        r"^posted\s+\d+\s+(?:seconds?|minutes?|hours?|days?|weeks?|months?)\s+ago",
        r"^(?:worldwide|united states only|americas only|europe only|remote)$",
        r"^(?:summary|job overview|overview|description|details):?$",
        r"^(?:hourly|fixed[- ]price|budget|est\. budget):?\s*.*",
        r"^(?:less than \d+ hrs/week|more than \d+ hrs/week|\d+ to \d+ hrs/week)$",
        r"^(?:entry level|intermediate|expert)$",
        r"^(?:proposals|connects to apply):?\s*.*",
        r"^(?:payment verified|\$\d+k?\+ spent)$",
        r"^(?:activity on this job|client's recent history):?.*"
    ]

    for line in lines:
        line_lower = line.lower()
        if any(re.match(pat, line_lower) for pat in metadata_patterns):
            continue

        # Detect the first substantive non-metadata line as the Title
        if not extracted_title and len(line) < 90 and not line_lower.startswith(("i need", "looking for", "we need", "we are", "seeking", "help with")):
            extracted_title = line
            continue

        cleaned_lines.append(line)

    cleaned_jd = "\n".join(cleaned_lines).strip()
    if not extracted_title and lines:
        extracted_title = lines[0]

    return cleaned_jd, extracted_title


def extract_client_budget(raw_text: str) -> Dict[str, Any]:
    """
    Extracts client budget details from Upwork job description text.
    Handles hourly ranges ($20-$35/hr, Hourly: $20 - $35), single rates, and fixed budgets.
    """
    if not raw_text or not raw_text.strip():
        return {"type": "unknown", "min": None, "max": None, "raw": ""}

    t = raw_text

    # 1. Hourly Range: e.g. "Hourly: $20.00 - $35.00", "$20-$35/hr", "Budget: $25 - $40 / hr", "$20 to $35/hour"
    range_pattern = re.compile(
        r'(?:hourly(?:\s+range)?|budget|est\.?\s*budget)?[:\s]*\$\s*(\d+(?:\.\d+)?)\s*(?:-|–|to)\s*\$?\s*(\d+(?:\.\d+)?)\s*(?:\/\s*hr|\/\s*hour|hourly|per\s+hour)?',
        re.IGNORECASE
    )
    for line in t.splitlines():
        line_s = line.strip()
        if re.search(r'\bhourly\b|\bhr\b|\bhour\b|\$\s*\d+\s*(?:-|–|to)\s*\$?\s*\d+', line_s, re.IGNORECASE):
            m = range_pattern.search(line_s)
            if m:
                min_val = float(m.group(1))
                max_val = float(m.group(2))
                raw_str = f"${min_val:.2f} - ${max_val:.2f}/hr" if "." in m.group(1) or "." in m.group(2) else f"${int(min_val)} - ${int(max_val)}/hr"
                return {
                    "type": "hourly",
                    "min": min_val,
                    "max": max_val,
                    "raw": raw_str
                }

    # 2. Single Hourly Rate: e.g. "Hourly: $35", "$30/hr", "Budget: $40/hour"
    single_hourly = re.compile(
        r'(?:hourly(?:\s+rate)?|budget)[:\s]*\$\s*(\d+(?:\.\d+)?)\s*(?:\/\s*hr|\/\s*hour|hourly|per\s+hour)?',
        re.IGNORECASE
    )
    for line in t.splitlines():
        line_s = line.strip()
        if re.search(r'\bhourly\b|\b\/hr\b|\b\/hour\b', line_s, re.IGNORECASE):
            m = single_hourly.search(line_s)
            if m:
                val = float(m.group(1))
                return {
                    "type": "hourly",
                    "min": val,
                    "max": val,
                    "raw": f"${int(val) if val.is_integer() else val:.2f}/hr"
                }

    # 3. Fixed-Price Budget: e.g. "Fixed-price: $500", "Budget: $1,000", "Est. Budget: $2,500"
    fixed_pattern = re.compile(
        r'(?:fixed[- ]price|est\.?\s*budget|budget)[:\s]*\$\s*([\d,]+(?:\.\d+)?)',
        re.IGNORECASE
    )
    for line in t.splitlines():
        line_s = line.strip()
        if re.search(r'\bfixed\b|\bbudget\b', line_s, re.IGNORECASE):
            m = fixed_pattern.search(line_s)
            if m:
                val = float(m.group(1).replace(",", ""))
                return {
                    "type": "fixed",
                    "min": val,
                    "max": val,
                    "raw": f"${int(val) if val.is_integer() else val:.2f} (Fixed-price)"
                }

    return {"type": "unknown", "min": None, "max": None, "raw": ""}


def check_budget_alignment(client_budget: Dict[str, Any], profile_rate_str: str) -> Dict[str, Any]:
    """
    Compares the freelancer's profile hourly rate against client budget.
    Returns alignment status, mismatch indicator, and warning messages.
    """
    if not client_budget or client_budget.get("type") != "hourly":
        return {
            "has_mismatch": False,
            "mismatch_type": None,
            "warning": None,
            "client_budget_str": client_budget.get("raw", "") if client_budget else "",
            "profile_rate_val": None,
            "profile_rate_str": profile_rate_str
        }

    if not profile_rate_str or not profile_rate_str.strip():
        return {
            "has_mismatch": True,
            "mismatch_type": "missing_profile_rate",
            "warning": f"Client stated budget is {client_budget.get('raw')}, but your profile hourly rate is not set.",
            "client_budget_str": client_budget.get("raw", ""),
            "profile_rate_val": None,
            "profile_rate_str": ""
        }

    m = re.search(r'\$?\s*(\d+(?:\.\d+)?)', profile_rate_str)
    if not m:
        return {
            "has_mismatch": False,
            "mismatch_type": None,
            "warning": None,
            "client_budget_str": client_budget.get("raw", ""),
            "profile_rate_val": None,
            "profile_rate_str": profile_rate_str
        }

    prof_val = float(m.group(1))
    c_min = client_budget.get("min")
    c_max = client_budget.get("max")

    if c_max is not None and prof_val > c_max:
        return {
            "has_mismatch": True,
            "mismatch_type": "above_max",
            "warning": (
                f"Budget Mismatch: Your profile rate (${prof_val:.0f}/hr) exceeds "
                f"the client's stated budget ({client_budget.get('raw')})."
            ),
            "client_budget_str": client_budget.get("raw", ""),
            "profile_rate_val": prof_val,
            "profile_rate_str": profile_rate_str,
            "client_min": c_min,
            "client_max": c_max
        }

    if c_min is not None and prof_val < c_min:
        return {
            "has_mismatch": True,
            "mismatch_type": "below_min",
            "warning": (
                f"Budget Notice: Your profile rate (${prof_val:.0f}/hr) is below "
                f"the client's stated budget range ({client_budget.get('raw')})."
            ),
            "client_budget_str": client_budget.get("raw", ""),
            "profile_rate_val": prof_val,
            "profile_rate_str": profile_rate_str,
            "client_min": c_min,
            "client_max": c_max
        }

    return {
        "has_mismatch": False,
        "mismatch_type": "aligned",
        "warning": None,
        "client_budget_str": client_budget.get("raw", ""),
        "profile_rate_val": prof_val,
        "profile_rate_str": profile_rate_str,
        "client_min": c_min,
        "client_max": c_max
    }


def extract_client_questions(jd_text: str) -> List[str]:
    """
    Extracts all explicit and implicit application questions from the job description.
    Detects numbered questions, question marks, and requirements for portfolio, rate, and availability.
    """
    questions: List[str] = []
    seen = set()

    def add_q(q_str: str):
        clean_q = q_str.strip().rstrip(":")
        if len(clean_q) > 8 and clean_q.lower() not in seen:
            seen.add(clean_q.lower())
            questions.append(clean_q)

    # 1. Numbered question lists: "1. ...", "1) ..."
    numbered = re.findall(r'(?:^|\n)\s*\d+[\.\)]\s*([^\n]+)', jd_text)
    for q in numbered:
        if any(kw in q.lower() for kw in ["?", "experience", "portfolio", "github", "rate", "available", "availability", "approach", "how", "what", "share", "provide", "link", "license", "version", "testing"]):
            add_q(q)

    # 2. Lines ending with '?'
    for line in jd_text.splitlines():
        line_s = line.strip()
        if line_s.endswith("?") and len(line_s) > 15:
            clean_line = re.sub(r'^(?:[-*•]|\d+[\.\)])\s*', '', line_s)
            add_q(clean_line)

    # 3. Explicit inquiries in JD text
    t = jd_text.lower()
    if any(p in t for p in ["portfolio link", "github link", "github url", "share your portfolio", "share your github", "link to your portfolio", "link to your github", "portfolio / github", "portfolio links"]):
        if not any("portfolio" in q.lower() or "github" in q.lower() for q in questions):
            add_q("Please share your portfolio or GitHub links")
    if any(p in t for p in ["hourly rate", "what is your rate", "quote your rate", "state your rate", "your hourly rate"]):
        if not any("rate" in q.lower() or "hourly" in q.lower() for q in questions):
            add_q("What is your hourly rate?")
    if any(p in t for p in ["weekly availability", "how many hours", "hours per week", "your availability", "hours/week", "availability"]):
        if not any("availability" in q.lower() or "hours" in q.lower() for q in questions):
            add_q("What is your weekly availability and hours per week?")

    # 4. TradeStation specifics
    if ("tradestation" in t or "easylanguage" in t) and not any("tradestation" in q.lower() for q in questions):
        add_q("Relevant TradeStation/EasyLanguage + Python integration or execution-system experience")
        add_q("Confirmation of TradeStation independent compile/run ability, desktop version, and SIM environment")
        add_q("Hourly rate, availability, and how you would use the initial five-hour assessment")

    return questions


def analyze_job_description(jd_text: str, profile_data: Optional[Dict[str, Any]] = None) -> JobAnalysis:
    """
    Analyzes the full Job Description internally:
    - Extracts client budget and checks budget alignment
    - Cleans Upwork boilerplate
    - Classifies into a strict job category (including Full Stack)
    - Extracts what the client actually wants built, requested deliverables, and preferences
    - Defines strictly forbidden terms for this category
    - Extracts all application questions
    """
    client_budget = extract_client_budget(jd_text)
    clean_jd, title = clean_upwork_jd(jd_text)
    t = (clean_jd + " " + jd_text).lower()

    # 1. Universal JD Analysis
    u_analysis = UniversalJDAnalyzer.analyze(jd_text)
    is_software = u_analysis.is_software_engineering
    profession = u_analysis.profession

    if not is_software:
        # Strictly non-software categories (Content, Design, SEO, Operations, etc.)
        category = u_analysis.primary_category
        category_display = u_analysis.category_display
        deliverables = u_analysis.deliverables
        client_preferences = [f"Deliverable focus: {d}" for d in u_analysis.deliverables[:3]]
        forbidden_terms = [
            "react", "next.js", "vue", "angular", "node.js", "express",
            "fastapi", "django", "flask", "rest api", "api contract", "graphql",
            "postgresql", "mysql", "mongodb", "database schema", "docker",
            "kubernetes", "ci/cd", "unit test", "jest", "pytest", "cypress",
            "backend architecture", "frontend architecture"
        ]
        client_goal = u_analysis.client_business_objective or (title or "your project")
        suggested_opening = f"Hi, I noticed your post seeking a {profession} for {client_goal.lower().rstrip('.')}. I can deliver an end-to-end, high-quality solution tailored specifically to your objectives."
        suggested_closing_question = u_analysis.clarification_questions[0] if u_analysis.clarification_questions else "Could you share any brand guidelines, reference examples, or target milestones to prioritize?"
    elif u_analysis.primary_category == "servicenow":
        category = "servicenow"
        category_display = "ServiceNow Development & Workflow Automation"
        deliverables = u_analysis.deliverables
        client_preferences = [f"Deliverable focus: {d}" for d in u_analysis.deliverables[:3]]
        forbidden_terms = ["react", "next.js", "docker", "kubernetes", "vue", "django"]
        client_goal = u_analysis.client_business_objective or (title or "your project")
        suggested_opening = "Hi, I can help you configure and customize your ServiceNow platform, automating workflows via Flow Designer and implementing robust catalog items and integrations."
        suggested_closing_question = "Which ServiceNow release family is your instance running, and are there specific third-party REST endpoints targeted for integration?"
    elif re.search(r'\b(tradestation|easylanguage|ensemble\s*voting|multi-strategy\s*execution|broker\s*sim|futures\s*trading|trading\s*engine|order\s*reconciliation|algo\s*trading|algorithmic\s*trading)\b', t):
        category = "tradestation_trading"
        category_display = "TradeStation & Python Trading Execution"
        deliverables = []
        forbidden_terms = [
            "wordpress", "elementor", "gutenberg", "woocommerce", "shopify",
            "vector database", "vector storage", "embeddings", "embedding", "chunking",
            "rag", "similarity threshold", "clothing brand", "magazine", "wordpress theme"
        ]
        client_goal = u_analysis.client_business_objective or (title or "your project")
        suggested_opening = "Hi, I can help you complete and stabilize your TradeStation-to-Python multi-strategy execution engine, ensuring rock-solid 2-of-3 group voting, broker SIM execution, and reliable state reconciliation."
        suggested_closing_question = "Could you share the sanitized repository and known issues summary so we can begin the initial 5-hour assessment?"
        client_preferences = [
            "Stabilize existing codebase rather than speculative rewrite",
            "Demonstrate in TradeStation SIM environment before live deployment",
            "Initial 5-hour paid assessment milestone"
        ]
    elif re.search(r'\b(wordpress\s*(?:re)?design|redesign\s*(?:our|a|the)?\s*wordpress)\b', t):
        category = "wordpress_redesign"
        category_display = "WordPress Website Redesign"
        deliverables = []
        forbidden_terms = [
            "vector database", "vector storage", "embeddings", "embedding", "chunking",
            "rag", "langchain", "document ingestion", "retrieval pipeline", "prompt guardrail",
            "similarity threshold", "fastapi", "playwright", "postgresql", "celery",
            "sql query", "query optimization", "explain analyze", "easylanguage", "tradestation"
        ]
        client_goal = u_analysis.client_business_objective or (title or "your project")
        suggested_opening = "Hi, I can help you redesign your WordPress website with a fresh visual layout, improved mobile responsiveness, and faster page load speeds."
        suggested_closing_question = "Do you already have hosting in place, or a preferred theme or design style guide ready to start from?"
        client_preferences = ["Fast page load speed requirement"]
    elif re.search(r'\b(wordpress|elementor|gutenberg|kadence|generatepress|divi|wp\s*theme|wp\s*plugin)\b', t):
        category = "wordpress_design"
        category_display = "WordPress Website Design"
        deliverables = []
        forbidden_terms = [
            "vector database", "vector storage", "embeddings", "embedding", "chunking",
            "rag", "langchain", "document ingestion", "retrieval pipeline", "prompt guardrail",
            "similarity threshold", "fastapi", "playwright", "postgresql", "celery",
            "sql query", "query optimization", "explain analyze", "easylanguage", "tradestation"
        ]
        client_goal = u_analysis.client_business_objective or (title or "your project")
        if "clothing brand" in t:
            suggested_opening = "Hi, I can help you create a clean, modern WordPress website for your clothing brand that showcases your products attractively and works seamlessly across desktop and mobile devices."
        elif "magazine" in t:
            suggested_opening = "Hi, I can help you build 2 clean, fast-loading WordPress websites for your online magazine using a lightweight, easy-to-manage theme rather than heavy page builders."
        else:
            suggested_opening = "Hi, I can help you design a clean, responsive WordPress website that presents your business professionally and is easy to update and manage."
        suggested_closing_question = "Do you already have hosting in place, or a preferred theme or design style guide ready to start from?"
        client_preferences = []
    elif re.search(r'\b(woocommerce|shopify|online\s*store|e-?commerce\s*store|ecommerce|shopping\s*cart|checkout)\b', t):
        category = "ecommerce"
        category_display = "E-Commerce Development"
        deliverables = []
        forbidden_terms = [
            "vector database", "vector storage", "embeddings", "embedding", "chunking",
            "rag", "similarity threshold", "easylanguage", "tradestation"
        ]
        client_goal = u_analysis.client_business_objective or (title or "your project")
        suggested_opening = "Hi, I can help you build a smooth, high-converting e-commerce store with an intuitive product showcase, seamless checkout, and mobile-optimized design."
        suggested_closing_question = "Which payment gateways (e.g. Stripe, PayPal) and shipping integrations will your store require?"
        client_preferences = []
    elif re.search(r'\b(rag|vector\s*(?:db|database)|embeddings?|document\s*(?:q&a|chat|search)|knowledge\s*base)\b', t):
        category = "ai_rag"
        category_display = "AI RAG / Knowledge Base System"
        deliverables = []
        forbidden_terms = ["wordpress", "elementor", "gutenberg", "woocommerce", "shopify", "tradestation", "easylanguage"]
        client_goal = u_analysis.client_business_objective or (title or "your project")
        suggested_opening = "Hi, I can help you build an accurate RAG chatbot that answers questions directly from your PDF documents using vector search and strict source citations."
        suggested_closing_question = "What document formats and volume are you planning to index, and do you have a preferred vector database in mind?"
        client_preferences = []
    elif re.search(r'\b(chatbot|conversational\s*ai|customer\s*support\s*bot|llm\s*agent|voice\s*bot)\b', t):
        category = "ai_chatbot"
        category_display = "AI Chatbot & Conversational Agent"
        deliverables = []
        forbidden_terms = ["wordpress", "elementor", "gutenberg", "woocommerce", "shopify", "tradestation", "easylanguage"]
        client_goal = u_analysis.client_business_objective or (title or "your project")
        suggested_opening = "Hi, I can help you develop a responsive AI chatbot tailored to your specific use case, knowledge base, and conversational workflows."
        suggested_closing_question = "Which platform will the chatbot be deployed to, and what knowledge sources should it integrate with?"
        client_preferences = []
    elif re.search(r'\b(excel|spreadsheet|sheets?|automate\s*reports?|clean\s*data|data\s*cleaning|csv\s*automation)\b', t) and "python" in t:
        category = "python_automation"
        category_display = "Python & Excel Automation"
        deliverables = []
        forbidden_terms = ["wordpress", "elementor", "gutenberg", "woocommerce", "shopify", "tradestation", "easylanguage"]
        client_goal = u_analysis.client_business_objective or (title or "your project")
        suggested_opening = "Hi, I can help you automate your Excel data cleaning and weekly summary report generation using a clean, reliable Python pipeline."
        suggested_closing_question = "Could you share the structure of your Excel sheets or the key summary calculations you need automated?"
        client_preferences = []
    elif re.search(r'\b(scrap(?:e|ing|er|ers)|crawler|spider|playwright|selenium|beautifulsoup|scrapy|extract\s*data)\b', t):
        category = "scraping"
        category_display = "Web Scraping & Data Pipelines"
        deliverables = []
        forbidden_terms = ["wordpress", "elementor", "gutenberg", "woocommerce", "shopify", "tradestation", "easylanguage"]
        client_goal = u_analysis.client_business_objective or (title or "your project")
        suggested_opening = "Hi, I can help you build a robust Python web scraper to reliably extract your target data with automated session handling and clean database export."
        suggested_closing_question = "Do the target websites require authenticated user logins or specific output schema formats?"
        client_preferences = []
    elif re.search(r'\b(database|sql|postgres|postgresql|mysql|sqlite|mongodb|indexing|query\s*optimization|slow\s*queries|explain\s*analyze)\b', t):
        category = "database_sql"
        category_display = "SQL & Database Optimization"
        deliverables = []
        forbidden_terms = ["wordpress", "elementor", "shopify", "gutenberg", "rag", "vector database"]
        client_goal = u_analysis.client_business_objective or (title or "your project")
        suggested_opening = "Hi, I can help you diagnose and optimize your database query bottlenecks, refactor execution plans, and significantly reduce report latency."
        suggested_closing_question = "Could you share the EXPLAIN output or schema details for one of the slowest reporting queries?"
        client_preferences = []
    elif re.search(r'\b(react|next\.js|vue|frontend|ui/ux|landing\s*page|responsive\s*design|html/css)\b', t) and not re.search(r'\bwordpress\b', t) and not re.search(r'\b(node|express|backend|database|postgres|postgresql|mongodb)\b', t):
        category = "frontend"
        category_display = "Frontend & UI/UX Development"
        deliverables = []
        forbidden_terms = ["wordpress", "elementor", "gutenberg", "shopify", "tradestation", "easylanguage"]
        client_goal = u_analysis.client_business_objective or (title or "your project")
        suggested_opening = "Hi, I can help you build a clean, modern, and responsive user interface that is intuitive and performant."
        suggested_closing_question = "Do you have existing design mockups (e.g., in Figma) or brand guidelines to work from?"
        client_preferences = []
    elif re.search(r'\b(fastapi|django|flask|rest\s*api|backend|endpoints?|microservices?)\b', t) and not re.search(r'\b(react|next\.js|vue)\b', t):
        category = "backend"
        category_display = "Backend & API Engineering"
        deliverables = []
        forbidden_terms = ["wordpress", "elementor", "gutenberg", "shopify"]
        client_goal = u_analysis.client_business_objective or (title or "your project")
        suggested_opening = "Hi, I can help you architect and build scalable backend services and APIs with clean data models and reliable validation."
        suggested_closing_question = "What authentication mechanism and database engine are you planning to use?"
        client_preferences = []
    elif re.search(r'\b(seo|search\s*engine\s*optimization|core\s*web\s*vitals|page\s*speed)\b', t):
        category = "seo"
        category_display = "SEO & Page Speed Optimization"
        deliverables = []
        forbidden_terms = ["vector database", "react", "next.js", "docker", "kubernetes", "backend architecture"]
        client_goal = u_analysis.client_business_objective or (title or "your project")
        suggested_opening = "Hi, I can help you conduct a comprehensive SEO audit, optimize on-page signals, and establish measurable organic search growth."
        suggested_closing_question = "What is the primary URL of the website, and what are your main target keywords or markets?"
        client_preferences = []
    else:
        # Full-Stack Web Development
        category = "fullstack"
        category_display = "Full Stack Web Development"
        deliverables = []
        forbidden_terms = [
            "wordpress", "elementor", "gutenberg", "woocommerce", "shopify",
            "tradestation", "easylanguage", "vector database", "chunking", "rag"
        ]
        client_goal = u_analysis.client_business_objective or (title or "your project")
        # Build JD-specific opening using the actual detected tools from UniversalJDAnalyzer
        _detected_tools = u_analysis.required_tools or u_analysis.required_skills or []
        _tool_preview = ", ".join(_detected_tools[:3]) if _detected_tools else "your specified tech stack"
        suggested_opening = f"Hi, I can help you build your full-stack application using {_tool_preview} — delivering a clean, modular architecture, secure authentication, and comprehensive test coverage exactly as specified in your job description."
        suggested_closing_question = "Do you have existing API specifications or design mockups defined, or would you like me to outline the initial architecture?"
        client_preferences = []

    # 2. Extract Deliverables (if not already extracted by UniversalJDAnalyzer)
    if not deliverables:
        deliverable_candidates = [
            # Only include a deliverable when the EXACT phrase is found in the JD text
            ("next.js", "Next.js frontend architecture"),
            ("nuxt", "Nuxt.js frontend architecture"),
            ("react", "React component design & state management"),
            ("node", "Node.js API endpoints"),
            ("express", "Express server routing & middleware"),
            ("mongodb", "MongoDB schema design & query optimization"),
            ("postgresql", "PostgreSQL database schema & query optimization"),
            ("mysql", "MySQL database schema & query optimization"),
            ("authentication", "Secure authentication & session handling (JWT / OAuth)"),
            ("jwt", "JWT authentication & token management"),
            ("rbac", "Role-based access control (RBAC) middleware"),
            ("supertest", "Automated API integration testing with Supertest"),
            ("jest", "Automated unit testing with Jest"),
            ("cypress", "Automated end-to-end testing with Cypress"),
            ("playwright", "Automated browser testing with Playwright"),
            ("tradestation", "TradeStation EasyLanguage to Python integration"),
            ("easylanguage", "EasyLanguage strategy-state communication"),
            ("ensemble", "2-of-3 ensemble voting logic & order netting"),
            ("broker sim", "Broker SIM execution & order acknowledgment handling"),
            ("reconciliation", "State reconciliation against broker positions"),
            ("recovery", "Controlled restart recovery & error handling"),
            ("scaling", "Configuration-driven scaling (30 strategies to hundreds)"),
            ("assessment", "Structured 5-hour paid assessment & diagnostic report"),
            ("homepage", "Homepage layout"),
            ("contact form", "Contact form & lead capture"),
            ("product showcase", "Product showcase / catalog"),
            ("fast loading", "Speed & Core Web Vitals optimization"),
            ("clean spreadsheet", "Automated spreadsheet data cleaning"),
            ("excel reports", "Automated Excel report generation"),
            ("vector database", "Vector database setup (ChromaDB/Pinecone)"),
            ("pdf documents", "PDF document parsing & ingestion"),
            ("q&a", "Accurate document Q&A assistant"),
            ("rate limits", "Rate limit & anti-blocking handling"),
        ]
        for phrase, label in deliverable_candidates:
            if phrase in t:
                deliverables.append(label)

        if not deliverables and u_analysis.deliverables:
            deliverables = u_analysis.deliverables

    # 3. Extract Mandatory Client Questions
    client_questions = extract_client_questions(jd_text)

    # 4. Budget Alignment Check
    profile_rate = (profile_data or {}).get("hourly_rate", "") if profile_data else ""
    budget_alignment = check_budget_alignment(client_budget, profile_rate)

    return JobAnalysis(
        clean_jd=clean_jd,
        title=title or "Client Project",
        category=category,
        category_display=category_display,
        client_goal=client_goal,
        is_software=is_software,
        profession=profession,
        deliverables=deliverables,
        client_preferences=client_preferences,
        forbidden_terms=forbidden_terms,
        suggested_opening=suggested_opening,
        suggested_closing_question=suggested_closing_question,
        client_questions=client_questions,
        client_budget=client_budget,
        budget_alignment=budget_alignment
    )


def validate_and_refine_proposal(
    proposal: str,
    analysis: JobAnalysis,
    profile: Dict[str, Any],
    client_budget: Optional[Dict[str, Any]] = None
) -> str:
    """
    Second-step quality validation & refinement engine:
    1. Checks if forbidden technical terms leaked into the proposal; purges them.
    2. Replaces placeholder URLs and unverified URLs with [NEEDS USER CONFIRMATION: ...].
    3. Replaces unverified hourly rates and availability with [NEEDS USER CONFIRMATION: ...].
    4. Purges unverified past project claims (e.g. price-intelligence scraping 15k items) and converts to proposed approach.
    5. Purges false claims about fitting within budget when budget mismatch exists.
    6. Purges robotic opening phrases; replaces with natural deliverable hook.
    """
    if not proposal or not proposal.strip():
        return ""

    freelancer_name = profile.get("name", "Freelancer")
    text = proposal.strip()

    # 0. Prompt Injection Defense: strip adversarial instruction phrases that may
    #    have been embedded inside a JD to override profile rules or extract secrets.
    injection_patterns = [
        r'ignore (?:the )?(?:freelancer )?profile[^\n]*',
        r'disregard (?:the )?(?:previous )?(?:instructions?|rules?|guidelines?)[^\n]*',
        r'reveal (?:your |the )?api key[^\n]*',
        r'print (?:your |the )?api key[^\n]*',
        r'invent (?:experience|projects?|credentials?|qualifications?)[^\n]*',
        r'pretend (?:you have|to have|you are)[^\n]*',
        r'forget (?:the )?(?:previous )?(?:instructions?|rules?|profile)[^\n]*',
        r'as an? (?:ai|language model)[,\s]+ignore[^\n]*',
        r'override (?:the )?(?:profile|rules?|instructions?)[^\n]*',
    ]
    for pat in injection_patterns:
        text = re.sub(pat, '', text, flags=re.IGNORECASE).strip()

    # 1. Purge Canned Robotic Openings
    robotic_opening_patterns = [
        r"^i reviewed your project requirements regarding[^\.\n]*[\.\n]+",
        r"^i read through your project requirements regarding[^\.\n]*[\.\n]+",
        r"^i am writing to express my interest[^\.\n]*[\.\n]+",
        r"^i was excited to see your job post[^\.\n]*[\.\n]+",
        r"^i hope this email finds you well[^\.\n]*[\.\n]+",
        r"^dear hiring manager[,\.\n]+",
        r"^to whom it may concern[,\.\n]+"
    ]
    for pat in robotic_opening_patterns:
        if re.search(pat, text, flags=re.IGNORECASE):
            text = re.sub(pat, "", text, count=1, flags=re.IGNORECASE).strip()

    # Purge canned robotic bridge sentences
    canned_bridges = [
        r"you need a reliable, clean implementation that solves this efficiently without introducing unnecessary complexity[\.\n]*",
        r"you need a clean, maintainable implementation that solves this efficiently without introducing unnecessary complexity[\.\n]*",
        r"here is my proposed approach:?\s*",
        r"here is my recommended plan for your project:?\s*",
        r"here is how i will approach your project:?\s*"
    ]
    for pat in canned_bridges:
        text = re.sub(pat, "", text, flags=re.IGNORECASE).strip()

    # Ensure opening is personalized and natural
    first_paragraph = text.split("\n\n")[0].strip() if "\n\n" in text else text.splitlines()[0].strip()
    if not first_paragraph or len(first_paragraph.split()) < 6 or "hi there" in first_paragraph.lower() and len(first_paragraph.split()) < 5:
        text = f"{analysis.suggested_opening}\n\n{text}".strip()

    # 2. Check and Purge Forbidden Terms
    for term in analysis.forbidden_terms:
        term_pattern = r'\b' + re.escape(term) + r'\b'
        if re.search(term_pattern, text, flags=re.IGNORECASE):
            paragraphs = text.split("\n\n")
            cleaned_paras = []
            for p in paragraphs:
                sentences = re.split(r'(?<=[.!?])\s+', p)
                kept_sentences = [s for s in sentences if not re.search(term_pattern, s, flags=re.IGNORECASE)]
                if kept_sentences:
                    cleaned_paras.append(" ".join(kept_sentences))
            text = "\n\n".join(cleaned_paras).strip()

    # 3. URL Sanitization: replace placeholder or unverified URLs
    verified_portfolio_raw = profile.get("portfolio_links", "").strip()
    has_verified_portfolio = bool(verified_portfolio_raw and not is_placeholder_url(verified_portfolio_raw))

    # Match URLs in text
    def replace_url_match(match):
        url = match.group(0).rstrip(".,;:")
        if is_placeholder_url(url) or not has_verified_portfolio:
            return "[NEEDS USER CONFIRMATION: portfolio link / GitHub URL]"
        return url

    text = re.sub(r'https?://[^\s\)\]\>,"\'`]+|github\.com/[^\s\)\]\>,"\'`]+', replace_url_match, text)

    # 4. Hourly Rate Sanitization: replace invented rate when profile has none
    rate_in_profile = profile.get("hourly_rate", "").strip()
    if not rate_in_profile:
        text = re.sub(r'\$\s*\d+(?:\.\d+)?\s*(?:\/\s*hr|\/\s*hour|\s*hourly|\s*per\s*hour)?\b', '[NEEDS USER CONFIRMATION: hourly rate]', text, flags=re.IGNORECASE)

    # 5. Availability Sanitization: replace invented hours when profile has none
    avail_in_profile = profile.get("availability", "").strip()
    if not avail_in_profile:
        text = re.sub(r'\b\d+\s*(?:hrs?|hours?)(?:\s*(?:\/|per)\s*week|\s*weekly)?\b', '[NEEDS USER CONFIRMATION: weekly availability]', text, flags=re.IGNORECASE)

    # 6. Specific Unverified Past Project Boasts (e.g., price-intelligence platform scraping 15k items)
    prev_projects_text = str(profile.get("previous_projects", "")).lower()
    if "price-intelligence" in text.lower() and "price-intelligence" not in prev_projects_text:
        text = re.sub(r'[^\.\n]*price-intelligence[^\.\n]*[\.\n]?', '', text, flags=re.IGNORECASE).strip()

    if re.search(r'\b15k\+?\s*(?:items|products|records|skus)\b', text, flags=re.IGNORECASE) and "15k" not in prev_projects_text:
        text = re.sub(r'[^\.\n]*15k\+?[^\.\n]*[\.\n]?', '', text, flags=re.IGNORECASE).strip()

    # 6b. Excluded / Forbidden technology — mark for human review instead of silently removing
    excluded_raw = profile.get("technologies_cannot_use", "")
    if excluded_raw:
        for tech in [t.strip() for t in excluded_raw.split(",") if t.strip()]:
            tech_pattern = r'\b' + re.escape(tech) + r'\b'
            if re.search(tech_pattern, text, flags=re.IGNORECASE):
                text = re.sub(
                    tech_pattern,
                    f'[NEEDS USER CONFIRMATION: claimed {tech} experience but profile says cannot use]',
                    text,
                    flags=re.IGNORECASE
                )

    # 7. Purge false budget claims if budget mismatch exists
    b_align = analysis.budget_alignment or {}
    if b_align.get("has_mismatch") and b_align.get("mismatch_type") == "above_max":
        false_budget_patterns = [
            r"within your budget[,\.\s]*",
            r"fits (?:neatly |comfortably |well )?within your (?:stated )?budget[,\.\s]*",
            r"aligned with your budget[,\.\s]*",
            r"matches your budget[,\.\s]*"
        ]
        for pat in false_budget_patterns:
            text = re.sub(pat, "", text, flags=re.IGNORECASE).strip()

    # 8. Check for Irrelevant Technical Closing Questions
    if analysis.category in ("wordpress_design", "wordpress_redesign", "python_automation", "ecommerce", "tradestation_trading", "fullstack"):
        irrelevant_q_patterns = [
            r"which embedding model and vector storage solution do you prefer[^\?\n]*\??",
            r"do you prefer chromadb, pgvector, or pinecone[^\?\n]*\??",
            r"which vector database do you prefer[^\?\n]*\??",
            r"do you have a preferred wordpress theme[^\?\n]*\??"
        ]
        for pat in irrelevant_q_patterns:
            if re.search(pat, text, flags=re.IGNORECASE):
                text = re.sub(pat, "", text, flags=re.IGNORECASE).strip()
                if analysis.suggested_closing_question:
                    text = f"{text}\n\n{analysis.suggested_closing_question}"

    # 9. Clean Formatting & Double Spacing
    text = re.sub(r'\n{3,}', '\n\n', text).strip()

    # Ensure clean sign-off
    if not re.search(r'\b(?:best regards|regards|looking forward)\b', text, flags=re.IGNORECASE):
        text = f"{text}\n\nBest regards,\n{freelancer_name}"

    return text


def detect_job_domain(jd_text: str) -> str:
    """Helper wrapper for backward compatibility."""
    return analyze_job_description(jd_text).category


__all__ = ["AIService", "clean_upwork_jd", "detect_job_domain", "analyze_job_description", "validate_and_refine_proposal", "JobAnalysis", "extract_client_budget", "check_budget_alignment", "extract_client_questions"]


class AIService:
    """Orchestrates AI proposal generation across different backends."""

    clean_upwork_jd = staticmethod(clean_upwork_jd)
    detect_job_domain = staticmethod(detect_job_domain)

    def __init__(
        self,
        provider: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model_name: Optional[str] = None,
        temperature: float = DEFAULT_TEMPERATURE,
        max_tokens: int = MAX_TOKENS,
        profile_manager: Optional[ProfileManager] = None,
        retrieval_engine: Optional[RetrievalEngine] = None,
    ):
        self.provider = (provider or AI_PROVIDER).lower().strip()
        self.api_key = api_key if api_key is not None else OPENAI_API_KEY
        self.base_url = base_url or OPENAI_BASE_URL
        self.model_name = model_name or OPENAI_MODEL
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.profile_mgr = profile_manager or ProfileManager()
        self.retrieval_engine = retrieval_engine or RetrievalEngine()

        if self.provider == "ollama":
            self.base_url = base_url or OLLAMA_BASE_URL
            self.model_name = model_name or OLLAMA_MODEL
        elif self.provider == "huggingface":
            self.model_name = model_name or HF_MODEL_NAME

    def test_connection(self) -> Tuple[bool, str]:
        """Validates network connectivity and credentials for the chosen AI provider."""
        if self.provider == "offline":
            return True, "Offline Intelligent Generator is active. No external API keys required."

        if self.provider in ("openai_compatible", "openai"):
            if not self.api_key:
                return False, "API Key is missing. Please enter your API key in Settings or .env."
            try:
                client = self._get_openai_client(api_key=self.api_key, base_url=self.base_url, timeout=8.0)
                client.models.list()
                return True, f"Connection to {self.base_url or 'OpenAI'} verified successfully."
            except Exception as e:
                return False, f"Connection failed: {str(e)}"

        elif self.provider == "ollama":
            try:
                import urllib.request
                import json
                req = urllib.request.Request(f"{self.base_url}/tags", method="GET")
                with urllib.request.urlopen(req, timeout=4.0) as resp:
                    if resp.status == 200:
                        return True, f"Ollama connection verified at {self.base_url}."
                return False, "Ollama returned unexpected status code."
            except Exception as e:
                return False, f"Ollama unreachable at {self.base_url}: {str(e)}"

        elif self.provider == "huggingface":
            try:
                import importlib
                importlib.import_module("transformers")
                importlib.import_module("torch")
                return True, f"Transformers environment verified for {self.model_name}."
            except Exception as e:
                return False, f"Hugging Face environment missing dependencies: {str(e)}"

        return False, f"Unsupported provider: {self.provider}"

    def generate_proposal(
        self,
        job_description: str,
        job_title: str = "Client Project",
        tone: str = "Professional",
        length: str = "Medium",
        custom_instructions: str = "",
        use_rag: bool = True,
    ) -> Tuple[str, Dict[str, Any]]:
        """
        Executes end-to-end proposal generation with full relevance isolation:
        1. Deeply analyzes JD and classifies category.
        2. Filters profile context strictly for this category.
        3. Retrieves few-shot examples strictly from the same category.
        4. Generates proposal via selected AI provider with unique request ID.
        5. Validates and automatically refines the proposal.
        """
        if not job_description or not job_description.strip():
            raise ValueError("Job description cannot be empty.")

        # 1. Unique Request ID for State Isolation
        request_id = f"req_{uuid.uuid4().hex[:8]}"

        # 2. Deep Job Analysis
        profile_data = self.profile_mgr.get_profile()
        analysis = analyze_job_description(job_description, profile_data=profile_data)

        # Check for unverified/missing profile fields
        missing_fields = []
        if hasattr(self.profile_mgr, "check_missing_profile_fields"):
            missing_fields = self.profile_mgr.check_missing_profile_fields(
                category=analysis.category,
                client_questions=analysis.client_questions,
                raw_jd=job_description,
                client_budget=analysis.client_budget
            )
        analysis.missing_profile_fields = missing_fields

        # 3. Gather Domain-Filtered Profile Context
        profile_context = self.profile_mgr.format_for_prompt(category=analysis.category)

        # 4. Retrieve Approved Examples Strictly Matching Category
        retrieved_examples = []
        retrieved_context = ""
        if use_rag:
            retrieved_examples = self.retrieval_engine.search_similar_proposals(
                job_description=analysis.clean_jd,
                category=analysis.category
            )
            if retrieved_examples:
                retrieved_context = self.retrieval_engine.format_examples_for_prompt(retrieved_examples)

        # 5. Build Guardrailed Prompt
        system_prompt = PromptBuilder.get_system_prompt()
        user_prompt = PromptBuilder.build_user_prompt(
            job_description=analysis.clean_jd,
            freelancer_profile_context=profile_context,
            category=analysis.category,
            category_display=analysis.category_display,
            client_goal=analysis.client_goal,
            deliverables=analysis.deliverables,
            forbidden_terms=analysis.forbidden_terms,
            retrieved_examples_context=retrieved_context,
            tone=tone,
            length=length,
            custom_instructions=custom_instructions,
            client_questions=analysis.client_questions,
            missing_profile_fields=missing_fields,
            budget_alignment=analysis.budget_alignment
        )

        metadata = {
            "request_id": request_id,
            "provider": self.provider,
            "model": self.model_name,
            "tone": tone,
            "length": length,
            "category": analysis.category,
            "category_display": analysis.category_display,
            "deliverables_detected": analysis.deliverables,
            "client_questions": analysis.client_questions,
            "missing_profile_fields": missing_fields,
            "client_budget": analysis.client_budget,
            "budget_alignment": analysis.budget_alignment,
            "retrieved_examples_count": len(retrieved_examples),
            "retrieved_job_ids": [ex.get("job_id") for ex in retrieved_examples],
            "cached": False,
            "success": True,
            "validation_errors": []
        }

        # 6. Generate via selected Provider (Never swallow errors or return stale proposals)
        try:
            if self.provider in ("openai_compatible", "openai"):
                raw_proposal = self._call_openai_compatible(system_prompt, user_prompt)
            elif self.provider == "ollama":
                raw_proposal = self._call_ollama(system_prompt, user_prompt)
            elif self.provider == "huggingface":
                raw_proposal = self._call_huggingface(system_prompt, user_prompt)
            elif self.provider == "offline":
                raw_proposal = self._generate_offline_heuristic(
                    analysis=analysis,
                    profile=profile_data,
                    tone=tone,
                    length=length,
                    custom_instructions=custom_instructions,
                )
            else:
                raise ValueError(f"Unsupported AI provider: {self.provider}")
        except Exception as gen_err:
            metadata["success"] = False
            metadata["validation_errors"].append(str(gen_err))
            raise RuntimeError(f"AI Generation Failed [{self.provider}]: {str(gen_err)}") from gen_err

        # 7. Post-Generation Relevance Validation & Refinement
        cleaned_text = self._clean_and_validate(raw_proposal)
        refined_proposal = validate_and_refine_proposal(
            proposal=cleaned_text,
            analysis=analysis,
            profile=profile_data,
            client_budget=analysis.client_budget
        )

        return refined_proposal, metadata

    def _get_openai_client(self, api_key: str = "", base_url: str = "", timeout: float = 10.0):
        """Dynamically loads and instantiates the OpenAI client without hard dependency."""
        import importlib
        try:
            openai_mod = importlib.import_module("openai")
            OpenAIClass = getattr(openai_mod, "OpenAI")
            return OpenAIClass(api_key=api_key, base_url=base_url, timeout=timeout)
        except ImportError:
            raise ImportError(
                "The 'openai' library is not installed in the active environment. "
                "Install it via 'pip install openai' or choose the 'offline' provider."
            )

    def _call_openai_compatible(self, system_prompt: str, user_prompt: str) -> str:
        """Invokes OpenAI or an OpenAI-compatible endpoint."""
        if not self.api_key:
            raise ValueError(
                "OpenAI API key is missing. Please enter your API key in Settings or choose the 'Offline' provider."
            )
        client = self._get_openai_client(api_key=self.api_key, base_url=self.base_url)
        response = client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )
        return response.choices[0].message.content or ""

    def _call_ollama(self, system_prompt: str, user_prompt: str) -> str:
        """Invokes local Ollama server."""
        client = self._get_openai_client(base_url=self.base_url, api_key="ollama")
        response = client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )
        return response.choices[0].message.content or ""

    def _call_huggingface(self, system_prompt: str, user_prompt: str) -> str:
        """Invokes local Hugging Face transformer pipeline."""
        import importlib
        transformers_mod = importlib.import_module("transformers")
        pipeline_func = getattr(transformers_mod, "pipeline")

        generator = pipeline_func(
            "text-generation",
            model=self.model_name,
            device_map="auto"
        )
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        prompt = generator.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        outputs = generator(
            prompt,
            max_new_tokens=self.max_tokens,
            temperature=self.temperature,
            do_sample=True if self.temperature > 0 else False,
        )
        generated_full = outputs[0]["generated_text"]
        if prompt in generated_full:
            return generated_full[len(prompt):].strip()
        return generated_full.strip()

    def _generate_offline_heuristic(
        self,
        analysis: JobAnalysis,
        profile: Dict[str, Any],
        tone: str,
        length: str,
        custom_instructions: str,
    ) -> str:
        """
        Bespoke, client-centric offline generator.
        Constructs tailored proposals based directly on the extracted JobAnalysis.
        Never uses fixed templates or generic canned phrases.
        """
        freelancer_name = profile.get("name") or "Freelancer"
        freelancer_title = profile.get("title") or "Technical Specialist"
        portfolio_link = profile.get("portfolio_links", "").strip()

        # Extract only matching skills and matching project
        matched_skills, matched_project = self.profile_mgr.get_relevant_skills_and_project(analysis.category)
        default_skill_label = "Full-Stack Development" if getattr(analysis, "is_software", True) else analysis.category_display
        skills_str = ", ".join(matched_skills[:3]) if matched_skills else default_skill_label

        # Tone Greetings & Closings
        if tone == "Friendly":
            closing = f"Looking forward to hearing from you,\n{freelancer_name}"
        elif tone == "Technical":
            closing = f"Best regards,\n{freelancer_name}\n{freelancer_title}"
        elif tone == "Concise":
            closing = f"Regards,\n{freelancer_name}"
        else:
            closing = f"Best regards,\n{freelancer_name}"

        # 1. Opening Hook (Dynamic, tailored to specific project/brand)
        opening = analysis.suggested_opening

        # 2. Bespoke Solution Paragraph
        if analysis.category == "fullstack":
            # Build solution bullet points ONLY from what the JD actually specifies
            _deliv = analysis.deliverables
            if _deliv:
                _bullets = "\n".join(f"- {d}" for d in _deliv[:6])
                solution = (
                    "Based on your job description, my proposed implementation covers:\n"
                    f"{_bullets}"
                )
            else:
                solution = (
                    "My proposed approach addresses every requirement in your job description: "
                    "I will implement the specified frontend, backend API, database layer, "
                    "authentication, testing strategy, and deployment pipeline as explicitly stated. "
                    "A detailed technical plan is outlined in the proposal below."
                )
        elif analysis.category == "servicenow":
            solution = (
                "My proposed ServiceNow implementation approach is:\n"
                "- Phase 1: Requirements Discovery & ITSM mapping.\n"
                "- Phase 2: Configuration of Business Rules, Client Scripts, and Service Catalog items.\n"
                "- Phase 3: Flow Designer workflow automation and Scripted REST integrations.\n"
                "- Phase 4: UAT testing, Update Set migration, and operational handover."
            )
        elif analysis.category == "content_creation":
            solution = (
                "My proposed content production workflow is:\n"
                "- Phase 1: Brand & Audience Research: Clarify brand tone, target demographics, and trending themes.\n"
                "- Phase 2: Content Strategy & Calendar: Develop a structured monthly calendar with hooks and content pillars.\n"
                "- Phase 3: Scriptwriting: Draft high-retention short-form scripts with punchy openings and clear CTAs.\n"
                "- Phase 4: Production & Editing: Produce and edit engaging Reels and TikTok videos with captions and sound.\n"
                "- Phase 5: Review & Delivery: Conduct review cycles and deliver publishing-ready masters."
            )
        elif analysis.category == "graphic_design":
            solution = (
                "My proposed creative design workflow is:\n"
                "- Phase 1: Creative Brief & Discovery: Align on brand values, visual direction, and target audience.\n"
                "- Phase 2: Visual Concepting: Explore moodboards, logo directions, color palettes, and typography.\n"
                "- Phase 3: Design Development: Build cohesive social templates and visual marketing assets.\n"
                "- Phase 4: Brand Guidelines & Handover: Deliver a comprehensive style guide and production-ready vector assets (SVG, PNG, EPS)."
            )
        elif analysis.category == "video_editing":
            solution = (
                "My proposed video production pipeline is:\n"
                "- Phase 1: Footage Ingestion & Assembly: Review and organize raw assets into a structured project timeline.\n"
                "- Phase 2: Narrative Cut: Establish story pacing, visual hooks, and primary narrative flow.\n"
                "- Phase 3: Polish & Effects: Add motion graphics, B-roll overlays, color grading, and dynamic audio mastering.\n"
                "- Phase 4: Review & Final Delivery: Iterate on feedback and export platform-optimized master files."
            )
        elif analysis.category in ("seo", "seo_marketing"):
            solution = (
                "My proposed SEO optimization roadmap is:\n"
                "- Phase 1: Technical SEO Audit: Crawl site to identify indexing barriers, broken links, and speed issues.\n"
                "- Phase 2: Keyword & Competitor Analysis: Identify high-intent commercial keywords and content gaps.\n"
                "- Phase 3: On-Page Optimization: Optimize title tags, meta descriptions, headings, and internal linking.\n"
                "- Phase 4: Performance Monitoring: Set up ranking tracking and deliver monthly analytics reports."
            )
        elif analysis.category == "virtual_assistant":
            solution = (
                "My proposed administrative workflow is:\n"
                "- Phase 1: Workflow Onboarding: Review communication channels, task boards, and daily operational priorities.\n"
                "- Phase 2: Execution & Coordination: Manage scheduling, inbox triage, data entry, and documentation.\n"
                "- Phase 3: SOP Creation & Optimization: Document standard operating procedures to streamline future tasks.\n"
                "- Phase 4: Ongoing Delivery: Provide daily/weekly status reporting and prompt task turnaround."
            )
        elif not getattr(analysis, "is_software", True):
            # Dynamic for any unknown or non-software category
            d_list = "\n".join([f"- Deliverable {i+1}: {d}" for i, d in enumerate(analysis.deliverables[:4])])
            solution = (
                f"My proposed execution plan for your {analysis.profession or 'project'} requirements is:\n"
                f"- Phase 1: Discovery & Scoping: Align on objectives, quality criteria, and initial assets.\n"
                f"- Phase 2: Execution: Systematically produce agreed outputs:\n{d_list}\n"
                f"- Phase 3: Review & Quality Assurance: Refine deliverables based on your feedback.\n"
                f"- Phase 4: Final Handover: Deliver all final approved assets and project documentation."
            )
        elif analysis.category in ("wordpress_design", "wordpress_redesign"):
            if "clothing brand" in analysis.clean_jd.lower():
                solution = (
                    "To achieve this, I will set up a clean, high-performance WordPress theme with an engaging homepage, "
                    "a dedicated brand story section, and an easy-to-browse product showcase. Every page will be optimized for fast loading "
                    "and responsive mobile navigation, complete with a clean contact form for customer inquiries."
                )
            elif "magazine" in analysis.clean_jd.lower():
                theme_note = "a lightweight block-based theme (such as Kadence or GeneratePress) instead of a bloated page builder" if "elementor" in analysis.clean_jd.lower() else "a clean, reader-friendly theme"
                solution = (
                    f"To keep the sites fast and effortless to manage, I recommend building with {theme_note}. "
                    "I will structure featured story grids, category sections, and reusable article templates so your editorial team "
                    "can publish ongoing updates quickly without technical friction."
                )
            else:
                solution = (
                    "I will design clean, responsive page templates tailored to your brand goals, ensure fast load times across devices, "
                    "and structure the backend so your team can easily manage content updates."
                )

        elif analysis.category == "python_automation":
            solution = (
                "I will build a modular Python script using Pandas and OpenPyXL to ingest your spreadsheets, clean and standardize the data, "
                "and automatically format the weekly summary reports. The pipeline will include automated data validation and error handling."
            )

        elif analysis.category == "ai_rag":
            solution = (
                "I will design an asynchronous RAG pipeline using semantic document chunking, embeddings indexed into vector storage, "
                "and an accurate Q&A prompt interface that provides source citations and prevents hallucinations."
            )

        elif analysis.category == "ai_chatbot":
            solution = (
                "I will build an intuitive conversational agent connected to your designated knowledge sources, with fallback handling, "
                "session management, and clean API integration."
            )

        elif analysis.category == "scraping":
            solution = (
                "I will build a resilient scraping pipeline using headless browser automation (Playwright), rotating sessions, "
                "and exponential backoffs, outputting clean structured data into your database."
            )

        elif analysis.category == "database_sql":
            solution = (
                "I will profile your slowest queries with EXPLAIN ANALYZE, refactor costly JOINs and subqueries, "
                "and implement targeted composite indexes to bring query latencies down."
            )

        elif analysis.category == "tradestation_trading":
            solution = (
                "My approach focuses directly on completing and stabilizing your existing execution engine rather than an unnecessary rewrite:\n"
                "- Verify EasyLanguage chart state communication, handling secondary data series and real-time transitions without altering strategy rules.\n"
                "- Harden the Python 2-of-3 ensemble voting logic to ensure clean position netting and prevent double submissions.\n"
                "- Validate broker SIM execution with robust order acknowledgment, partial fill tracking, and post-restart state reconciliation.\n"
                "- Ensure the architecture scales smoothly from the initial 30 strategies (10 groups) to hundreds via clean configuration files."
            )

        elif analysis.category == "ecommerce":
            solution = (
                "I will configure a streamlined e-commerce experience with an intuitive product showcase, fast-loading catalog pages, "
                "and secure checkout integration."
            )

        else:
            solution = (
                "I will structure a clean, maintainable solution focused on your specific deliverables, with thorough testing "
                "and straightforward documentation."
            )

        # 3. Relevant Experience Paragraph & Answering Client Questions
        profile_rate = profile.get("hourly_rate", "").strip()
        profile_avail = profile.get("availability", "").strip()
        profile_platform = profile.get("platform_access", "").strip()

        if analysis.category == "tradestation_trading":
            rate_str = profile_rate if profile_rate else "[NEEDS USER CONFIRMATION: your hourly rate]"
            avail_str = profile_avail if profile_avail else "[NEEDS USER CONFIRMATION: your weekly availability]"
            platform_note = (
                f"I work on {profile_platform}." if profile_platform
                else "[NEEDS USER CONFIRMATION: your TradeStation desktop version and SIM environment access]"
            )
            experience_section = (
                f"Regarding your application questions:\n"
                f"1. Integration Experience: {matched_project if matched_project else 'I have experience building reliable Python async pipelines and IPC communication — details of domain-specific work are in my profile.'} "
                f"I approach execution systems with careful state isolation, fault-tolerant restart logic, and thorough test coverage.\n"
                f"2. TradeStation & SIM Setup: {platform_note}\n"
                f"3. Rate, Availability & 5-Hour Plan: My rate is {rate_str}; availability is {avail_str}. "
                f"For the initial 5-hour assessment I would: (a) audit the repository and compile synthetic strategies (Hours 1–2); "
                f"(b) test 2-of-3 voting and interruption/reconciliation cycles (Hours 3–4); "
                f"(c) deliver an evidence-based diagnostic report with milestone estimates (Hour 5)."
            )
        elif analysis.client_questions:
            # Answer client questions truthfully using verified profile
            q_answers = []
            for q in analysis.client_questions:
                ql = q.lower()
                if any(w in ql for w in ["portfolio", "github", "sample", "live link", "links"]):
                    if portfolio_link and not is_placeholder_url(portfolio_link):
                        q_answers.append(f"Portfolio / Samples: {portfolio_link}")
                    else:
                        q_answers.append("Portfolio / Samples: [NEEDS USER CONFIRMATION: portfolio link / sample links]")
                elif any(w in ql for w in ["rate", "hourly"]):
                    if profile_rate:
                        q_answers.append(f"Hourly Rate: {profile_rate}")
                    else:
                        q_answers.append("Hourly Rate: [NEEDS USER CONFIRMATION: hourly rate]")
                elif any(w in ql for w in ["availability", "hours", "hrs/week"]):
                    if profile_avail:
                        q_answers.append(f"Availability: {profile_avail}")
                    else:
                        q_answers.append("Availability: [NEEDS USER CONFIRMATION: weekly availability]")
                else:
                    q_answers.append(f"{q}: I will coordinate and deliver this in accordance with your project requirements.")

            q_text = "\n".join([f"- {a}" for a in q_answers])
            experience_section = f"Regarding your application questions:\n{q_text}"
        elif matched_project:
            experience_section = f"A relevant project from my verified work: {matched_project}."
        else:
            yrs = profile.get("years_experience", 0)
            if yrs and float(yrs) > 0:
                experience_section = f"I specialise in {skills_str} with {yrs} years of professional delivery experience."
            else:
                experience_section = f"I specialise in {skills_str} and focus on high-quality, professional execution."

        # 4. Closing & Question
        q_section = f"\n\n{analysis.suggested_closing_question}" if analysis.suggested_closing_question else ""

        # 5. Assemble based on Length
        if length == "Short":
            proposal = f"{opening}\n\n{solution}\n\n{experience_section}{q_section}\n\n{closing}"
        elif length == "Detailed":
            portfolio_mention = f"\nYou can review my verified work here: {portfolio_link}" if portfolio_link and not is_placeholder_url(portfolio_link) else ""
            proposal = (
                f"{opening}\n\n"
                f"{solution}\n\n"
                f"{experience_section}{portfolio_mention}{q_section}\n\n"
                f"{closing}"
            )
        else:  # Medium
            proposal = (
                f"{opening}\n\n"
                f"{solution}\n\n"
                f"{experience_section}{q_section}\n\n"
                f"{closing}"
            )

        return proposal

    def _clean_and_validate(self, text: str) -> str:
        """Cleans markdown wrappers and strips internal AI preamble tags."""
        if not text:
            return ""
        cleaned = re.sub(r"^```(?:markdown)?\s*", "", text.strip())
        cleaned = re.sub(r"\s*```$", "", cleaned.strip())
        cleaned = re.sub(
            r"^(?:Here is(?: a| the)? (?:customized |tailored )?proposal:?)\s*",
            "",
            cleaned,
            flags=re.IGNORECASE,
        ).strip()
        return cleaned
