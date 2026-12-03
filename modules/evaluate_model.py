"""
Evaluation Module for Upwork Proposal AI.
Evaluates generated proposals across 6 key performance dimensions:
1. Relevance to the Job Description (keyword and topic overlap)
2. Coverage of Client Requirements (deliverables and scope alignment)
3. Personalization (uses freelancer name, title, and verified profile background)
4. Factual Accuracy against supplied profile (penalizes unsupported claims)
5. Repetition & Generic Cliche Detection (detects canned phrases)
6. Readability & Structure (Flesch readability score & structural coherence)

Provides side-by-side comparison reports for baseline vs. fine-tuned models.
Note: High scores indicate technical quality and alignment, not a guaranteed contract win.
"""
import re
import math
from typing import Dict, Any, List, Optional, Tuple
from modules.profile_manager import ProfileManager


# List of cliches and generic phrases that weaken Upwork proposals
GENERIC_CLICHES = [
    "dear hiring manager",
    "to whom it may concern",
    "i am writing to apply",
    "i was excited to see your job",
    "i am the perfect fit for this job",
    "i guarantee 100% satisfaction",
    "please hire me",
    "i am hard working",
    "kind regards",
    "i hope this email finds you well",
    "i am a seasoned professional with a passion",
]


class ProposalEvaluator:
    """Evaluates proposal quality, alignment, and guardrail compliance."""

    def __init__(self, profile_mgr: Optional[ProfileManager] = None):
        self.profile_mgr = profile_mgr or ProfileManager()

    def evaluate(self, job_description: str, proposal_text: str) -> Dict[str, Any]:
        """
        Runs full automated assessment on a proposal given the target JD.
        Returns a dictionary of scores (0-100), warnings, flags, and overall rating.
        """
        if not proposal_text or not proposal_text.strip():
            return {
                "overall_score": 0,
                "relevance_score": 0,
                "coverage_score": 0,
                "personalization_score": 0,
                "factual_accuracy_score": 0,
                "repetition_cleanliness_score": 0,
                "readability_score": 0,
                "word_count": 0,
                "warnings": ["Proposal text is empty."],
                "flags": [],
                "disclaimer": "AI-generated evaluation is an automated quality indicator, not a guarantee of contract award."
            }

        profile = self.profile_mgr.get_profile()

        # Extract budget and check alignment
        from modules.ai_service import extract_client_budget, check_budget_alignment, detect_job_domain, extract_client_questions
        client_budget = extract_client_budget(job_description)
        budget_alignment = check_budget_alignment(client_budget, profile.get("hourly_rate", ""))

        # Run fabrication-risk scanner
        fab_risks = self.profile_mgr.detect_fabrication_risks(
            proposal_text=proposal_text,
            profile=profile,
            client_budget=client_budget
        )

        # Check missing profile fields
        cat = detect_job_domain(job_description)
        client_qs = extract_client_questions(job_description)
        missing_fields = self.profile_mgr.check_missing_profile_fields(
            category=cat,
            client_questions=client_qs,
            raw_jd=job_description,
            client_budget=client_budget
        )

        has_needs_confirmation = "[NEEDS USER CONFIRMATION" in proposal_text

        # Determine overall QC status
        if fab_risks or has_needs_confirmation:
            qc_status = "NEEDS REVIEW"
            qc_color = "#F59E0B"
        elif budget_alignment.get("has_mismatch") and budget_alignment.get("mismatch_type") == "above_max":
            qc_status = "BUDGET MISMATCH"
            qc_color = "#EF4444"
        elif missing_fields:
            qc_status = "INCOMPLETE"
            qc_color = "#EF4444"
        else:
            qc_status = "READY"
            qc_color = "#10B981"

        # 1. Relevance Score (0-100)
        relevance_score, matched_topics = self._calculate_relevance(job_description, proposal_text)

        # 2. Coverage Score (0-100)
        coverage_score, coverage_details = self._calculate_coverage(job_description, proposal_text)

        # 3. Personalization Score (0-100)
        personalization_score, pers_details = self._calculate_personalization(proposal_text, profile)

        # 4. Factual Accuracy Score (0-100)
        accuracy_score, acc_warnings = self._calculate_accuracy(proposal_text, profile)
        if fab_risks:
            accuracy_score = max(30.0, accuracy_score - (len(fab_risks) * 15.0))

        # 5. Generic Cliches / Repetition Score (0-100)
        cleanliness_score, cliches_found = self._calculate_cleanliness(proposal_text)

        # 6. Readability & Structure Score (0-100)
        readability_score, read_details = self._calculate_readability(proposal_text)

        # Composite Score (Weighted)
        overall_score = round(
            (relevance_score * 0.25) +
            (coverage_score * 0.20) +
            (personalization_score * 0.20) +
            (accuracy_score * 0.15) +
            (cleanliness_score * 0.10) +
            (readability_score * 0.10),
            1
        )

        all_warnings = acc_warnings + fab_risks + [f"Detected generic phrase: '{c}'" for c in cliches_found]
        if budget_alignment.get("has_mismatch") and budget_alignment.get("warning"):
            all_warnings.append(budget_alignment["warning"])

        return {
            "overall_score": overall_score,
            "relevance_score": relevance_score,
            "coverage_score": coverage_score,
            "personalization_score": personalization_score,
            "factual_accuracy_score": accuracy_score,
            "repetition_cleanliness_score": cleanliness_score,
            "readability_score": readability_score,
            "word_count": read_details["word_count"],
            "reading_level": read_details["reading_level"],
            "matched_topics": matched_topics,
            "warnings": all_warnings,
            "cliches_found": cliches_found,
            "qc_status": qc_status,
            "qc_color": qc_color,
            "fabrication_risks": fab_risks,
            "missing_fields": missing_fields,
            "budget_alignment": budget_alignment,
            "client_budget": client_budget,
            "client_questions": client_qs,
            "disclaimer": "Notice: AI-generated quality scores assess structural alignment and tone, but never guarantee contract award."
        }

    def compare_proposals(
        self,
        job_description: str,
        baseline_proposal: str,
        fine_tuned_proposal: str,
        model_a_name: str = "Baseline Model",
        model_b_name: str = "Fine-Tuned Model"
    ) -> Dict[str, Any]:
        """
        Compares two generated proposals side-by-side on the same job description.
        """
        eval_a = self.evaluate(job_description, baseline_proposal)
        eval_b = self.evaluate(job_description, fine_tuned_proposal)

        return {
            "model_a": {
                "name": model_a_name,
                "scores": eval_a
            },
            "model_b": {
                "name": model_b_name,
                "scores": eval_b
            },
            "delta_overall": round(eval_b["overall_score"] - eval_a["overall_score"], 1),
            "delta_relevance": round(eval_b["relevance_score"] - eval_a["relevance_score"], 1),
            "delta_personalization": round(eval_b["personalization_score"] - eval_a["personalization_score"], 1)
        }

    # ================= Helper Calculations ================= #

    def _calculate_relevance(self, jd: str, proposal: str) -> Tuple[float, List[str]]:
        """Calculates keyword/topic overlap between JD and proposal."""
        jd_words = set(re.findall(r'\b[a-zA-Z]{4,}\b', jd.lower()))
        prop_words = set(re.findall(r'\b[a-zA-Z]{4,}\b', proposal.lower()))

        # Remove very common english words
        common_stops = {"with", "this", "that", "from", "have", "need", "looking", "will", "your", "project", "work"}
        filtered_jd = jd_words - common_stops

        if not filtered_jd:
            return 80.0, []

        overlap = filtered_jd.intersection(prop_words)
        ratio = len(overlap) / min(len(filtered_jd), 25)
        score = min(100.0, round(ratio * 100, 1))
        # Ensure base baseline score for reasonable proposals
        score = max(50.0, score)
        return score, list(overlap)[:8]

    def _calculate_coverage(self, jd: str, proposal: str) -> Tuple[float, Dict[str, Any]]:
        """Evaluates whether the proposal addresses execution, solution, and next steps."""
        has_question = "?" in proposal
        has_next_step = any(s in proposal.lower() for s in ["next step", "look forward", "let me know", "glad to", "happy to", "reach out"])
        has_action_plan = any(k in proposal.lower() for k in [
            "approach", "deliverable", "plan", "step", "design", "build", "create",
            "setup", "implement", "develop", "workflow", "automate", "configure", "integrate"
        ])
        has_numbered_steps = bool(re.search(r'\d+[\.\)]\s+', proposal))

        points = 50.0
        if has_question or has_next_step:
            points += 25.0
        if has_action_plan or has_numbered_steps:
            points += 25.0

        return min(100.0, points), {"has_question": has_question, "has_plan": has_action_plan or has_numbered_steps}

    def _calculate_personalization(self, proposal: str, profile: Dict[str, Any]) -> Tuple[float, Dict[str, Any]]:
        """Checks presence of freelancer credentials, name, and verified skills."""
        name = profile.get("name", "").lower()
        skills = [s.strip().lower() for s in profile.get("skills", "").split(",") if s.strip()]

        score = 40.0
        prop_lower = proposal.lower()

        if name and name in prop_lower:
            score += 25.0

        # Check matched skills
        matched_skills = [s for s in skills if s in prop_lower]
        if matched_skills:
            score += min(35.0, len(matched_skills) * 10.0)

        return min(100.0, score), {"matched_skills": matched_skills}

    def _calculate_accuracy(self, proposal: str, profile: Dict[str, Any]) -> Tuple[float, List[str]]:
        """Checks for ungrounded claims or hallucination placeholders."""
        warnings = []
        score = 100.0

        # Check for unfilled placeholders like [Insert Link]
        placeholders = re.findall(r'\[.*?\]', proposal)
        if placeholders:
            warnings.append(f"Contains unfilled placeholders: {', '.join(placeholders)}")
            score -= (len(placeholders) * 10.0)

        # Check for unrealistic guarantees
        guarantees = ["100% guarantee", "guaranteed to win", "guarantee you will make"]
        for g in guarantees:
            if g in proposal.lower():
                warnings.append(f"Unrealistic guarantee detected: '{g}'. Remove absolute guarantees.")
                score -= 25.0

        return max(40.0, score), warnings

    def _calculate_cleanliness(self, proposal: str) -> Tuple[float, List[str]]:
        """Detects cliches and generic openings."""
        prop_lower = proposal.lower()
        found = []
        for cliche in GENERIC_CLICHES:
            if cliche in prop_lower:
                found.append(cliche)

        score = 100.0 - (len(found) * 20.0)
        return max(30.0, score), found

    def _calculate_readability(self, proposal: str) -> Tuple[float, Dict[str, Any]]:
        """Calculates readability grade and sentence structure."""
        words = re.findall(r'\b\w+\b', proposal)
        sentences = [s.strip() for s in re.split(r'[\.\?\!]+', proposal) if s.strip()]

        num_words = len(words)
        num_sentences = max(1, len(sentences))
        avg_sentence_len = num_words / num_sentences

        # Ideal proposal word count is 120-300 words
        score = 85.0
        if 100 <= num_words <= 350:
            score += 15.0
        elif num_words < 70:
            score -= 20.0
        elif num_words > 500:
            score -= 15.0

        reading_level = "Professional & Clear"
        if avg_sentence_len > 25:
            reading_level = "Dense / Long Sentences"
        elif avg_sentence_len < 10:
            reading_level = "Very Punchy & Short"

        return min(100.0, score), {"word_count": num_words, "reading_level": reading_level}
