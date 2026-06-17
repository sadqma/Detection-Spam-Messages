"""Shared evaluation helpers for spam classifiers."""
from __future__ import annotations
from typing import Any
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    matthews_corrcoef,
    precision_score,
    recall_score,
    roc_auc_score,
)


def evaluate_predictions(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    *,
    model_id: str,
    display_name: str,
    algorithm: str,
    y_proba: np.ndarray | None = None,
) -> dict[str, Any]:
    """Return metrics dict for one model on the held-out test set."""
    accuracy = float(accuracy_score(y_true, y_pred))
    precision_spam = float(precision_score(y_true, y_pred, pos_label=1))
    recall_spam = float(recall_score(y_true, y_pred, pos_label=1))
    f1_spam = float(f1_score(y_true, y_pred, pos_label=1))
    f1_macro = float(f1_score(y_true, y_pred, average="macro"))
    mcc = float(matthews_corrcoef(y_true, y_pred))

    # ROC-AUC требует вероятности; если не переданы — используем бинарные предсказания
    if y_proba is not None:
        roc_auc = float(roc_auc_score(y_true, y_proba))
    else:
        roc_auc = float(roc_auc_score(y_true, y_pred))

    report = classification_report(
        y_true, y_pred, target_names=["Ham", "Spam"], output_dict=True
    )
    cm = confusion_matrix(y_true, y_pred)

    # Specificity = TN / (TN + FP)
    tn, fp, fn, tp = cm.ravel()
    specificity = float(tn / (tn + fp)) if (tn + fp) > 0 else 0.0
    false_positive_rate = float(fp / (fp + tn)) if (fp + tn) > 0 else 0.0

    return {
        "id": model_id,
        "name": display_name,
        "algorithm": algorithm,
        "accuracy": round(accuracy, 4),
        "precision_spam": round(precision_spam, 4),
        "recall_spam": round(recall_spam, 4),
        "f1_spam": round(f1_spam, 4),
        "f1_macro": round(f1_macro, 4),
        "mcc": round(mcc, 4),
        "roc_auc": round(roc_auc, 4),
        "specificity": round(specificity, 4),
        "false_positive_rate": round(false_positive_rate, 4),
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
        f"Accuracy:           {entry['accuracy']:.4f}\n"
        f"Precision (spam):   {entry['precision_spam']:.4f}\n"
        f"Recall (spam):      {entry['recall_spam']:.4f}\n"
        f"F1 (spam):          {entry['f1_spam']:.4f}\n"
        f"F1 (macro):         {entry['f1_macro']:.4f}\n"
        f"ROC-AUC:            {entry['roc_auc']:.4f}\n"
        f"MCC:                {entry['mcc']:.4f}\n"
        f"Specificity:        {entry['specificity']:.4f}\n"
        f"False Positive Rate:{entry['false_positive_rate']:.4f}\n"
        f"Confusion matrix:\n{cm}\n"
    )