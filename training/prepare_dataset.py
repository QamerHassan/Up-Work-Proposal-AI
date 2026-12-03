"""
CLI Entrypoint for Training Dataset Preparation.
Reads approved examples from the database, deduplicates, formats into ChatML,
and exports train.jsonl, val.jsonl, and test.jsonl.
"""
import sys
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from modules.training_data import TrainingDataPreparer


def main():
    print("=" * 60)
    print("Upwork Proposal AI - Dataset Preparation for Fine-Tuning")
    print("=" * 60)

    preparer = TrainingDataPreparer()
    result = preparer.prepare_and_export_jsonl()

    print(f"Total Approved Records in DB: {result['total_approved_raw']}")
    print(f"Cleaned & Deduplicated Records: {result['total_cleaned']}")
    print(f" - Train Set: {result['train_count']} examples -> {result['train_path']}")
    print(f" - Validation Set: {result['val_count']} examples -> {result['val_path']}")
    print(f" - Test Set: {result['test_count']} examples -> {result['test_path']}")
    print("=" * 60)
    print("Dataset preparation complete! You can now run train_model.py or upload to Google Colab.")


if __name__ == "__main__":
    main()
