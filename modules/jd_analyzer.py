"""
Universal Job Description Understanding Engine.

Performs deep multi-dimensional analysis of ANY Job Description across any industry:
1. Profession & Title Identification
2. Primary & Secondary Category Classification (Creative, Technical, Marketing, Operations, Finance, etc.)
3. Software Engineering vs. Non-Software Domain Classification
4. Client Business Objectives & Problem Formulation
5. Specific Tasks & Responsibilities Extraction
6. Required Skills & Industry-Standard Tools Extraction
7. Tangible Deliverables Extraction
8. Relevant Industry Terminology & Buzzwords
9. Client Expectations, Constraints & Clarification Questions
10. Strict Forbidden Terms & Anti-Hallucination Guardrails
"""
import re
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Tuple


@dataclass
class UniversalJobAnalysis:
    """Structured understanding of any Upwork job description."""
    raw_jd: str
    clean_jd: str
    job_title: str
    profession: str
    primary_category: str
    category_display: str
    secondary_categories: List[str] = field(default_factory=list)
    is_software_engineering: bool = False
    industry_domain: str = "General Business & Professional Services"
    client_business_objective: str = ""
    main_problem: str = ""
    specific_tasks: List[str] = field(default_factory=list)
    required_skills: List[str] = field(default_factory=list)
    required_tools: List[str] = field(default_factory=list)
    deliverables: List[str] = field(default_factory=list)
    industry_terminology: List[str] = field(default_factory=list)
    client_expectations: List[str] = field(default_factory=list)
    scope_and_constraints: List[str] = field(default_factory=list)
    clarification_questions: List[str] = field(default_factory=list)
    forbidden_terms: List[str] = field(default_factory=list)
    recommended_visual_type: str = "workflow_pipeline"
    section_titles: Dict[str, str] = field(default_factory=dict)
    client_budget: Dict[str, Any] = field(default_factory=dict)
    client_questions: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "job_title": self.job_title,
            "profession": self.profession,
            "primary_category": self.primary_category,
            "category_display": self.category_display,
            "secondary_categories": self.secondary_categories,
            "is_software_engineering": self.is_software_engineering,
            "industry_domain": self.industry_domain,
            "client_business_objective": self.client_business_objective,
            "main_problem": self.main_problem,
            "specific_tasks": self.specific_tasks,
            "required_skills": self.required_skills,
            "required_tools": self.required_tools,
            "deliverables": self.deliverables,
            "industry_terminology": self.industry_terminology,
            "forbidden_terms": self.forbidden_terms,
            "clarification_questions": self.clarification_questions,
            "recommended_visual_type": self.recommended_visual_type,
            "section_titles": self.section_titles,
        }


