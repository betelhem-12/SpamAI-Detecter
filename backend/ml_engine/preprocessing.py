"""
Text preprocessing for spam detection.

Policy (intentional, documented):
- Minimal destructive cleaning to preserve spam signals (URLs, numbers, currency-like tokens).
- Normalize whitespace.
- Lowercasing is handled by the vectorizer where appropriate; we keep text as-is otherwise.
- No aggressive stopword removal by default.
"""
import re
from typing import Optional


def normalize_text(text: Optional[str]) -> str:
    """Normalize message text with minimal changes."""
    if text is None:
        return ""
    s = str(text)
    # Normalize whitespace
    s = re.sub(r"\s+", " ", s).strip()
    return s
