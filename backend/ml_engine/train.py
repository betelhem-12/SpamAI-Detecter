"""
Training pipeline: load UCI dataset, compare models, select best, save artifact.
"""
from datetime import datetime, timezone
from typing import Any, Dict, Optional

import numpy as np
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

from .dataset_loaders import load_uci_sms
from .evaluate import evaluate_model
from .model_manager import save_model_artifact
from .preprocessing import normalize_text


def train_from_uci_path(dataset_path: str, test_size: float = 0.2, random_state: int = 42) -> Dict[str, Any]:
    df = load_uci_sms(dataset_path)
    df["text"] = df["text"].apply(normalize_text)
    X = df["text"].values
    y = df["label"].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )

    tfidf_params = {
        "ngram_range": (1, 2),
        "min_df": 1,
        "max_df": 0.95,
        "sublinear_tf": True,
    }

    candidates = {
        "MultinomialNB": MultinomialNB(),
        "LogisticRegression": LogisticRegression(max_iter=2000, class_weight="balanced", random_state=random_state),
        "CalibratedLinearSVC": CalibratedClassifierCV(
            estimator=LinearSVC(max_iter=5000, random_state=random_state),
            method="sigmoid",
            cv=3,
        ),
    }

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=random_state)
    scoring = ["accuracy", "precision_macro", "recall_macro", "f1_macro"]

    best_name = None
    best_score = -1.0
    cv_results_summary = {}

    for name, clf in candidates.items():
        pipe = Pipeline([
            ("tfidf", TfidfVectorizer(**tfidf_params)),
            ("clf", clf),
        ])
        scores = cross_validate(pipe, X_train, y_train, cv=cv, scoring=scoring, n_jobs=1)
        f1_mean = float(np.mean(scores["test_f1_macro"]))
        cv_results_summary[name] = {
            "cv_f1_macro_mean": f1_mean,
            "cv_f1_macro_std": float(np.std(scores["test_f1_macro"])),
            "cv_accuracy_mean": float(np.mean(scores["test_accuracy"])),
        }
        if f1_mean > best_score:
            best_score = f1_mean
            best_name = name

    # Train best on full training set
    best_clf = candidates[best_name]
    best_pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(**tfidf_params)),
        ("clf", best_clf),
    ])
    best_pipeline.fit(X_train, y_train)
    test_metrics = evaluate_model(best_pipeline, X_test, y_test)

    metadata = {
        "model_version": datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S"),
        "algorithm_name": best_name,
        "tfidf_params": tfidf_params,
        "dataset_source": "UCI SMS Spam Collection",
        "dataset_path_note": str(dataset_path),
        "train_size": int(len(X_train)),
        "test_size": int(len(X_test)),
        "class_distribution_train": {
            "SPAM": int(np.sum(y_train == "SPAM")),
            "NOT_SPAM": int(np.sum(y_train == "NOT_SPAM")),
        },
        "class_distribution_test": {
            "SPAM": int(np.sum(y_test == "SPAM")),
            "NOT_SPAM": int(np.sum(y_test == "NOT_SPAM")),
        },
        "cv_results": cv_results_summary,
        "test_metrics": test_metrics,
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "selection_criterion": "Highest mean CV macro F1 on training set",
    }

    model_path, meta_path = save_model_artifact(best_pipeline, metadata)
    metadata["artifact_path"] = str(model_path)
    metadata["metadata_path"] = str(meta_path)
    return metadata
