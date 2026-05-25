"""Train two spam classifiers and save comparison metrics."""

import json
import joblib
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

from dataset import resolve_dataset_path
from metrics_utils import evaluate_predictions, format_metrics_text
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import ConfusionMatrixDisplay
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"
MODEL_LR_PATH = ARTIFACTS_DIR / "spam_model_lr.pkl"
MODEL_NB_PATH = ARTIFACTS_DIR / "spam_model_nb.pkl"
# Backward-compatible alias used by older scripts
MODEL_LEGACY_PATH = ARTIFACTS_DIR / "spam_model.pkl"
METRICS_PATH = ARTIFACTS_DIR / "metrics.txt"
COMPARISON_PATH = ARTIFACTS_DIR / "models_comparison.json"

TFIDF_KWARGS = {
    "max_features": 5000,
    "ngram_range": (1, 2),
    "stop_words": "english",
}

MODEL_SPECS = (
    {
        "id": "logistic_regression",
        "name": "Logistic Regression",
        "algorithm": "TF-IDF + Logistic Regression",
        "path": MODEL_LR_PATH,
        "plot": ARTIFACTS_DIR / "confusion_matrix_lr.png",
        "pipeline": Pipeline(
            [
                ("tfidf", TfidfVectorizer(**TFIDF_KWARGS)),
                ("clf", LogisticRegression(max_iter=1000)),
            ]
        ),
    },
    {
        "id": "naive_bayes",
        "name": "Naive Bayes",
        "algorithm": "TF-IDF + Multinomial Naive Bayes",
        "path": MODEL_NB_PATH,
        "plot": ARTIFACTS_DIR / "confusion_matrix_nb.png",
        "pipeline": Pipeline(
            [
                ("tfidf", TfidfVectorizer(**TFIDF_KWARGS)),
                ("clf", MultinomialNB()),
            ]
        ),
    },
)


def save_confusion_plot(y_test, y_pred, title: str, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(5, 4))
    ConfusionMatrixDisplay.from_predictions(
        y_test,
        y_pred,
        display_labels=["Ham", "Spam"],
        cmap="Oranges",
        ax=ax,
        colorbar=True,
    )
    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def main() -> None:
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    data_path = resolve_dataset_path()
    print(f"Loading dataset: {data_path.name}")
    df = pd.read_csv(data_path, encoding="latin-1")[["v1", "v2"]]
    df.columns = ["label", "text"]
    df["label"] = df["label"].map({"ham": 0, "spam": 1})

    X_train, X_test, y_train, y_test = train_test_split(
        df["text"],
        df["label"],
        test_size=0.2,
        random_state=42,
        stratify=df["label"],
    )

    comparison: dict = {
        "dataset": str(data_path.name),
        "test_size": int(len(y_test)),
        "train_size": int(len(y_train)),
        "models": [],
    }

    metrics_blocks: list[str] = []

    for spec in MODEL_SPECS:
        print(f"\n--- Training {spec['name']} ---")
        pipeline = spec["pipeline"]
        pipeline.fit(X_train, y_train)
        y_pred = pipeline.predict(X_test)

        entry = evaluate_predictions(
            y_test.to_numpy(),
            y_pred,
            model_id=spec["id"],
            display_name=spec["name"],
            algorithm=spec["algorithm"],
        )
        comparison["models"].append(entry)
        metrics_blocks.append(format_metrics_text(entry))

        print(f"Accuracy: {entry['accuracy']:.4f}")
        print(f"F1 (spam): {entry['f1_spam']:.4f}")

        joblib.dump(pipeline, spec["path"])
        print(f"Model saved: {spec['path'].name}")

        save_confusion_plot(
            y_test,
            y_pred,
            f"Confusion Matrix - {spec['name']}",
            spec["plot"],
        )
        print(f"Plot saved: {spec['plot'].name}")

    # Legacy single-model path (Logistic Regression)
    joblib.dump(joblib.load(MODEL_LR_PATH), MODEL_LEGACY_PATH)
    print(f"Legacy alias saved: {MODEL_LEGACY_PATH.name}")

    COMPARISON_PATH.write_text(
        json.dumps(comparison, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Comparison JSON: {COMPARISON_PATH.name}")

    METRICS_PATH.write_text(
        "\n\n".join(metrics_blocks) + "\n",
        encoding="utf-8",
    )
    print(f"Metrics text: {METRICS_PATH.name}")

    legacy_cm = ARTIFACTS_DIR / "confusion_matrix.png"
    if MODEL_SPECS[0]["plot"].exists():
        legacy_cm.write_bytes(MODEL_SPECS[0]["plot"].read_bytes())
        print(f"Legacy confusion matrix: {legacy_cm.name}")


if __name__ == "__main__":
    main()
