"""
Database Manager for Upwork Proposal AI.
Manages SQLite tables for Profiles, Generated Proposals, and Dataset Examples.
"""
import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import pandas as pd
from config import DATABASE_PATH, DATA_DIR


class DatabaseManager:
    """Handles all SQLite interactions with prepared statements and transactions."""

    def __init__(self, db_path: Optional[Path] = None, seed_samples: bool = True):
        self.db_path = db_path or DATABASE_PATH
        self.seed_samples = seed_samples
        self.init_database()

    def get_connection(self) -> sqlite3.Connection:
        """Returns a configured SQLite connection with row factory enabled."""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def init_database(self) -> None:
        """Creates tables and indexes if they do not already exist."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # 1. Profile Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS profile (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    name TEXT NOT NULL,
                    title TEXT NOT NULL,
                    skills TEXT NOT NULL,
                    years_experience REAL NOT NULL DEFAULT 1.0,
                    technical_expertise TEXT,
                    previous_projects TEXT,
                    portfolio_links TEXT,
                    verified_achievements TEXT,
                    preferred_style TEXT,
                    hourly_rate TEXT DEFAULT '',
                    availability TEXT DEFAULT '',
                    platform_access TEXT DEFAULT '',
                    certifications TEXT DEFAULT '',
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Migrate existing databases — add new columns if they are missing
            existing_cols_cursor = conn.execute("PRAGMA table_info(profile)")
            existing_col_names = {row[1] for row in existing_cols_cursor.fetchall()}
            new_cols = [
                ("hourly_rate", "TEXT DEFAULT ''"),
                ("availability", "TEXT DEFAULT ''"),
                ("platform_access", "TEXT DEFAULT ''"),
                ("certifications", "TEXT DEFAULT ''"),
                ("work_experience", "TEXT DEFAULT ''"),
                ("technologies_cannot_use", "TEXT DEFAULT ''"),
                ("timezone", "TEXT DEFAULT ''"),
                ("communication_prefs", "TEXT DEFAULT ''"),
                ("verification_status", "TEXT DEFAULT '{}'"),
                ("upwork_profile_url", "TEXT DEFAULT ''"),
                ("client_feedback", "TEXT DEFAULT ''"),
            ]
            for col_name, col_def in new_cols:
                if col_name not in existing_col_names:
                    cursor.execute(f"ALTER TABLE profile ADD COLUMN {col_name} {col_def}")

            # 2. Proposals Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS proposals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_title TEXT NOT NULL,
                    job_description TEXT NOT NULL,
                    generated_proposal TEXT NOT NULL,
                    tone TEXT NOT NULL,
                    length TEXT NOT NULL,
                    model_used TEXT NOT NULL,
                    is_saved INTEGER DEFAULT 0,
                    docx_path TEXT,
                    proposal_data_json TEXT DEFAULT '',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Migrate proposals table if proposal_data_json is missing
            prop_cols_cursor = conn.execute("PRAGMA table_info(proposals)")
            prop_cols = {row[1] for row in prop_cols_cursor.fetchall()}
            if "proposal_data_json" not in prop_cols:
                cursor.execute("ALTER TABLE proposals ADD COLUMN proposal_data_json TEXT DEFAULT ''")

            # 3. Dataset Examples Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS dataset_examples (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id TEXT UNIQUE NOT NULL,
                    category TEXT NOT NULL,
                    job_description TEXT NOT NULL,
                    relevant_experience TEXT NOT NULL,
                    good_proposal TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'approved' CHECK (status IN ('approved', 'rejected', 'pending')),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Indexes for high performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_proposals_created ON proposals(created_at DESC)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_dataset_category ON dataset_examples(category)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_dataset_status ON dataset_examples(status)")

            conn.commit()

        # Seed profile and initial dataset if empty
        if self.seed_samples:
            self._seed_default_profile_if_empty()
            self._seed_dataset_from_csv_if_empty()

    def _seed_default_profile_if_empty(self) -> None:
        """Seeds a BLANK starter profile template if none exists.

        IMPORTANT: All default values are left empty so the user is forced to
        enter real, verified information.  No fake projects, PageSpeed scores,
        years of experience, or achievements are pre-filled.
        """
        profile = self.get_profile()
        if not profile:
            self.save_profile({
                "name": "",
                "title": "",
                "skills": "",
                "years_experience": 0.0,
                "technical_expertise": "",
                "previous_projects": "",
                "portfolio_links": "",
                "verified_achievements": "",
                "preferred_style": "Professional and concise",
                "hourly_rate": "",
                "availability": "",
                "platform_access": "",
                "certifications": "",
                "work_experience": "",
                "technologies_cannot_use": "",
                "timezone": "",
                "communication_prefs": "",
                "verification_status": "{}",
                "upwork_profile_url": "",
                "client_feedback": "",
            })

    def _seed_dataset_from_csv_if_empty(self) -> None:
        """Seeds or updates initial dataset examples from sample_proposals.csv."""
        csv_path = DATA_DIR / "sample_proposals.csv"
        if csv_path.exists():
            try:
                df = pd.read_csv(csv_path)
                for _, row in df.iterrows():
                    self.add_dataset_example(
                        job_id=str(row["job_id"]).strip(),
                        category=str(row["category"]).strip(),
                        job_description=str(row["job_description"]).strip(),
                        relevant_experience=str(row["relevant_experience"]).strip(),
                        good_proposal=str(row["good_proposal"]).strip(),
                        status="approved"
                    )
            except Exception as e:
                print(f"Warning: could not seed sample proposals: {e}")

    # ================= Profile Methods ================= #

    def get_profile(self) -> Optional[Dict[str, Any]]:
        """Retrieves freelancer profile."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM profile WHERE id = 1")
            row = cursor.fetchone()
            if row:
                return dict(row)
            return None

    def save_profile(self, data: Dict[str, Any]) -> None:
        """Saves or updates the freelancer profile (including new verified fields)."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO profile (
                    id, name, title, skills, years_experience,
                    technical_expertise, previous_projects, portfolio_links,
                    verified_achievements, preferred_style,
                    hourly_rate, availability, platform_access, certifications,
                    work_experience, technologies_cannot_use, timezone,
                    communication_prefs, verification_status,
                    upwork_profile_url, client_feedback,
                    updated_at
                ) VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(id) DO UPDATE SET
                    name = excluded.name,
                    title = excluded.title,
                    skills = excluded.skills,
                    years_experience = excluded.years_experience,
                    technical_expertise = excluded.technical_expertise,
                    previous_projects = excluded.previous_projects,
                    portfolio_links = excluded.portfolio_links,
                    verified_achievements = excluded.verified_achievements,
                    preferred_style = excluded.preferred_style,
                    hourly_rate = excluded.hourly_rate,
                    availability = excluded.availability,
                    platform_access = excluded.platform_access,
                    certifications = excluded.certifications,
                    work_experience = excluded.work_experience,
                    technologies_cannot_use = excluded.technologies_cannot_use,
                    timezone = excluded.timezone,
                    communication_prefs = excluded.communication_prefs,
                    verification_status = excluded.verification_status,
                    upwork_profile_url = excluded.upwork_profile_url,
                    client_feedback = excluded.client_feedback,
                    updated_at = CURRENT_TIMESTAMP
            """, (
                data.get("name", "").strip(),
                data.get("title", "").strip(),
                data.get("skills", "").strip(),
                float(data.get("years_experience", 0.0)),
                data.get("technical_expertise", "").strip(),
                data.get("previous_projects", "").strip(),
                data.get("portfolio_links", "").strip(),
                data.get("verified_achievements", "").strip(),
                data.get("preferred_style", "").strip(),
                data.get("hourly_rate", "").strip(),
                data.get("availability", "").strip(),
                data.get("platform_access", "").strip(),
                data.get("certifications", "").strip(),
                data.get("work_experience", "").strip(),
                data.get("technologies_cannot_use", "").strip(),
                data.get("timezone", "").strip(),
                data.get("communication_prefs", "").strip(),
                data.get("verification_status", "{}") if isinstance(data.get("verification_status"), str) else "{}",
                data.get("upwork_profile_url", "").strip(),
                data.get("client_feedback", "").strip(),
            ))
            conn.commit()

    # ================= Proposals Methods ================= #

    def save_proposal(
        self,
        job_title: str,
        job_description: str,
        generated_proposal: str,
        tone: str,
        length: str,
        model_used: str,
        is_saved: int = 1,
        docx_path: Optional[str] = None,
        proposal_data_json: Optional[str] = None
    ) -> int:
        """Saves a generated proposal to SQLite with optional complete structured data JSON."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO proposals (
                    job_title, job_description, generated_proposal,
                    tone, length, model_used, is_saved, docx_path, proposal_data_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (job_title, job_description, generated_proposal, tone, length, model_used, is_saved, docx_path, proposal_data_json or ""))
            conn.commit()
            return cursor.lastrowid if cursor.lastrowid is not None else 0

    def get_proposal_by_id(self, proposal_id: int) -> Optional[Dict[str, Any]]:
        """Returns a single proposal by its ID."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM proposals WHERE id = ?", (proposal_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def update_proposal_full(
        self,
        proposal_id: int,
        generated_proposal: str,
        proposal_data_json: str,
        docx_path: Optional[str] = None
    ) -> None:
        """Updates full text, docx path, and complete structured JSON of a saved proposal."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if docx_path:
                cursor.execute("""
                    UPDATE proposals 
                    SET generated_proposal = ?, proposal_data_json = ?, docx_path = ?
                    WHERE id = ?
                """, (generated_proposal, proposal_data_json, docx_path, proposal_id))
            else:
                cursor.execute("""
                    UPDATE proposals 
                    SET generated_proposal = ?, proposal_data_json = ?
                    WHERE id = ?
                """, (generated_proposal, proposal_data_json, proposal_id))
            conn.commit()

    def update_proposal_text(self, proposal_id: int, new_text: str, docx_path: Optional[str] = None) -> None:
        """Updates text of a saved proposal."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if docx_path:
                cursor.execute("UPDATE proposals SET generated_proposal = ?, docx_path = ? WHERE id = ?", (new_text, docx_path, proposal_id))
            else:
                cursor.execute("UPDATE proposals SET generated_proposal = ? WHERE id = ?", (new_text, proposal_id))
            conn.commit()

    def get_recent_proposals(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Returns the most recent generated proposals."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM proposals ORDER BY created_at DESC LIMIT ?", (limit,))
            return [dict(row) for row in cursor.fetchall()]

    def get_saved_proposals(self) -> List[Dict[str, Any]]:
        """Returns all proposals marked as saved."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM proposals WHERE is_saved = 1 ORDER BY created_at DESC")
            return [dict(row) for row in cursor.fetchall()]

    def delete_proposal(self, proposal_id: int) -> None:
        """Deletes a proposal by ID."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM proposals WHERE id = ?", (proposal_id,))
            conn.commit()

    # ================= Dataset Examples Methods ================= #

    def add_dataset_example(
        self,
        job_id: str,
        category: str,
        job_description: str,
        relevant_experience: str,
        good_proposal: str,
        status: str = "approved"
    ) -> int:
        """Adds or updates a dataset proposal example."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO dataset_examples (
                    job_id, category, job_description, relevant_experience, good_proposal, status
                ) VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(job_id) DO UPDATE SET
                    category = excluded.category,
                    job_description = excluded.job_description,
                    relevant_experience = excluded.relevant_experience,
                    good_proposal = excluded.good_proposal,
                    status = excluded.status
            """, (job_id, category, job_description, relevant_experience, good_proposal, status))
            conn.commit()
            return cursor.lastrowid if cursor.lastrowid is not None else 0

    def get_all_dataset_examples(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Fetches dataset examples, optionally filtered by status ('approved', 'rejected', 'pending')."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if status:
                cursor.execute("SELECT * FROM dataset_examples WHERE status = ? ORDER BY id DESC", (status,))
            else:
                cursor.execute("SELECT * FROM dataset_examples ORDER BY id DESC")
            return [dict(row) for row in cursor.fetchall()]

    def get_approved_dataset_examples(self) -> List[Dict[str, Any]]:
        """Fetches only approved dataset examples for RAG and model training."""
        return self.get_all_dataset_examples(status="approved")

    def update_example_status(self, example_id: int, new_status: str) -> None:
        """Updates the status of an example (approved/rejected/pending)."""
        if new_status not in ("approved", "rejected", "pending"):
            raise ValueError(f"Invalid status: {new_status}")
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE dataset_examples SET status = ? WHERE id = ?", (new_status, example_id))
            conn.commit()

    def update_example(
        self,
        example_id: int,
        category: str,
        job_description: str,
        relevant_experience: str,
        good_proposal: str,
        status: str
    ) -> None:
        """Updates all fields of an example."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE dataset_examples SET
                    category = ?,
                    job_description = ?,
                    relevant_experience = ?,
                    good_proposal = ?,
                    status = ?
                WHERE id = ?
            """, (category, job_description, relevant_experience, good_proposal, status, example_id))
            conn.commit()

    def delete_dataset_example(self, example_id: int) -> None:
        """Deletes a dataset example by ID."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM dataset_examples WHERE id = ?", (example_id,))
            conn.commit()

    def get_dataset_count(self, status: Optional[str] = None) -> int:
        """Returns count of dataset examples."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if status:
                cursor.execute("SELECT COUNT(*) FROM dataset_examples WHERE status = ?", (status,))
            else:
                cursor.execute("SELECT COUNT(*) FROM dataset_examples")
            return cursor.fetchone()[0]

    # ================= Dashboard Statistics ================= #

    def get_dashboard_stats(self) -> Dict[str, Any]:
        """Calculates aggregate statistics for the dashboard."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM proposals")
            total_proposals = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(DISTINCT job_title) FROM proposals")
            saved_jds = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM dataset_examples WHERE status = 'approved'")
            approved_examples = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM dataset_examples WHERE status = 'rejected'")
            rejected_examples = cursor.fetchone()[0]

        return {
            "total_proposals": total_proposals,
            "saved_jds": saved_jds,
            "approved_examples": approved_examples,
            "rejected_examples": rejected_examples,
        }
