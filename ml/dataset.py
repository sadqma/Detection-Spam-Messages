"""Resolve path to Kaggle SMS Spam Collection (spam.csv)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KAGGLE_URL = "https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset"

CANDIDATE_PATHS = (
    ROOT / "data" / "spam.csv",
    ROOT / "data" / "raw" / "spam.csv",
)


def resolve_dataset_path() -> Path:
    for path in CANDIDATE_PATHS:
        if path.is_file() and path.stat().st_size > 0:
            return path
    raise FileNotFoundError(
        "Dataset not found.\n"
        f"Download from Kaggle: {KAGGLE_URL}\n"
        "  ./scripts/download_dataset.sh\n"
        "  or place spam.csv in data/spam.csv\n"
        "See data/README.md for details."
    )
