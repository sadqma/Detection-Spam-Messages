"""Train TF-IDF + Logistic Regression spam classifier and save metrics."""

import joblib
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

from dataset import resolve_dataset_path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"
MODEL_PATH = ARTIFACTS_DIR / "spam_model.pkl"
METRICS_PATH = ARTIFACTS_DIR / "metrics.txt"
CONFUSION_PATH = ARTIFACTS_DIR / "confusion_matrix.png"


def main() -> None:
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    data_path = resolve_dataset_path()
    print(f"Loading dataset: {data_path}")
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

    pipeline = Pipeline(
        [
            (
                "tfidf",
                TfidfVectorizer(
                    max_features=5000,
                    ngram_range=(1, 2),
                    stop_words="english",
                ),
            ),
            ("clf", LogisticRegression(max_iter=1000)),
        ]
    )

    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)

    accuracy = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    report = classification_report(
        y_test, y_pred, target_names=["Ham", "Spam"]
    )
    cm = confusion_matrix(y_test, y_pred)

    print(f"Accuracy: {accuracy:.4f}")
    print(f"F1 (spam): {f1:.4f}")
    print(report)
    print("Confusion matrix:\n", cm)

    joblib.dump(pipeline, MODEL_PATH)
    print(f"Model saved: {MODEL_PATH}")

    METRICS_PATH.write_text(
        f"Accuracy: {accuracy:.4f}\nF1 (spam): {f1:.4f}\n\n{report}\n"
        f"Confusion matrix:\n{cm}\n",
        encoding="utf-8",
    )

    fig, ax = plt.subplots(figsize=(5, 4))
    im = ax.imshow(cm, cmap="Blues")
    ax.set_xticks([0, 1], labels=["Ham", "Spam"])
    ax.set_yticks([0, 1], labels=["Ham", "Spam"])
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, cm[i, j], ha="center", va="center", color="black")
    ax.set_title("Confusion Matrix")
    fig.colorbar(im, ax=ax)
    fig.tight_layout()
    fig.savefig(CONFUSION_PATH, dpi=120)
    print(f"Confusion matrix plot: {CONFUSION_PATH}")


if __name__ == "__main__":
    main()
