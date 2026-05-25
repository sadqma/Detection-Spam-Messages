"""Shared evaluation helpers for spam classifiers."""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)


def evaluate_predictions(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    *,
    model_id: str,
    display_name: str,
    algorithm: str,
) -> dict[str, Any]:
    """Return metrics dict for one model on the held-out test set."""
    accuracy = float(accuracy_score(y_true, y_pred))
    precision_spam = float(precision_score(y_true, y_pred, pos_label=1))
    recall_spam = float(recall_score(y_true, y_pred, pos_label=1))
    f1_spam = float(f1_score(y_true, y_pred, pos_label=1))
    f1_macro = float(f1_score(y_true, y_pred, average="macro"))
    report = classification_report(
        y_true, y_pred, target_names=["Ham", "Spam"], output_dict=True
    )
    cm = confusion_matrix(y_true, y_pred)

    return {
        "id": model_id,
        "name": display_name,
        "algorithm": algorithm,
        "accuracy": round(accuracy, 4),
        "precision_spam": round(precision_spam, 4),
        "recall_spam": round(recall_spam, 4),
        "f1_spam": round(f1_spam, 4),
        "f1_macro": round(f1_macro, 4),
        "ham_precision": round(report["Ham"]["precision"], 4),
        "ham_recall": round(report["Ham"]["recall"], 4),
        "spam_precision": round(report["Spam"]["precision"], 4),
        "spam_recall": round(report["Spam"]["recall"], 4),
        "confusion_matrix": cm.tolist(),
        "classification_report": report,
    }


def format_metrics_text(entry: dict[str, Any]) -> str:
    cm = np.array(entry["confusion_matrix"])
    return (
        f"Model: {entry['name']} ({entry['algorithm']})\n"
        f"Accuracy: {entry['accuracy']:.4f}\n"
        f"Precision (spam): {entry['precision_spam']:.4f}\n"
        f"Recall (spam): {entry['recall_spam']:.4f}\n"
        f"F1 (spam): {entry['f1_spam']:.4f}\n"
        f"F1 (macro): {entry['f1_macro']:.4f}\n"
        f"Confusion matrix:\n{cm}\n"
    )
