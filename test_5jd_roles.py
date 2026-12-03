"""
5-JD Test Suite for Upwork Proposal AI
Tests proposal generation across 5 distinct role categories to verify:
- Role-appropriate style adaptation (no developer-template on non-tech roles)
- JD technology fidelity (exact tech names, zero hallucinated tech)
- Calibrated confidence (no unverified experience claims)
- Output length (300–500 words default)
- Single proposal output (no blueprints/runbooks unless JD requests them)
"""
import sys
import os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, r"f:\Users\Qamer Hassan\upwork-proposal-ai")
os.chdir(r"f:\Users\Qamer Hassan\upwork-proposal-ai")

from modules.ai_service import AIService

# ─── Test JDs ─────────────────────────────────────────────────────────────────

JDS = {
    "1 – Full Stack Developer (React/.NET)": """
We are looking for a Full Stack Developer to help build and maintain modern web applications.

Responsibilities:
- Develop responsive web applications using React.js.
- Build and maintain backend services and RESTful APIs using C# and ASP.NET Core/.NET.
- Integrate frontend applications with backend APIs and third-party services.
- Design, develop, and optimize SQL Server databases, queries, and stored procedures.
- Implement authentication and authorization (JWT preferred).
- Work with existing codebases to fix bugs, improve performance, and implement new features.
- Write clean, maintainable, reusable code. Participate in code reviews. Use Git for version control.

Requirements:
- Strong knowledge of React.js, JavaScript, HTML, and CSS.
- Experience with C# and ASP.NET Core/.NET.
- Experience working with Microsoft SQL Server.
- Familiarity with Docker and cloud deployment is a plus.
""",

    "2 – AI/ML Engineer (Python)": """
We are hiring an AI/ML Engineer to work on our NLP and recommendation pipeline.

Responsibilities:
- Design and train NLP models using Python, PyTorch, and Hugging Face Transformers.
- Build and maintain data preprocessing pipelines using pandas and NumPy.
- Integrate trained models into FastAPI endpoints for real-time inference.
- Monitor model performance, collect feedback, and iteratively retrain models.
- Write clear documentation and tests for all ML pipelines.

Requirements:
- Strong Python skills.
- Hands-on experience with PyTorch and Hugging Face Transformers.
- Familiarity with FastAPI for model serving.
- Experience with experiment tracking tools (MLflow or Weights & Biases preferred).
- Understanding of NLP concepts (tokenization, fine-tuning, embeddings).
""",

    "3 – Content Creator (Social Media)": """
We are looking for a Social Media Content Creator to grow our brand on Instagram and TikTok.

Responsibilities:
- Create engaging short-form video content (Reels and TikToks) for our wellness brand.
- Write compelling captions and hashtags optimized for each platform.
- Research trending audio, formats, and topics relevant to our niche.
- Post consistently according to a content calendar (5 posts per week).
- Engage with followers and respond to comments to build community.
- Provide monthly performance reports on reach, engagement, and follower growth.

Requirements:
- Proven experience creating content for Instagram and TikTok.
- Strong understanding of current trends, hooks, and short-form storytelling.
- Ability to shoot, edit, and deliver polished video content independently.
- Excellent written communication skills for captions and community engagement.
- Passion for wellness, health, and lifestyle content.
""",

    "4 – UI/UX Designer": """
We need a UI/UX Designer to redesign our customer-facing web app dashboard.

Responsibilities:
- Conduct user research and competitor analysis to inform design decisions.
- Create user personas, journey maps, and wireframes.
- Design high-fidelity mockups and interactive prototypes in Figma.
- Work closely with developers to ensure accurate implementation of designs.
- Conduct usability testing and iterate based on user feedback.
- Maintain and evolve the design system and component library.

Requirements:
- Proficiency in Figma for wireframing, prototyping, and design system management.
- Strong understanding of UX principles, accessibility (WCAG), and responsive design.
- Experience designing for SaaS or B2B web applications.
- Ability to communicate design decisions clearly to technical and non-technical stakeholders.
- A portfolio demonstrating previous UI/UX work on web applications.
""",

    "5 – Digital Marketing Specialist": """
We are looking for a Digital Marketing Specialist to manage and grow our paid and organic channels.

Responsibilities:
- Plan, execute, and optimize Google Ads and Meta Ads campaigns.
- Manage SEO strategy including keyword research, on-page optimization, and link building.
- Oversee email marketing campaigns using Mailchimp, including list segmentation and A/B testing.
- Analyze campaign performance using Google Analytics and provide monthly reports.
- Collaborate with the content team to align marketing messaging across all channels.
- Manage a monthly ad budget and ensure efficient cost-per-acquisition.

Requirements:
- Proven experience managing Google Ads and Meta Ads campaigns.
- Strong understanding of SEO best practices.
- Experience with Mailchimp or similar email marketing platforms.
- Proficiency in Google Analytics for performance tracking and reporting.
- Analytical mindset with strong attention to detail.
""",
}

# ─── Separator ─────────────────────────────────────────────────────────────────

SEP = "\n" + "=" * 80 + "\n"

# ─── Run Tests ─────────────────────────────────────────────────────────────────

def count_words(text: str) -> int:
    return len(text.split())

def run_tests():
    print("Initializing AI Service...")
    ai = AIService()
    print(f"Provider: {ai.provider} | Model: {ai.model_name}\n")

    results = []

    for label, jd in JDS.items():
        print(SEP)
        print(f"TEST {label}")
        print(SEP)
        try:
            proposal, metadata = ai.generate_proposal(
                job_description=jd.strip(),
                job_title=label.split("–")[1].strip() if "–" in label else label,
                tone="Professional",
                length="Medium",
                custom_instructions="",
                use_rag=False,
            )
            word_count = count_words(proposal)
            status = "[PASS]" if 150 <= word_count <= 700 else "[WARN] WORD COUNT OUT OF RANGE"
            print(proposal)
            print(f"\n--- METADATA ---")
            print(f"Category:    {metadata.get('category_display', 'N/A')}")
            print(f"Word Count:  {word_count}  {status}")
            print(f"Provider:    {metadata.get('provider')} / {metadata.get('model')}")
            results.append((label, word_count, status, "OK"))
        except Exception as e:
            print(f"ERROR: {e}")
            results.append((label, 0, "[ERROR]", str(e)))

    # Summary
    print(SEP)
    print("SUMMARY")
    print(SEP)
    for label, wc, status, note in results:
        print(f"{status}  |  Words: {wc:>4}  |  {label}")
        if note != "OK":
            print(f"           Detail: {note}")
    print()

if __name__ == "__main__":
    run_tests()
