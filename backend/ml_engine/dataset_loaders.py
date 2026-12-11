"""
Dataset loaders for SpamGuard-AI.

Initial source: UCI SMS Spam Collection
https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip
"""
import csv
import zipfile
from pathlib import Path
from typing import Tuple

import pandas as pd


def load_uci_sms(path: str) -> pd.DataFrame:
    """
    Load UCI SMS Spam Collection from a .txt/.tsv file or from a .zip containing SMSSpamCollection.

    Returns DataFrame with columns: text (str), label (str: 'SPAM' or 'NOT_SPAM').
    """
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Dataset file not found: {path}")

    if p.suffix.lower() == ".zip":
        with zipfile.ZipFile(p, "r") as z:
            # Find the data file
            candidates = [n for n in z.namelist() if "SMSSpamCollection" in n and not n.endswith("/")]
            if not candidates:
                raise ValueError("Could not find SMSSpamCollection in zip file.")
            with z.open(candidates[0]) as f:
                # Read as bytes then decode latin-1
                content = f.read().decode("latin-1", errors="replace")
    else:
        content = p.read_text(encoding="latin-1", errors="replace")

    rows = []
    for line in content.splitlines():
        if not line.strip():
            continue
        # Split on first tab
        parts = line.split("\t", 1)
        if len(parts) != 2:
            # try space? unlikely, but skip malformed
            continue
        label_raw, text = parts[0].strip().lower(), parts[1]
        if label_raw == "ham":
            label = "NOT_SPAM"
        elif label_raw == "spam":
            label = "SPAM"
        else:
            continue
        rows.append({"text": text, "label": label})

    df = pd.DataFrame(rows)
    if df.empty:
        raise ValueError("No valid rows loaded from dataset.")
    return df
