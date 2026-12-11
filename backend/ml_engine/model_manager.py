"""
Model artifact management: save/load active model pipeline and metadata.
"""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import joblib


def get_artifact_dir() -> Path:
    from django.conf import settings

    d = Path(getattr(settings, "MODEL_ARTIFACT_DIR", Path(settings.BASE_DIR).parent / "models"))
    d.mkdir(parents=True, exist_ok=True)
    return d


def save_model_artifact(pipeline, metadata: Dict[str, Any]) -> Tuple[Path, Path]:
    """Save pipeline and metadata. Returns (model_path, metadata_path)."""
    artifact_dir = get_artifact_dir()
    version = metadata.get("model_version") or datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    metadata["model_version"] = version
    model_path = artifact_dir / f"spam_pipeline_{version}.joblib"
    meta_path = artifact_dir / "active_metadata.json"
    joblib.dump(pipeline, model_path)
    # Also keep a versioned metadata copy
    meta_copy = artifact_dir / f"metadata_{version}.json"
    with open(meta_copy, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, default=str)
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, default=str)
    return model_path, meta_path


def load_active_metadata() -> Optional[Dict[str, Any]]:
    artifact_dir = get_artifact_dir()
    meta_path = artifact_dir / "active_metadata.json"
    if not meta_path.exists():
        return None
    with open(meta_path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_active_model():
    """Load the active pipeline. Raises FileNotFoundError or ValueError if not available."""
    meta = load_active_metadata()
    if meta is None:
        raise FileNotFoundError("No active model metadata found. Train a model first.")
    artifact_dir = get_artifact_dir()
    version = meta.get("model_version")
    model_path = artifact_dir / f"spam_pipeline_{version}.joblib"
    if not model_path.exists():
        # fallback: try any joblib
        raise FileNotFoundError(f"Model artifact not found: {model_path}")
    return joblib.load(model_path), meta
