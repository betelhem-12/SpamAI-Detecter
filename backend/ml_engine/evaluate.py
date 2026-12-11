"""
Evaluation utilities for spam detection models.
"""
from typing import Any, Dict

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def evaluate_model(clf, X_test, y_test) -> Dict[str, Any]:
    """
    Evaluate a fitted classifier on test data.
    Assumes labels are 'SPAM' and 'NOT_SPAM', with 'SPAM' as the positive class of interest.
    """
    y_pred = clf.predict(X_test)
    # Try to get probabilities for ROC-AUC
    roc_auc = None
    try:
        if hasattr(clf, "predict_proba"):
            y_proba = clf.predict_proba(X_test)
            # Find index of SPAM class
            classes = list(clf.classes_)
            if "SPAM" in classes:
                spam_idx = classes.index("SPAM")
                roc_auc = float(roc_auc_score((y_test == "SPAM").astype(int), y_proba[:, spam_idx]))
    except Exception:
        roc_auc = None

    cm = confusion_matrix(y_test, y_pred, labels=["NOT_SPAM", "SPAM"])
    # cm layout: rows = true [NOT_SPAM, SPAM], cols = pred [NOT_SPAM, SPAM]
    report = classification_report(y_test, y_pred, output_dict=True, zero_division=0)

    metrics = {
        "accuracy": float(accuracy_score(y_test, y_pred)),
        "precision_spam": float(report.get("SPAM", {}).get("precision", 0.0)),
        "recall_spam": float(report.get("SPAM", {}).get("recall", 0.0)),
        "f1_spam": float(report.get("SPAM", {}).get("f1-score", 0.0)),
        "precision_not_spam": float(report.get("NOT_SPAM", {}).get("precision", 0.0)),
        "recall_not_spam": float(report.get("NOT_SPAM", {}).get("recall", 0.0)),
        "f1_not_spam": float(report.get("NOT_SPAM", {}).get("f1-score", 0.0)),
        "confusion_matrix": cm.tolist(),  # [[TN, FP],[FN, TP]] in this label order
        "roc_auc_spam": roc_auc,
        "classification_report": report,
    }
    return metrics
