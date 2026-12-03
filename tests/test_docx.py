"""
Unit tests for Word document generation (modules/generate_docx.py).
"""
import os
from pathlib import Path
import pytest
from docx import Document
from modules.generate_docx import sanitize_filename, create_proposal_docx
from config import OUTPUT_DIR


def test_sanitize_filename():
    """Checks that invalid characters are stripped and titles formatted safely."""
    raw_title = 'Need Python/AI: "Scraper" *urgent* <fast> | test?'
    clean = sanitize_filename(raw_title)
    assert "/" not in clean
    assert "\\" not in clean
    assert ":" not in clean
    assert '"' not in clean
    assert "*" not in clean
    assert "?" not in clean
    assert "<" not in clean
    assert ">" not in clean
    assert "|" not in clean
    assert clean == "Need_PythonAI_Scraper_urgent_fast_test"

    # Test empty title fallback
    assert sanitize_filename("") == "Upwork_Proposal"
    assert sanitize_filename("   ") == "Upwork_Proposal"


def test_create_proposal_docx_generation():
    """Verifies that create_proposal_docx produces a valid, readable .docx file."""
    sample_text = (
        "Hi there,\n\n"
        "I noticed you need an hourly scraping pipeline for dynamic e-commerce catalog data.\n\n"
        "Key Deliverables:\n"
        "- Clean data extraction\n"
        "- PostgreSQL storage\n\n"
        "1. Setup Playwright crawler\n"
        "2. Configure Celery queues\n\n"
        "Best regards,\nQamer"
    )
    freelancer = {
        "name": "Qamer Hassan",
        "title": "Senior Python Engineer",
        "portfolio_links": "https://github.com/example"
    }

    doc_path = create_proposal_docx(
        proposal_text=sample_text,
        job_title="E-Commerce Dynamic Scraper: Hourly Pipeline",
        freelancer_info=freelancer,
        output_filename="test_proposal_run.docx"
    )

    assert doc_path.exists()
    assert doc_path.stat().st_size > 0

    # Verify that the generated file can be parsed by python-docx without error
    loaded_doc = Document(str(doc_path))
    table_text = "\n".join([cell.text for table in loaded_doc.tables for row in table.rows for cell in row.cells])
    paragraph_text = "\n".join([p.text for p in loaded_doc.paragraphs])
    full_text = table_text + "\n" + paragraph_text

    assert "UPWORK CLIENT PROPOSAL" in full_text
    assert "E-Commerce Dynamic Scraper" in full_text
    assert "hourly scraping pipeline" in full_text
    assert "Qamer Hassan" in full_text

    # Cleanup test output
    if doc_path.exists():
        try:
            os.remove(doc_path)
        except Exception:
            pass
