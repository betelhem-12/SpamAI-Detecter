"""
Prediction service using the active trained model.
"""
from typing import Any, Dict, List, Optional

import numpy as np

from .model_manager import load_active_model
from .preprocessing import normalize_text


def _extract_top_features(pipeline, text: str, top_n: int = 8) -> Optional[Dict[str, Any]]:
    """Try to extract top contributing terms for explanation (best-effort)."""
    try:
        tfidf = pipeline.named_steps.get("tfidf")
        clf = pipeline.named_steps.get("clf")
        if tfidf is None or clf is None:
            return None
        # Transform single text
        X = tfidf.transform([text])
        feature_names = np.array(tfidf.get_feature_names_out())

        # Try to get coefficients
        coef = None
        # Direct classifier
        if hasattr(clf, "coef_"):
            coef = clf.coef_
        # CalibratedClassifierCV
        elif hasattr(clf, "calibrated_classifiers_") and len(clf.calibrated_classifiers_) > 0:
            # Try first calibrated classifier's base estimator
            try:
                base = clf.calibrated_classifiers_[0].estimator
                if hasattr(base, "coef_"):
                    coef = base.coef_
                elif hasattr(clf.calibrated_classifiers_[0], "estimator") and hasattr(clf.calibrated_classifiers_[0].estimator, "coef_"):
                    coef = clf.calibrated_classifiers_[0].estimator.coef_
            except Exception:
                pass
        if coef is None:
            return {"available": False, "message": "Feature explanation not available for this model type."}

        # For binary classification, coef shape (1, n_features)
        coefs = coef[0] if coef.ndim > 1 else coef
        x_arr = X.toarray()[0]
        contributions = x_arr * coefs
        # Top terms pushing to spam (positive coef contribution)
        top_spam_idx = np.argsort(contributions)[-top_n:][::-1]
        top_spam_terms = [
            {"term": str(feature_names[i]), "weight": float(contributions[i])}
            for i in top_spam_idx
            if contributions[i] > 0
        ]
        return {
            "available": True,
            "top_spam_indicative_terms": top_spam_terms[:top_n],
            "note": "Heuristic explanation from linear model feature weights on this message.",
        }
    except Exception:
        return {"available": False, "message": "Feature explanation could not be computed."}


def predict_message(text: str) -> Dict[str, Any]:
    """Run prediction on input text. Raises if no model available."""
    if text is None or not str(text).strip():
        raise ValueError("Message text is required.")

    normalized = normalize_text(text)
    pipeline, meta = load_active_model()

    pred = pipeline.predict([normalized])[0]
    label = "SPAM" if pred == "SPAM" else "NOT_SPAM"

    spam_prob = None
    legit_prob = None
    if hasattr(pipeline, "predict_proba"):
        proba = pipeline.predict_proba([normalized])[0]
        classes = list(pipeline.classes_)
        # classes like ['NOT_SPAM','SPAM']
        if "SPAM" in classes:
            spam_idx = classes.index("SPAM")
            spam_prob = float(proba[spam_idx])
        if "NOT_SPAM" in classes:
            legit_idx = classes.index("NOT_SPAM")
            legit_prob = float(proba[legit_idx])
        # fallback
        if spam_prob is None and len(proba) == 2:
            spam_prob = float(proba[1])
            legit_prob = float(proba[0])
    else:
        # No probability available
        spam_prob = 1.0 if label == "SPAM" else 0.0
        legit_prob = 1.0 - spam_prob

    if legit_prob is None:
        legit_prob = float(1.0 - (spam_prob or 0.0))
    confidence = float(max(spam_prob or 0.0, legit_prob or 0.0))

    explanation = _extract_top_features(pipeline, normalized)

    return {
        "label": label,
        "spam_probability": round(float(spam_prob or 0.0), 6),
        "legitimate_probability": round(float(legit_prob or 0.0), 6),
        "confidence": round(confidence, 6),
        "model_version": meta.get("model_version", "unknown"),
        "algorithm": meta.get("algorithm_name", "unknown"),
        "explanation": explanation,
    }