class UniversalJDAnalyzer:
    """Engine that understands any job description dynamically without software-only bias."""

    # Curated knowledge profiles for known archetypes (while supporting arbitrary new ones)
    CATEGORY_PROFILES = {
        "content_creation": {
            "display": "Content Creation & Copywriting",
            "profession": "Content Creator & Copywriting Specialist",
            "is_software": False,
            "domain": "Creative Media & Digital Content",
            "visual_type": "content_pipeline",
            "default_tools": ["Canva", "CapCut", "Adobe Premiere Pro", "Notion", "Grammarly", "Google Docs"],
            "terminology": ["content calendar", "hooks", "call-to-action", "storytelling", "short-form scripts", "Reels", "TikTok", "engagement rate", "brand voice", "audience persona"],
            "forbidden_terms": [
                "react", "next.js", "vue", "angular", "node.js", "express", "fastapi", "django", "flask",
                "api contract", "rest api", "graphql", "database schema", "postgresql", "mysql", "mongodb",
                "ci/cd", "ci/cd pipeline", "docker", "kubernetes", "aws lambda", "unit test", "jest", "pytest",
                "cypress", "backend architecture", "frontend architecture", "servicenow", "update set"
            ],
            "section_titles": {
                "architecture": "Content Strategy & Creative Direction Framework",
                "workflow": "End-to-End Content Production & Publishing Pipeline",
                "testing": "Editorial Quality Assurance, Brand Proofing & Delivery Protocol",
                "handover": "Final Content Assets, Source Files & Publishing Handover",
            }
        },
        "graphic_design": {
            "display": "Graphic Design & Brand Identity",
            "profession": "Senior Brand Identity & Graphic Designer",
            "is_software": False,
            "domain": "Visual Arts, Branding & Graphic Design",
            "visual_type": "design_pipeline",
            "default_tools": ["Adobe Illustrator", "Adobe Photoshop", "Figma", "Adobe InDesign", "Canva"],
            "terminology": ["brand guidelines", "vector logo", "typography hierarchy", "color palette", "moodboard", "creative brief", "social media kit", "SVG", "EPS", "print-ready"],
            "forbidden_terms": [
                "react", "next.js", "node.js", "api contract", "rest api", "backend architecture",
                "database schema", "postgresql", "ci/cd", "docker", "unit test", "automated testing",
                "software deployment", "servicenow", "fastapi"
            ],
            "section_titles": {
                "architecture": "Brand Identity System & Visual Direction",
                "workflow": "Design Iteration, Concept Approval & Asset Pipeline",
                "testing": "Visual Proofing, Color Calibration & Export Standards",
                "handover": "Vector Master Files, Brand Book & Asset Handover",
            }
        },
        "video_editing": {
            "display": "Video Editing & Post-Production",
            "profession": "Video Editor & Motion Graphics Specialist",
            "is_software": False,
            "domain": "Multimedia & Post-Production",
            "visual_type": "video_pipeline",
            "default_tools": ["Adobe Premiere Pro", "DaVinci Resolve", "After Effects", "CapCut", "Audition"],
            "terminology": ["rough cut", "color grading", "sound design", "motion graphics", "pacing", "b-roll", "aspect ratio (9:16 / 16:9)", "render export", "audio normalization"],
            "forbidden_terms": [
                "react", "next.js", "api contract", "backend architecture", "database schema",
                "postgresql", "ci/cd", "docker", "unit test", "software deployment", "servicenow"
            ],
            "section_titles": {
                "architecture": "Creative Storytelling & Post-Production Framework",
                "workflow": "Raw Footage Ingestion to Final Render Workflow",
                "testing": "Audio-Visual QA, Color Accuracy & Pacing Review",
                "handover": "Final High-Resolution Masters & Project Files",
            }
        },
        "seo_marketing": {
            "display": "SEO & Digital Marketing",
            "profession": "SEO Strategist & Technical Optimization Specialist",
            "is_software": False,
            "domain": "Search Engine Optimization & Organic Growth",
            "visual_type": "seo_funnel",
            "default_tools": ["Google Search Console", "Ahrefs", "Semrush", "Screaming Frog", "Google Analytics 4"],
            "terminology": ["technical SEO audit", "keyword intent", "on-page optimization", "schema markup", "internal linking", "Core Web Vitals", "backlink profile", "crawl budget", "search ranking"],
            "forbidden_terms": [
                "react components", "api contracts", "backend microservices", "ci/cd pipeline",
                "docker container", "servicenow", "easylanguage"
            ],
            "section_titles": {
                "architecture": "Search Architecture & Organic Growth Blueprint",
                "workflow": "SEO Audit, Optimization & Ranking Pipeline",
                "testing": "Crawl Validation, SERP Verification & Performance Tracking",
                "handover": "SEO Audit Report, Keyword Matrix & Analytics Handover",
            }
        },
        "social_media_mgmt": {
            "display": "Social Media Management",
            "profession": "Social Media Manager & Community Strategist",
            "is_software": False,
            "domain": "Social Media Marketing & Brand Growth",
            "visual_type": "social_pipeline",
            "default_tools": ["Buffer", "Hootsuite", "Meta Business Suite", "Canva", "Sprout Social", "Notion"],
            "terminology": ["editorial calendar", "community engagement", "reach", "impressions", "hashtag strategy", "analytics report", "content pillars", "audience growth"],
            "forbidden_terms": [
                "react", "api contract", "backend architecture", "database schema",
                "ci/cd", "docker", "unit test", "software deployment"
            ],
            "section_titles": {
                "architecture": "Social Media Growth & Editorial Strategy",
                "workflow": "Content Ideation, Scheduling & Community Pipeline",
                "testing": "Quality Control, Brand Voice Alignment & Performance Metrics",
                "handover": "Social Calendar, Asset Library & Monthly Growth Report",
            }
        },
        "virtual_assistant": {
            "display": "Virtual & Executive Assistance",
            "profession": "Executive Virtual Assistant & Operations Coordinator",
            "is_software": False,
            "domain": "Executive Operations & Administrative Support",
            "visual_type": "operations_pipeline",
            "default_tools": ["Google Workspace", "Notion", "Slack", "Asana", "Trello", "Microsoft 365", "Calendly"],
            "terminology": ["inbox zero", "calendar scheduling", "travel coordination", "data organization", "SOP documentation", "executive correspondence", "task triage"],
            "forbidden_terms": [
                "react", "next.js", "api contract", "backend architecture", "database schema",
                "postgresql", "ci/cd", "docker", "unit test", "servicenow"
            ],
            "section_titles": {
                "architecture": "Operational Framework & Workflow Organization",
                "workflow": "Task Ingestion, Prioritization & Execution Pipeline",
                "testing": "Accuracy Verification, Confidentiality & Quality Standards",
                "handover": "Standard Operating Procedures (SOPs) & Daily Logs",
            }
        },
        "customer_support": {
            "display": "Customer Support & Success",
            "profession": "Customer Support & Client Success Specialist",
            "is_software": False,
            "domain": "Customer Experience & Service Operations",
            "visual_type": "support_funnel",
            "default_tools": ["Zendesk", "Intercom", "Freshdesk", "Gorgias", "Slack", "Help Scout"],
            "terminology": ["first response time (FRT)", "CSAT score", "ticket resolution", "escalation path", "macro templates", "knowledge base articles", "omnichannel support"],
            "forbidden_terms": [
                "react", "api contract", "backend architecture", "database schema",
                "ci/cd", "docker", "unit test", "servicenow"
            ],
            "section_titles": {
                "architecture": "Support Operations & Escalation Framework",
                "workflow": "Ticket Ingestion, Triage & Resolution Workflow",
                "testing": "CSAT Auditing, SLA Compliance & Response Quality Protocol",
                "handover": "Support Playbook, Macro Library & Resolution Reports",
            }
        },
        "finance_accounting": {
            "display": "Accounting & Financial Consulting",
            "profession": "Certified Financial Consultant & Bookkeeping Specialist",
            "is_software": False,
            "domain": "Corporate Finance, Accounting & Bookkeeping",
            "visual_type": "finance_pipeline",
            "default_tools": ["QuickBooks Online", "Xero", "Microsoft Excel", "Wave", "Gusto", "Stripe"],
            "terminology": ["bank reconciliation", "chart of accounts", "profit and loss (P&L)", "balance sheet", "cash flow forecast", "GAAP compliance", "accounts payable/receivable"],
            "forbidden_terms": [
                "react", "next.js", "api contract", "backend architecture", "ci/cd",
                "docker", "unit test", "software deployment", "servicenow"
            ],
            "section_titles": {
                "architecture": "Financial Control Framework & Ledger Structure",
                "workflow": "Transaction Ingestion, Reconciliation & Reporting Pipeline",
                "testing": "Reconciliation Audit, GAAP Compliance & Variance Analysis",
                "handover": "Reconciled Financial Statements, Tax Packs & Forecasts",
            }
        },
        "fullstack_web": {
            "display": "Full-Stack Web Development",
            "profession": "Full-Stack Solutions Architect & Software Engineer",
            "is_software": True,
            "domain": "Web Application & Software Engineering",
            "visual_type": "system_architecture",
            "default_tools": ["Node.js", "Docker", "AWS", "Git"],
            "terminology": ["RESTful API", "database schema design", "JWT authentication", "component modularity", "CI/CD pipeline", "responsive UI", "unit/integration testing", "containerization"],
            "forbidden_terms": [
                "servicenow update set", "easylanguage", "tradestation", "elementor", "divi"
            ],
            "section_titles": {
                "architecture": "Full-Stack System Architecture & Data Model",
                "workflow": "Agile Feature Development, Testing & Release Pipeline",
                "testing": "Automated Unit, Integration & End-to-End Testing Suite",
                "handover": "Production Codebase, CI/CD Runbook & Infrastructure Handover",
            }
        },
        "tradestation_trading": {
            "display": "TradeStation & Algorithmic Trading",
            "profession": "Algorithmic Trading Systems Engineer & Quantitative Developer",
            "is_software": True,
            "domain": "Quantitative Finance, Automated Execution & Algorithmic Trading",
            "visual_type": "system_architecture",
            "default_tools": ["TradeStation", "EasyLanguage", "Python", "Interactive Brokers API", "Pandas", "NumPy"],
            "terminology": ["EasyLanguage indicators", "order reconciliation", "broker SIM", "voting strategies", "strategy automation", "risk management", "fill execution"],
            "forbidden_terms": [
                "servicenow update set", "wordpress theme", "react frontend", "elementor"
            ],
            "section_titles": {
                "architecture": "Trading Engine Architecture & State Synchronization",
                "workflow": "Strategy Ingestion, Signal Voting & Broker Execution Pipeline",
                "testing": "SIM Paper Trading, Stress Testing & Fill Reconciliation",
                "handover": "Production Trading Code, Deployment Runbook & Strategy Config",
            }
        },
        "servicenow": {
            "display": "ServiceNow Architecture & Development",
            "profession": "Certified ServiceNow Solutions Architect & Lead Developer",
            "is_software": True,
            "domain": "Enterprise Service Management & Cloud Workflow",
            "visual_type": "servicenow_lifecycle",
            "default_tools": ["ServiceNow Studio", "Flow Designer", "IntegrationHub", "Service Portal", "Update Sets", "REST API Explorer"],
            "terminology": ["ITSM modules", "Business Rules", "Script Includes", "Flow Designer automation", "Service Catalog items", "REST/SOAP integrations", "Update Sets", "UAT sign-off", "ACL security"],
            "forbidden_terms": [
                "react components", "next.js", "django", "fastapi", "easylanguage", "wordpress"
            ],
            "section_titles": {
                "architecture": "ServiceNow Platform Architecture & Integration Design",
                "workflow": "Discovery, Configuration, UAT & Update Set Migration Pipeline",
                "testing": "ATF Automated Testing, UAT Protocol & Multi-Instance Validation",
                "handover": "Completed Update Sets, Configuration Runbook & Admin Handover",
            }
        },
        "cloud_devops": {
            "display": "Cloud Architecture & DevOps",
            "profession": "Senior DevOps & Cloud Infrastructure Engineer",
            "is_software": True,
            "domain": "Cloud Computing, Infrastructure as Code & Site Reliability",
            "visual_type": "devops_pipeline",
            "default_tools": ["AWS", "Terraform", "Docker", "Kubernetes", "GitHub Actions", "Prometheus", "Grafana"],
            "terminology": ["Infrastructure as Code", "Terraform modules", "CI/CD deployment", "Kubernetes clusters", "high availability", "zero-downtime deployment", "monitoring & alerting"],
            "forbidden_terms": [
                "servicenow update set", "easylanguage", "wordpress theme"
            ],
            "section_titles": {
                "architecture": "Cloud Infrastructure Architecture & Network Topology",
                "workflow": "IaC Provisioning, Containerization & CI/CD Pipeline",
                "testing": "Security Hardening, Load Testing & Automated Deployment Health Checks",
                "handover": "Terraform Codebase, CI/CD Pipelines & Operational Runbook",
            }
        },
        "data_engineering": {
            "display": "Data Engineering & Analytics",
            "profession": "Senior Data Engineer & Analytics Architect",
            "is_software": True,
            "domain": "Data Pipelines, Warehousing & Analytics",
            "visual_type": "data_pipeline",
            "default_tools": ["Python", "SQL", "Apache Airflow", "Snowflake", "dbt", "PostgreSQL", "Pandas"],
            "terminology": ["ETL/ELT pipeline", "data warehousing", "dbt transformations", "schema design", "data quality assertions", "Airflow DAGs", "analytical dashboards"],
            "forbidden_terms": [
                "servicenow update set", "easylanguage", "react frontend", "wordpress theme"
            ],
            "section_titles": {
                "architecture": "Data Pipeline Architecture & Warehouse Schema",
                "workflow": "Data Ingestion, Transformation & Orchestration Pipeline",
                "testing": "Data Integrity Validation, Schema Drift Checks & SLA Testing",
                "handover": "Production DAGs, Data Warehouse Models & Documentation",
            }
        },
        "ai_rag": {
            "display": "AI, RAG & Conversational Agents",
            "profession": "AI Systems Engineer & LLM Solutions Architect",
            "is_software": True,
            "domain": "Artificial Intelligence, LLM Applications & Vector Search",
            "visual_type": "ai_rag_pipeline",
            "default_tools": ["Python", "LangChain", "LlamaIndex", "ChromaDB", "Pinecone", "FastAPI", "OpenAI / Anthropic APIs"],
            "terminology": ["retrieval-augmented generation", "vector embeddings", "chunking strategy", "prompt guardrails", "similarity search", "hallucination mitigation", "evaluation benchmark"],
            "forbidden_terms": [
                "servicenow update set", "easylanguage", "wordpress theme"
            ],
            "section_titles": {
                "architecture": "RAG System Architecture & Vector Search Pipeline",
                "workflow": "Document Ingestion, Embedding, Retrieval & Generation Pipeline",
                "testing": "RAG Triad Evaluation (Context Relevance, Groundedness, Answer Quality)",
                "handover": "Production RAG Service, Embedding Index & Evaluation Report",
            }
        },
        "scraping_automation": {
            "display": "Web Scraping & Process Automation",
            "profession": "Automation Engineer & Web Scraping Specialist",
            "is_software": True,
            "domain": "Web Scraping, Data Extraction & Workflow Automation",
            "visual_type": "scraping_pipeline",
            "default_tools": ["Python", "Playwright", "Selenium", "BeautifulSoup", "Scrapy", "PostgreSQL", "Pandas"],
            "terminology": ["headless browser automation", "anti-bot bypass", "proxy rotation", "rate limiting", "data normalization", "automated scheduling"],
            "forbidden_terms": [
                "servicenow update set", "easylanguage", "wordpress theme"
            ],
            "section_titles": {
                "architecture": "Extraction Architecture & Anti-Detection Strategy",
                "workflow": "Crawling, Parsing, Cleaning & Structured Storage Pipeline",
                "testing": "Extraction Completeness Verification & Anti-Blocking Tests",
                "handover": "Automation Codebase, Clean Dataset Export & Scheduled Job Setup",
            }
        },
        "wordpress": {
            "display": "WordPress Development & Design",
            "profession": "Senior WordPress Developer & CMS Specialist",
            "is_software": True,
            "domain": "CMS Development & E-Commerce",
            "visual_type": "cms_pipeline",
            "default_tools": ["WordPress", "WooCommerce", "Elementor / Kadence", "PHP", "CSS", "MySQL"],
            "terminology": ["custom theme customization", "WooCommerce store", "speed optimization", "plugin configuration", "responsive layout", "SEO setup"],
            "forbidden_terms": [
                "servicenow update set", "easylanguage", "tradestation", "docker container"
            ],
            "section_titles": {
                "architecture": "WordPress Theme & CMS Architecture",
                "workflow": "Staging Setup, Page Design, Plugin Configuration & Go-Live",
                "testing": "Cross-Browser Compatibility, Mobile Responsiveness & Speed Checks",
                "handover": "Live WordPress Website, Admin Credentials & Editor Guide",
            }
        },
        "business_consulting": {
            "display": "Business Strategy & Consulting",
            "profession": "Senior Management Consultant & Business Strategist",
            "is_software": False,
            "domain": "Business Strategy, Market Research & Advisory",
            "visual_type": "strategy_funnel",
            "default_tools": ["Microsoft PowerPoint", "Microsoft Excel", "Tableau", "Notion", "Google Workspace"],
            "terminology": ["market research", "competitive landscape", "business model canvas", "financial projection", "SWOT analysis", "pitch deck", "strategic roadmap"],
            "forbidden_terms": [
                "react", "api contract", "backend architecture", "database schema",
                "ci/cd", "docker", "unit test", "software deployment"
            ],
            "section_titles": {
                "architecture": "Strategic Framework & Analytical Methodology",
                "workflow": "Discovery, Market Analysis, Synthesis & Roadmap Execution",
                "testing": "Assumptions Testing, Stakeholder Review & Viability Analysis",
                "handover": "Executive Strategy Deck, Financial Models & Implementation Plan",
            }
        },
        "general_professional": {
            "display": "Professional Consulting & Advisory",
            "profession": "Senior Professional Consultant & Specialist",
            "is_software": False,
            "domain": "Professional Services & Project Execution",
            "visual_type": "professional_workflow",
            "default_tools": ["Notion", "Google Workspace", "Microsoft 365", "Slack", "Asana"],
            "terminology": ["project charter", "milestone roadmap", "deliverable verification", "stakeholder communication", "risk mitigation", "quality standards"],
            "forbidden_terms": [
                "react components", "api contracts", "backend architecture", "ci/cd pipeline",
                "docker container", "servicenow update set"
            ],
            "section_titles": {
                "architecture": "Methodological Framework & Operational Strategy",
                "workflow": "Discovery, Structured Execution & Verification Pipeline",
                "testing": "Quality Assurance, Client Review & Acceptance Protocol",
                "handover": "Final Deliverables Package, Documentation & Knowledge Handover",
            }
        }
    }

    @classmethod
    def clean_upwork_jd(cls, raw_text: str) -> Tuple[str, str]:
        """Cleans Upwork job posting boilerplate and extracts job title."""
        if not raw_text:
            return "", "Client Project"

        text = raw_text.strip()
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        if not lines:
            return "", "Client Project"

        title = "Client Project"
        first_line = lines[0]
        if len(first_line) < 100 and not any(kw in first_line.lower() for kw in ["posted", "connects", "budget", "hourly", "$", "http"]):
            title = first_line

        # Remove Upwork boilerplate patterns
        cleaned = re.sub(r'Posted on \w+ \d{1,2}, \d{4}.*?(?=\n|$)', '', text, flags=re.IGNORECASE)
        cleaned = re.sub(r'Hourly Range:.*?(?=\n|$)', '', cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r'Est\.? Budget:.*?(?=\n|$)', '', cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r'Skills and Expertise:.*?(?=\n|$)', '', cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r'\b(?:Proposal Guidelines|Upwork Requirements|Connects to apply: \d+)\b.*?(?=\n|$)', '', cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r'\n{3,}', '\n\n', cleaned).strip()

        return cleaned or text, title

    @classmethod
    def extract_budget(cls, text: str) -> Dict[str, Any]:
        """Extracts client budget from job description."""
        hourly_pattern = re.compile(r'\$\s*(\d+(?:\.\d+)?)\s*-\s*\$\s*(\d+(?:\.\d+)?)\s*(?:/hr|hr|hour)?', re.IGNORECASE)
        m = hourly_pattern.search(text)
        if m:
            return {
                "type": "hourly",
                "min": float(m.group(1)),
                "max": float(m.group(2)),
                "raw": f"${m.group(1)} - ${m.group(2)}/hr"
            }
        fixed_pattern = re.compile(r'(?:fixed[- ]price|est\.?\s*budget|budget)[:\s]*\$\s*([\d,]+(?:\.\d+)?)', re.IGNORECASE)
        m2 = fixed_pattern.search(text)
        if m2:
            val = float(m2.group(1).replace(",", ""))
            return {
                "type": "fixed",
                "min": val,
                "max": val,
                "raw": f"${int(val):,}"
            }
        return {"type": "unknown", "min": None, "max": None, "raw": ""}

    @classmethod
    def extract_questions(cls, text: str) -> List[str]:
        """Extracts client screening questions from job description."""
        questions: List[str] = []
        seen = set()

        def add_q(q_str: str):
            clean_q = q_str.strip().rstrip(":")
            if len(clean_q) > 10 and clean_q.lower() not in seen:
                seen.add(clean_q.lower())
                questions.append(clean_q)

        # Numbered questions
        for q in re.findall(r'(?:^|\n)\s*\d+[\.\)]\s*([^\n]+)', text):
            if any(kw in q.lower() for kw in ["?", "experience", "portfolio", "rate", "available", "how", "what", "share", "sample"]):
                add_q(q)

        # Lines ending in ?
        for line in text.splitlines():
            line_s = line.strip()
            if line_s.endswith("?") and len(line_s) > 15:
                clean_line = re.sub(r'^(?:[-*•]|\d+[\.\)])\s*', '', line_s)
                add_q(clean_line)

        return questions

    @classmethod
    def analyze(cls, raw_jd: str, job_title_input: str = "") -> UniversalJobAnalysis:
        """Deep universal analysis of any job description."""
        clean_jd, auto_title = cls.clean_upwork_jd(raw_jd)
        effective_title = (job_title_input or "").strip()
        if not effective_title or effective_title in ("Client Project", "Upwork Client Project"):
            effective_title = auto_title or "Client Project"

        t = f"{effective_title}\n{clean_jd}\n{raw_jd}".lower()

        # Normalize text for matching
        norm_t = re.sub(r'[\-_/]', ' ', t)

        # 1. Dynamic Category Classification (Order matters: check distinct non-software first!)
        category = "general_professional"
        secondary_categories = []

        # Content Creation / Copywriting
        if any(k in norm_t for k in ["content creator", "content creation", "copywriting", "copywriter", "short form video", "reels", "tiktok", "scriptwriting", "content calendar", "social media content", "short form scripts", "video scripts"]):
            category = "content_creation"
        # Graphic Design / Branding
        elif any(k in norm_t for k in ["graphic designer", "graphic design", "brand identity", "logo design", "brand guideline", "brand guidelines", "typography system", "moodboard", "visual identity"]):
            category = "graphic_design"
        # Video Editing / Production
        elif any(k in norm_t for k in ["video editor", "video editing", "premiere pro", "davinci", "capcut", "after effects", "color grading", "rough cut", "sound design", "b roll", "podcast video"]):
            category = "video_editing"
        # Audio / Voiceover / Podcast
        elif any(k in norm_t for k in ["voiceover", "voice actor", "voice artist", "audio engineer", "podcast producer", "audio mastering", "audio editor"]):
            category = "general_professional"
        # SEO / Search Engine Optimization
        elif any(k in norm_t for k in ["seo specialist", "technical seo", "seo audit", "keyword research", "on page seo", "on page optimization", "backlinks", "serp"]):
            category = "seo_marketing"
        # Social Media Management
        elif any(k in norm_t for k in ["social media manager", "social media management", "community manager", "manage our instagram", "manage our social", "social media strategist"]):
            category = "social_media_mgmt"
        # Virtual Assistant / Executive Admin
        elif any(k in norm_t for k in ["virtual assistant", "executive assistant", "admin assistant", "administrative support", "calendar management", "email management", "inbox management"]):
            category = "virtual_assistant"
        # Customer Support / Helpdesk
        elif any(k in norm_t for k in ["customer support", "customer service", "helpdesk", "zendesk", "intercom", "ticket resolution", "freshdesk", "customer success"]):
            category = "customer_support"
        # TradeStation / Algo Trading
        elif any(k in norm_t for k in ["tradestation", "easylanguage", "algo trading", "algorithmic trading"]):
            category = "tradestation_trading"
        # Accounting / Finance / Bookkeeping
        elif any(k in norm_t for k in ["bookkeeper", "bookkeeping", "quickbooks", "xero", "financial analyst", "financial modeling", "bank reconciliation", "financial reconciliation", "p&l", "balance sheet", "tax preparation"]):
            category = "finance_accounting"
        # ServiceNow Development
        elif any(k in norm_t for k in ["servicenow", "itsm", "service catalog", "flow designer", "hrsd", "cmdb", "script includes"]):
            category = "servicenow"
        # Full-Stack Web Development / Web App / Backend / Python Developer
        elif any(k in norm_t for k in [
            "full stack", "fullstack", "web application", "saas application", "saas platform",
            "react and node", "frontend and backend", "web app developer", "software engineer",
            "software developer", "full stack developer", "python developer", "python backend",
            "backend developer", "api developer", "rest api", "web developer", "frontend developer",
            "fastapi", "django", "flask", "backend engineer", "software development"
        ]):
            category = "fullstack_web"
        # WordPress / CMS
        elif any(k in norm_t for k in ["wordpress", "woocommerce", "elementor", "wp theme", "wp plugin"]):
            category = "wordpress"
        # Cloud / DevOps / SRE
        elif any(k in norm_t for k in ["devops", "cloud engineer", "kubernetes", "terraform", "ci cd pipeline", "ci cd", "aws infra", "docker swarm"]):
            category = "cloud_devops"
        # Data Engineering / Analytics
        elif any(k in norm_t for k in ["data engineer", "data engineering", "etl pipeline", "airflow", "snowflake", "bigquery", "data warehouse"]):
            category = "data_engineering"
        # AI RAG / LLM
        elif any(k in norm_t for k in ["rag", "langchain", "llamaindex", "vector database", "embeddings", "ai chatbot", "llm agent"]):
            category = "ai_rag"
        # Web Scraping / Automation
        elif any(k in norm_t for k in ["scraper", "scraping", "playwright", "selenium", "beautifulsoup", "spider", "crawler", "data extraction"]):
            category = "scraping_automation"
        # Business Consulting / Strategy
        elif any(k in norm_t for k in ["business consultant", "management consultant", "market research", "business plan", "pitch deck", "feasibility study"]):
            category = "business_consulting"

        # Check secondary disciplines
        if category != "video_editing" and any(k in norm_t for k in ["video edit", "edit video", "capcut", "premiere"]):
            secondary_categories.append("video_editing")
        if category != "content_creation" and any(k in norm_t for k in ["copywriting", "write script", "scripts"]):
            secondary_categories.append("content_creation")
        if category != "graphic_design" and any(k in norm_t for k in ["graphic design", "design thumbnails", "canva"]):
            secondary_categories.append("graphic_design")
        if category != "seo_marketing" and any(k in norm_t for k in ["seo", "keyword"]):
            secondary_categories.append("seo_marketing")

        # Get profile data
        profile_info = cls.CATEGORY_PROFILES.get(category, cls.CATEGORY_PROFILES["general_professional"])
        is_software = profile_info["is_software"]
        category_display = profile_info["display"]
        profession = profile_info["profession"]
        industry_domain = profile_info["domain"]
        visual_type = profile_info["visual_type"]
        forbidden_terms = list(profile_info["forbidden_terms"])
        section_titles = dict(profile_info["section_titles"])

        # Dynamically extract profession if custom/unknown category or if title is specific
        if category == "general_professional":
            if any(k in norm_t for k in ["python", "api", "rest api", "software", "developer", "backend", "frontend", "fastapi", "django", "flask", "sql", "database"]):
                is_software = True
                forbidden_terms = ["servicenow update set", "easylanguage", "tradestation"]
            # Attempt to extract title from JD or first sentence
            for match_role in ["Voiceover Artist", "Audio Producer", "Podcast Producer", "Legal Consultant", "Medical Writer", "HR Consultant", "Recruiter", "Event Manager"]:
                if match_role.lower() in norm_t:
                    profession = f"Professional {match_role}"
                    category_display = match_role
                    break
            else:
                if effective_title and effective_title != "Client Project":
                    profession = f"{effective_title} Specialist"
                    category_display = effective_title

        # Dynamically adapt profession if title has specific clues
        if "lead" in t:
            profession = "Lead " + profession
        elif "senior" in t and "senior" not in profession.lower():
            profession = "Senior " + profession

        # 2. Extract Specific Tasks from JD
        extracted_tasks: List[str] = []
        # Find bullet points
        bullet_matches = re.findall(r'(?:^|\n)\s*[-*•]\s*([^\n]{15,140})', clean_jd)
        for b in bullet_matches:
            b_clean = b.strip()
            if not any(stop in b_clean.lower() for stop in ["requirements:", "must have:", "skills:", "about us:", "qualifications:"]):
                extracted_tasks.append(b_clean)

        if not extracted_tasks:
            # Fallback to sentences with action verbs
            for sent in re.split(r'[.\n]+', clean_jd):
                sent_s = sent.strip()
                if any(sent_s.lower().startswith(verb) for verb in [
                    "develop", "create", "build", "design", "write", "manage", "research",
                    "implement", "optimize", "edit", "produce", "audit", "coordinate", "deliver"
                ]) and 20 <= len(sent_s) <= 150:
                    extracted_tasks.append(sent_s)

        # 3. Extract Tools Mentioned in JD — with negation filtering
        # CRITICAL: First identify tools mentioned in prohibition/exclusion context
        # e.g. "Do not use PostgreSQL", "avoid Next.js", "without Django"
        # These must NOT be added to required_tools.
        NEGATION_PATTERNS = [
            r"do\s+not\s+(?:use|introduce|add|replace\s+\w+\s+with|include)\s+{tool}",
            r"(?:avoid|exclude|without|never\s+use|not\s+use|instead\s+of)\s+{tool}",
            r"(?:do\s+not|don't)\s+(?:replace\s+\w+\s+with|add|use|introduce)\s+{tool}",
            r"{tool}\s+(?:is\s+not\s+required|must\s+not|should\s+not|is\s+forbidden)",
            r"unless\s+explicitly\s+requested[^.]*{tool}",
            r"{tool}[^.]*unless\s+explicitly\s+requested",
        ]

        def is_negated(tool_name: str, text_lower: str) -> bool:
            """Returns True if the tool appears ONLY in a negation/exclusion context."""
            escaped = re.escape(tool_name.lower())
            # Check each negation pattern
            for pat_template in NEGATION_PATTERNS:
                pat = pat_template.replace("{tool}", escaped)
                if re.search(pat, text_lower, re.IGNORECASE):
                    return True
            # Broader: check if the tool appears in a sentence containing negation words
            # Find all sentences containing the tool
            sentences = re.split(r'[.\n]', text_lower)
            tool_sentences = [s for s in sentences if re.search(r'\b' + escaped + r'\b', s)]
            if tool_sentences:
                NEGATION_WORDS = {"not", "don't", "do not", "avoid", "without", "never",
                                   "exclude", "instead", "forbidden", "unless"}
                # If ALL sentences containing this tool have a negation word, it's negated
                all_negated = all(
                    any(neg in s for neg in NEGATION_WORDS)
                    for s in tool_sentences
                )
                if all_negated:
                    return True
            return False

        detected_tools: List[str] = []
        known_tools_pool = [
            "Canva", "CapCut", "Premiere Pro", "After Effects", "DaVinci Resolve", "Figma",
            "Illustrator", "Photoshop", "InDesign", "Notion", "Grammarly", "Google Workspace",
            "Google Docs", "Google Sheets", "Ahrefs", "Semrush", "Screaming Frog",
            "Google Search Console", "Google Analytics", "GA4", "Zendesk", "Intercom",
            "Freshdesk", "Gorgias", "QuickBooks", "Xero", "Excel", "Slack", "Asana",
            "Trello", "Buffer", "Hootsuite", "Meta Business Suite", "ServiceNow",
            "Flow Designer", "IntegrationHub",
            # Software engineering tools
            "React", "React.js", "Next.js", "Vue", "Angular", "TypeScript", "Tailwind CSS",
            "Node.js", "Express.js", "Express", "NestJS", "FastAPI", "Django", "Flask",
            "Spring Boot", "Ruby on Rails", "Laravel", "Go", "Rust",
            "PostgreSQL", "MySQL", "MongoDB", "SQLite", "Redis", "Cassandra",
            "Prisma", "Mongoose", "TypeORM", "Sequelize",
            "Docker", "Kubernetes", "AWS", "GCP", "Azure", "Vercel", "Netlify",
            "GitHub Actions", "GitLab CI", "Terraform", "Ansible",
            "Jest", "Supertest", "Pytest", "Cypress", "Playwright", "Vitest",
            "JWT", "OAuth", "GraphQL", "REST", "gRPC",
            "WordPress", "WooCommerce", "Elementor", "Shopify", "PHP", "Stripe", "PayPal",
            "Playwright", "Selenium", "LangChain", "Snowflake", "Pandas", "NumPy",
            "TradeStation", "EasyLanguage", "MetaTrader", "Interactive Brokers", "Python",
        ]

        for tool in known_tools_pool:
            tool_lower = tool.lower()
            # Must appear in JD text
            if not re.search(r'\b' + re.escape(tool_lower) + r'\b', t):
                continue
            # Must NOT be mentioned only in a negation context
            if is_negated(tool_lower, t):
                continue
            # Deduplicate (e.g. "React" and "React.js" both match "react")
            if not any(d.lower() == tool_lower or d.lower() == tool_lower.rstrip('.js') for d in detected_tools):
                detected_tools.append(tool)

        # Build final_tools from only what was explicitly detected in the JD
        # IMPORTANT: Do NOT pad with category defaults — if a tool isn't in the JD, omit it.
        final_tools = list(detected_tools)


        # 4. Extract Deliverables
        extracted_deliverables: List[str] = []
        deliverable_patterns = [
            r'deliver(?:able)?s?[:\s]*([^\n]+)',
            r'you will (?:receive|create|deliver|produce)[:\s]*([^\n]+)',
            r'output[:\s]*([^\n]+)'
        ]
        for pat in deliverable_patterns:
            m = re.search(pat, clean_jd, flags=re.IGNORECASE)
            if m:
                extracted_deliverables.append(m.group(1).strip())

        category_defaults = []
        if category == "content_creation":
            category_defaults = [
                "Monthly social media content calendar with publishing schedule",
                "Ready-to-publish short-form video scripts with hooks and CTAs",
                "Edited, high-resolution short-form video files (Reels / TikTok)",
                "Platform-optimized captions and hashtag recommendations",
                "Monthly content performance and audience engagement review"
            ]
        elif category == "graphic_design":
            category_defaults = [
                "Comprehensive brand identity guidelines (typography, color, usage)",
                "Vector master logo suite (AI, EPS, SVG, PNG transparent)",
                "Social media template kit (Figma / Canva editable files)",
                "Typography pairing and color hierarchy specifications",
                "Print-ready and digital export asset packages"
            ]
        elif category == "video_editing":
            category_defaults = [
                "Rough cut assembly for pacing and narrative flow approval",
                "Fine cut with color grading and dynamic audio sweetening",
                "Motion graphics titles, lower-thirds and subtitles / captions",
                "Full HD / 4K master video exports in designated aspect ratios",
                "Organized project archive with all media assets"
            ]
        elif category == "seo_marketing":
            category_defaults = [
                "Comprehensive technical SEO and Core Web Vitals audit",
                "High-intent keyword research matrix with difficulty analysis",
                "On-page optimization implementation (meta, H-tags, internal links)",
                "Competitor gap analysis and backlink acquisition roadmap",
                "Monthly SEO performance and ranking analytics dashboard"
            ]
        elif category == "virtual_assistant":
            category_defaults = [
                "Calendar and meeting scheduling system with buffer protocols",
                "Inbox zero management and daily executive triage summary",
                "Standard Operating Procedures (SOPs) for administrative routines",
                "Organized cloud filing and confidential records management",
                "Weekly task status reports and priorities tracker"
            ]
        elif category == "customer_support":
            category_defaults = [
                "Omnichannel support ticketing workflow and SLA triage matrix",
                "Standardized macro response templates for frequent inquiries",
                "Customer knowledge base / FAQ self-service articles",
                "Weekly ticket volume, resolution time, and CSAT reports",
                "Customer feedback escalation and product improvement log"
            ]
        elif category == "finance_accounting":
            category_defaults = [
                "Fully reconciled monthly bank and credit card accounts",
                "Up-to-date Profit & Loss, Balance Sheet, and Cash Flow statements",
                "Cleaned and standardized Chart of Accounts in QuickBooks / Xero",
                "Accounts payable/receivable aging schedule and tracking",
                "Year-end tax preparation package with complete audit trail"
            ]
        elif category == "servicenow":
            category_defaults = [
                "Configured ITSM incident, change, and request workflows",
                "Automated Flow Designer flows and custom Script Includes",
                "Service Catalog items with variables and client scripts",
                "Third-party REST integration endpoints and error handling",
                "Completed, tested Update Sets and deployment runbook"
            ]
        elif category == "fullstack_web":
            category_defaults = [
                "Modular, clean frontend interface and responsive layouts",
                "Secure backend REST API with token authentication and authorization",
                "Normalized database schema with indexes and migration scripts",
                "Automated unit and integration test suite with coverage report",
                "Containerized production deployment and setup documentation"
            ]
        else:
            category_defaults = [
                "Detailed project discovery report and alignment charter",
                f"Completed {effective_title} master deliverable package",
                "Comprehensive quality review, verification and test report",
                "Structured project files and organized asset handover",
                "Final walkthrough session and ongoing maintenance documentation"
            ]

        for d in category_defaults:
            if len(extracted_deliverables) >= 5:
                break
            if d not in extracted_deliverables and not any(d.lower() in ex.lower() for ex in extracted_deliverables):
                extracted_deliverables.append(d)


        # 5. Extract Client Business Objective & Main Problem
        first_p = clean_jd.split("\n\n")[0].replace("\n", " ").strip()
        client_objective = (
            f"Successfully execute '{effective_title}' with professional excellence, "
            f"structured milestone tracking, and measurable results."
        )
        if len(first_p) > 40:
            client_objective = first_p[:200].rstrip(".") + "."

        main_problem = (
            f"Ensuring high-quality, dependable execution of '{effective_title}' "
            f"without scope ambiguity, misaligned revisions, or delivery bottlenecks."
        )

        # 6. Tailored Clarification Questions
        questions = cls.extract_questions(raw_jd)
        if not questions:
            if category == "content_creation":
                questions = [
                    "Do you already have defined brand guidelines and visual assets, or will we establish the brand voice in Phase 1?",
                    "What are your primary distribution platforms for these videos (e.g., TikTok, Instagram Reels, YouTube Shorts)?"
                ]
            elif category == "graphic_design":
                questions = [
                    "Do you have existing brand assets or moodboards that reflect your preferred visual direction?",
                    "What are the primary media formats you will be outputting to (e.g. digital web/social vs. commercial print)?"
                ]
            elif category == "video_editing":
                questions = [
                    "How will raw footage be transferred (e.g. Google Drive, Dropbox, Frame.io), and what is the typical raw duration?",
                    "Do you have preferred audio/music licensing sources or brand subtitle styles to follow?"
                ]
            elif category == "seo_marketing":
                questions = [
                    "Do you currently have access to Google Search Console and Google Analytics 4 for this domain?",
                    "Are there specific geographic regions or competitor domains you want prioritized in the analysis?"
                ]
            elif category == "virtual_assistant":
                questions = [
                    "What primary software tools and communication channels does your team currently use (e.g., Slack, Notion, Asana)?",
                    "Are there specific recurring hours or time zones in which you require live daily coordination?"
                ]
            elif category == "servicenow":
                questions = [
                    "What ServiceNow release version (e.g., Washington DC / Xanadu) is your sub-production instance on?",
                    "Will API credentials and endpoint documentation for external integrations be available during Discovery?"
                ]
            elif category == "fullstack_web":
                questions = [
                    "Is there an existing codebase to extend, or is this a greenfield implementation from scratch?",
                    "Do you have existing Figma wireframes or UI designs ready, or will interface design be part of Discovery?"
                ]
                if "aws" in t:
                    questions.append("Which specific AWS hosting environment is already provisioned or preferred (e.g., ECS, Elastic Beanstalk, EC2)?")
                elif "subscription" in t or "billing" in t or "stripe" in t:
                    questions.append("Which subscription or payment provider should be integrated for billing, if any?")
            else:
                questions = [
                    "Do you have existing documentation or reference materials ready for the kickoff phase?",
                    "What is your target completion timeline or preferred review schedule for key milestones?"
                ]

        return UniversalJobAnalysis(
            raw_jd=raw_jd,
            clean_jd=clean_jd,
            job_title=effective_title,
            profession=profession,
            primary_category=category,
            category_display=category_display,
            secondary_categories=secondary_categories,
            is_software_engineering=is_software,
            industry_domain=industry_domain,
            client_business_objective=client_objective,
            main_problem=main_problem,
            specific_tasks=extracted_tasks[:6],
            required_skills=profile_info.get("terminology", [])[:6],
            required_tools=final_tools,
            deliverables=extracted_deliverables[:6],
            industry_terminology=profile_info.get("terminology", []),
            client_expectations=["On-time milestone delivery", "Clear communication", "High quality execution"],
            scope_and_constraints=["Strict adherence to project boundaries", "Client approval before phase progression"],
            clarification_questions=questions[:3],
            forbidden_terms=forbidden_terms,
            recommended_visual_type=visual_type,
            section_titles=section_titles,
            client_budget=cls.extract_budget(raw_jd),
            client_questions=cls.extract_questions(raw_jd),
        )
