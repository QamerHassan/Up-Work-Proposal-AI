"""
Training Data Preparation Module for Upwork Proposal AI.
Reads approved JD/proposal pairs from SQLite, cleans duplicates, formats into
instruction/chat structures (ChatML / Alpaca), splits into train/validation/test sets,
and exports JSONL datasets for LoRA fine-tuning.
"""
import json
import random
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
import pandas as pd
from database.db_manager import DatabaseManager
from modules.prompt_builder import PromptBuilder
from modules.profile_manager import ProfileManager
from config import TRAINING_DIR


class TrainingDataPreparer:
    """Prepares clean, leak-free instruction datasets for LLM fine-tuning."""

    def __init__(self, db: Optional[DatabaseManager] = None, profile_mgr: Optional[ProfileManager] = None):
        self.db = db or DatabaseManager()
        self.profile_mgr = profile_mgr or ProfileManager(db=self.db)

    def load_approved_data(self) -> List[Dict[str, Any]]:
        """Loads only approved examples from SQLite database."""
        return self.db.get_approved_dataset_examples()

    def clean_and_deduplicate(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Deduplicates records based on job_description content
        and removes low-quality / empty entries.
        """
        seen_jds = set()
        cleaned = []

        for rec in records:
            jd = rec.get("job_description", "").strip()
            proposal = rec.get("good_proposal", "").strip()

            # Filter short or incomplete records
            if len(jd) < 40 or len(proposal) < 50:
                continue

            # Deduplicate by normalized text snippet
            jd_key = " ".join(jd.lower().split()[:25])
            if jd_key in seen_jds:
                continue

            seen_jds.add(jd_key)
            cleaned.append(rec)

        return cleaned

    def format_as_chatml(self, record: Dict[str, Any], profile_context: str) -> Dict[str, Any]:
        """
        Converts a single record into standard OpenAI/HuggingFace chat format:
        messages: [system, user, assistant]
        """
        system_content = PromptBuilder.get_system_prompt()
        user_content = PromptBuilder.build_user_prompt(
            job_description=record.get("job_description", ""),
            freelancer_profile_context=profile_context,
            tone="Professional",
            length="Medium"
        )
        assistant_content = record.get("good_proposal", "").strip()

        return {
            "messages": [
                {"role": "system", "content": system_content},
                {"role": "user", "content": user_content},
                {"role": "assistant", "content": assistant_content}
            ],
            "metadata": {
                "job_id": record.get("job_id", ""),
                "category": record.get("category", "General")
            }
        }

    def split_dataset(
        self,
        records: List[Dict[str, Any]],
        train_ratio: float = 0.8,
        val_ratio: float = 0.1,
        test_ratio: float = 0.1,
        seed: int = 42
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Splits data cleanly into train, val, and test partitions with no overlap.
        """
        if not records:
            return [], [], []

        shuffled = list(records)
        random.seed(seed)
        random.shuffle(shuffled)

        n = len(shuffled)
        n_train = max(1, int(n * train_ratio))
        n_val = int(n * val_ratio)

        train_set = shuffled[:n_train]
        val_set = shuffled[n_train:n_train + n_val]
        test_set = shuffled[n_train + n_val:]

        # For very small datasets, ensure validation and test have at least 1 if n >= 3
        if n >= 3 and not val_set and len(train_set) > 1:
            val_set.append(train_set.pop())
        if n >= 3 and not test_set and len(train_set) > 1:
            test_set.append(train_set.pop())

        return train_set, val_set, test_set

    def prepare_and_export_jsonl(
        self,
        output_dir: Optional[Path] = None,
        train_ratio: float = 0.8,
        val_ratio: float = 0.1,
        test_ratio: float = 0.1
    ) -> Dict[str, Any]:
        """
        Full pipeline:
        1. Fetch approved records
        2. Clean and deduplicate
        3. Convert to ChatML instruction format
        4. Split into train/val/test
        5. Export to train.jsonl, val.jsonl, test.jsonl
        """
        target_dir = output_dir or TRAINING_DIR
        target_dir.mkdir(parents=True, exist_ok=True)

        raw_records = self.load_approved_data()
        cleaned_records = self.clean_and_deduplicate(raw_records)

        profile_context = self.profile_mgr.format_for_prompt()
        chatml_dataset = [self.format_as_chatml(r, profile_context) for r in cleaned_records]

        train_data, val_data, test_data = self.split_dataset(
            chatml_dataset,
            train_ratio=train_ratio,
            val_ratio=val_ratio,
            test_ratio=test_ratio
        )

        # Write JSONL files
        paths = {
            "train": target_dir / "train.jsonl",
            "val": target_dir / "val.jsonl",
            "test": target_dir / "test.jsonl"
        }

        self._write_jsonl(paths["train"], train_data)
        self._write_jsonl(paths["val"], val_data)
        self._write_jsonl(paths["test"], test_data)

        return {
            "total_approved_raw": len(raw_records),
            "total_cleaned": len(cleaned_records),
            "train_count": len(train_data),
            "val_count": len(val_data),
            "test_count": len(test_data),
            "train_path": str(paths["train"]),
            "val_path": str(paths["val"]),
            "test_path": str(paths["test"])
        }

    def _write_jsonl(self, file_path: Path, items: List[Dict[str, Any]]) -> None:
        """Writes list of dicts to a JSON Lines file."""
        with open(file_path, "w", encoding="utf-8") as f:
            for item in items:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
