"""
Retrieval-Augmented Generation (RAG) Module for Upwork Proposal AI.
Enables semantic search over approved winning proposals to provide few-shot
in-context guidance during proposal generation.
"""
from typing import List, Dict, Any, Optional
import numpy as np
from database.db_manager import DatabaseManager
from config import RETRIEVAL_TOP_K


class RetrievalEngine:
    """
    RAG engine that indexes approved proposal examples and retrieves the top-K
    most relevant past proposals for any new Job Description.
    Supports TF-IDF Cosine Vectorization natively (zero API cost, instant offline CPU)
    and can connect to ChromaDB if configured.
    """

    def __init__(self, db: Optional[DatabaseManager] = None, top_k: int = RETRIEVAL_TOP_K):
        self.db = db or DatabaseManager()
        self.top_k = top_k
        self._vectorizer = None
        self._tfidf_matrix = None
        self._indexed_examples: List[Dict[str, Any]] = []
        self._refresh_index()

    def _refresh_index(self) -> None:
        """Loads all approved examples from SQLite and builds the retrieval index."""
        self._indexed_examples = self.db.get_approved_dataset_examples()
        if not self._indexed_examples:
            self._vectorizer = None
            self._tfidf_matrix = None
            return

        # Prepare corpus: combine job_description, category, and relevant_experience
        corpus = [
            f"{ex.get('category', '')} {ex.get('job_description', '')} {ex.get('relevant_experience', '')}"
            for ex in self._indexed_examples
        ]

        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            self._vectorizer = TfidfVectorizer(
                stop_words="english",
                ngram_range=(1, 2),
                max_features=5000
            )
            self._tfidf_matrix = self._vectorizer.fit_transform(corpus)
        except Exception as e:
            print(f"Warning: could not initialize TF-IDF index: {e}")
            self._vectorizer = None
            self._tfidf_matrix = None

    def search_similar_proposals(
        self,
        job_description: str,
        k: Optional[int] = None,
        category: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieves top-K approved examples most similar to the provided job description.
        Filters strictly by job category to prevent poisoning prompts with unrelated domains.
        """
        if not job_description or not job_description.strip():
            return []

        # Ensure index reflects latest approved examples
        self._refresh_index()

        if not self._indexed_examples or self._vectorizer is None or self._tfidf_matrix is None:
            return []

        limit = k or self.top_k

        # Category compatibility map
        category_compat = {
            "wordpress": ["web development", "wordpress", "web design"],
            "web_design": ["web development", "web design", "frontend"],
            "ecommerce": ["web development", "wordpress", "ecommerce"],
            "ai_rag": ["ai / machine learning", "ai", "machine learning"],
            "ai_chatbot": ["ai / machine learning", "ai", "machine learning"],
            "tradestation": ["trading", "fintech", "algorithmic trading", "easylanguage"],
            "trading": ["trading", "fintech", "algorithmic trading", "easylanguage"],
            "fintech": ["trading", "fintech", "algorithmic trading"],
            "scraping": ["python", "automation & scraping"],
            "python_automation": ["python", "automation & scraping"],
            "database_sql": ["sql / database", "sql", "database"],
            "fullstack": ["web development", "full stack", "frontend", "api / backend"],
            "frontend": ["web development", "frontend"],
            "backend": ["api / backend", "python", "web development"]
        }

        cat_key = (category or "").lower()
        allowed_categories = []
        for key, comp_cats in category_compat.items():
            if key in cat_key:
                allowed_categories = comp_cats
                break

        # If category is specified but not in compat table, restrict to that category name
        if not allowed_categories and cat_key and cat_key not in ("general", "general_software"):
            allowed_categories = [cat_key]

        try:
            from sklearn.metrics.pairwise import cosine_similarity
            query_vec = self._vectorizer.transform([job_description])
            sim_scores = cosine_similarity(query_vec, self._tfidf_matrix).flatten()

            top_indices = np.argsort(sim_scores)[::-1]
            results = []
            for idx in top_indices:
                score = float(sim_scores[idx])
                example = dict(self._indexed_examples[idx])
                ex_cat = example.get("category", "").lower()

                # If category filter is active, skip incompatible categories
                if allowed_categories:
                    if not any(allowed in ex_cat for allowed in allowed_categories):
                        continue

                # Meaningful similarity threshold (prevent weak irrelevant matches)
                if score >= 0.10:
                    example["similarity_score"] = round(score, 4)
                    results.append(example)
                    if len(results) >= limit:
                        break

            # Safe debug logging of retrieved examples
            retrieved_summary = [f"ID:{ex.get('job_id')}({ex.get('category')}, sim:{ex.get('similarity_score')})" for ex in results]
            if results:
                print(f"[RAG Retrieval] Category: '{cat_key}' -> Retrieved {len(results)} matches: {', '.join(retrieved_summary)}")
            else:
                print(f"[RAG Retrieval] Category: '{cat_key}' -> No domain-relevant examples found in dataset (isolated).")

            return results
        except Exception as e:
            print(f"Error during proposal retrieval: {e}")
            return []

    def format_examples_for_prompt(self, examples: List[Dict[str, Any]]) -> str:
        """Formats retrieved approved proposals into clean few-shot prompt context."""
        if not examples:
            return ""

        formatted_blocks = [
            "--- REFERENCE PROPOSAL EXAMPLES (STRUCTURAL & TONE REFERENCE ONLY) ---\n"
            "CRITICAL ANTI-FABRICATION RULE:\n"
            "The examples below are purely illustrative references for style, tone, and proposal structure.\n"
            "DO NOT copy any past project claims, metrics, user counts, scraping volumes (e.g. 12k SKUs), company names, or performance stats from these examples into your proposal.\n"
            "DO NOT invent any past projects. State your proposed architecture for THIS client's project.\n"
            "You must ONLY use factual claims, rates, and URLs explicitly provided in the FREELANCER VERIFIED PROFILE.\n"
        ]
        for idx, ex in enumerate(examples, 1):
            formatted_blocks.append(
                f"[Example #{idx} - Category: {ex.get('category', 'General')} (Similarity: {ex.get('similarity_score', 'N/A')})]\n"
                f"Job Context: {ex.get('job_description', '')[:250]}...\n"
                f"Freelancer Angle: {ex.get('relevant_experience', '')}\n"
                f"Approved Proposal:\n{ex.get('good_proposal', '')}\n"
            )
        formatted_blocks.append("--- END APPROVED EXAMPLES ---")
        return "\n".join(formatted_blocks)
