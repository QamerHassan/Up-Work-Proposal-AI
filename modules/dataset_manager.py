"""
Dataset Manager Module for Upwork Proposal AI.
Handles CSV, TXT, DOCX, and PDF dataset imports, validation, category assignment,
rejection filtering, and CSV export.
"""
import io
import re
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
import pandas as pd
from database.db_manager import DatabaseManager
from config import SUPPORTED_CATEGORIES

MANDATORY_COLUMNS = ["job_id", "category", "job_description", "relevant_experience", "good_proposal"]


class DatasetManager:
    """Manages the proposal dataset for RAG and fine-tuning."""

    def __init__(self, db: Optional[DatabaseManager] = None):
        self.db = db or DatabaseManager()

    def validate_dataframe(self, df: pd.DataFrame) -> Tuple[bool, List[str]]:
        """
        Validates that a DataFrame conforms to the required dataset schema:
        job_id, category, job_description, relevant_experience, good_proposal.
        """
        errors = []
        # Case-insensitive column matching
        existing_cols = {col.strip().lower(): col for col in df.columns}
        missing_cols = [col for col in MANDATORY_COLUMNS if col.lower() not in existing_cols]

        if missing_cols:
            errors.append(f"Missing required columns: {', '.join(missing_cols)}")
            return False, errors

        if len(df) == 0:
            errors.append("The uploaded file contains no data rows.")
            return False, errors

        return True, errors

    def import_csv(self, file_content_or_path, default_status: str = "approved") -> Tuple[int, List[str]]:
        """
        Validates and imports a CSV file into the database.
        Returns (success_count, error_messages).
        """
        errors = []
        try:
            if isinstance(file_content_or_path, (str, Path)):
                df = pd.read_csv(file_content_or_path)
            elif hasattr(file_content_or_path, "read"):
                # File-like object (e.g. Streamlit UploadedFile)
                file_content_or_path.seek(0)
                df = pd.read_csv(file_content_or_path)
            elif isinstance(file_content_or_path, bytes):
                df = pd.read_csv(io.BytesIO(file_content_or_path))
            else:
                raise ValueError("Unsupported input type for CSV import.")
        except Exception as e:
            return 0, [f"Could not parse CSV file: {str(e)}"]

        is_valid, validation_errors = self.validate_dataframe(df)
        if not is_valid:
            return 0, validation_errors

        # Normalize column names
        col_map = {col: col.strip().lower() for col in df.columns}
        df = df.rename(columns=col_map)

        success_count = 0
        for row_num, (_, row) in enumerate(df.iterrows(), start=1):
            job_id = str(row.get("job_id", "")).strip()
            if not job_id or job_id == "nan":
                job_id = f"JOB-{row_num:04d}"

            cat = str(row.get("category", "")).strip()
            if not cat or cat == "nan":
                cat = "General Freelancing"

            jd = str(row.get("job_description", "")).strip()
            exp = str(row.get("relevant_experience", "")).strip()
            prop = str(row.get("good_proposal", "")).strip()

            if not jd or not prop:
                errors.append(f"Row {row_num} skipped: job_description or good_proposal is empty.")
                continue

            status = str(row.get("status", default_status)).strip().lower()
            if status not in ("approved", "rejected", "pending"):
                status = default_status

            try:
                self.db.add_dataset_example(
                    job_id=job_id,
                    category=cat,
                    job_description=jd,
                    relevant_experience=exp,
                    good_proposal=prop,
                    status=status
                )
                success_count += 1
            except Exception as e:
                errors.append(f"Row {row_num} ({job_id}) failed: {str(e)}")

        return success_count, errors

    def import_single_example(
        self,
        job_id: str,
        category: str,
        job_description: str,
        relevant_experience: str,
        good_proposal: str,
        status: str = "approved"
    ) -> int:
        """Adds a single example to the dataset."""
        return self.db.add_dataset_example(
            job_id=job_id.strip(),
            category=category.strip(),
            job_description=job_description.strip(),
            relevant_experience=relevant_experience.strip(),
            good_proposal=good_proposal.strip(),
            status=status
        )

    def extract_text_from_file(self, uploaded_file) -> str:
        """
        Extracts plain text from TXT, PDF, or DOCX uploaded file.
        """
        filename = getattr(uploaded_file, "name", "").lower()
        if hasattr(uploaded_file, "getvalue"):
            file_bytes = uploaded_file.getvalue()
        elif hasattr(uploaded_file, "read"):
            file_bytes = uploaded_file.read()
        elif isinstance(uploaded_file, bytes):
            file_bytes = uploaded_file
        else:
            return ""

        if filename.endswith(".docx"):
            from docx import Document
            doc = Document(io.BytesIO(file_bytes))
            return "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
        elif filename.endswith(".pdf"):
            try:
                import fitz  # PyMuPDF
                pdf_doc = fitz.open(stream=file_bytes, filetype="pdf")
                text = ""
                for page in pdf_doc:
                    text += page.get_text() + "\n"
                return text.strip()
            except ImportError:
                import pdfplumber
                with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                    return "\n".join([page.extract_text() or "" for page in pdf.pages])
        else:
            # Fallback to UTF-8 text with fallback to latin-1
            try:
                return file_bytes.decode("utf-8").strip()
            except UnicodeDecodeError:
                return file_bytes.decode("latin-1", errors="replace").strip()

    def get_all_examples(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Returns all examples, optionally filtered by status."""
        return self.db.get_all_dataset_examples(status=status)

    def get_approved_examples(self) -> List[Dict[str, Any]]:
        """Returns only approved examples (never rejected or pending)."""
        return self.db.get_approved_dataset_examples()

    def update_example_status(self, example_id: int, status: str) -> None:
        """Marks example as approved, rejected, or pending."""
        self.db.update_example_status(example_id, status)

    def update_example(
        self,
        example_id: int,
        category: str,
        job_description: str,
        relevant_experience: str,
        good_proposal: str,
        status: str
    ) -> None:
        """Updates full example fields."""
        self.db.update_example(example_id, category, job_description, relevant_experience, good_proposal, status)

    def delete_example(self, example_id: int) -> None:
        """Removes an example from the dataset."""
        self.db.delete_dataset_example(example_id)

    def export_to_csv(self, status: Optional[str] = None) -> str:
        """Exports examples to a CSV string."""
        examples = self.get_all_examples(status=status)
        if not examples:
            df = pd.DataFrame(columns=MANDATORY_COLUMNS + ["status"])
        else:
            df = pd.DataFrame(examples)
            # Retain standard columns
            cols = [c for c in ["job_id", "category", "job_description", "relevant_experience", "good_proposal", "status"] if c in df.columns]
            df = df[cols]
        return df.to_csv(index=False)
