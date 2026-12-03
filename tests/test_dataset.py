"""
Unit tests for Dataset Manager and Validation (modules/dataset_manager.py).
"""
import io
import pandas as pd
import pytest
from database.db_manager import DatabaseManager
from modules.dataset_manager import DatasetManager, MANDATORY_COLUMNS


@pytest.fixture
def temp_db(tmp_path):
    """Provides a fresh temporary SQLite database without seeding."""
    test_db_path = tmp_path / "test_upwork.db"
    return DatabaseManager(db_path=test_db_path, seed_samples=False)


def test_dataset_schema_validation(temp_db):
    """Checks that missing mandatory columns are caught and reported."""
    manager = DatasetManager(db=temp_db)

    # Missing good_proposal column
    bad_df = pd.DataFrame([{
        "job_id": "TEST-1",
        "category": "Python",
        "job_description": "Scrape website",
        "relevant_experience": "Playwright expert"
    }])

    is_valid, errors = manager.validate_dataframe(bad_df)
    assert not is_valid
    assert any("good_proposal" in err for err in errors)

    # Valid dataframe
    good_df = pd.DataFrame([{
        "job_id": "TEST-1",
        "category": "Python",
        "job_description": "Scrape website",
        "relevant_experience": "Playwright expert",
        "good_proposal": "Hi, I can build this Playwright scraper."
    }])

    is_valid, errors = manager.validate_dataframe(good_df)
    assert is_valid
    assert len(errors) == 0


def test_import_and_status_filtering(temp_db):
    """Verifies that rejected and unapproved proposals are NEVER returned in approved set."""
    manager = DatasetManager(db=temp_db)

    # Add approved proposal
    manager.import_single_example(
        job_id="APP-01",
        category="Python",
        job_description="Build a FastAPI app",
        relevant_experience="FastAPI pro",
        good_proposal="I can build your FastAPI backend with clean pydantic models.",
        status="approved"
    )

    # Add rejected proposal
    manager.import_single_example(
        job_id="REJ-01",
        category="Python",
        job_description="Low quality job",
        relevant_experience="None",
        good_proposal="Pls hire me sir I can do everything",
        status="rejected"
    )

    # Add pending proposal
    manager.import_single_example(
        job_id="PEN-01",
        category="AI",
        job_description="Uncertain project",
        relevant_experience="NLP",
        good_proposal="Initial draft proposal pending review",
        status="pending"
    )

    all_examples = manager.get_all_examples()
    assert len(all_examples) == 3

    approved = manager.get_approved_examples()
    assert len(approved) == 1
    assert approved[0]["job_id"] == "APP-01"

    # Verify rejected is strictly excluded
    job_ids = [ex["job_id"] for ex in approved]
    assert "REJ-01" not in job_ids
    assert "PEN-01" not in job_ids


def test_export_to_csv(temp_db):
    """Checks that dataset can be exported to valid CSV."""
    manager = DatasetManager(db=temp_db)
    manager.import_single_example(
        job_id="EXP-01",
        category="AI",
        job_description="Need LLM app",
        relevant_experience="LangChain",
        good_proposal="I will build your LLM app.",
        status="approved"
    )

    csv_data = manager.export_to_csv()
    assert "EXP-01" in csv_data
    assert "Need LLM app" in csv_data

    # Parse back as dataframe to confirm validity
    df = pd.read_csv(io.StringIO(csv_data))
    assert len(df) == 1
    assert df.iloc[0]["job_id"] == "EXP-01"
