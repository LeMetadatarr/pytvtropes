"""Text cleaning utilities for scraped tvtropes.org content."""
from __future__ import annotations

import html
import re
import unicodedata
from typing import Optional


def clean(text: str) -> str:
    """Strip tags, unescape HTML entities, NFKC-normalise, collapse whitespace."""
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def clean_or_none(text: str) -> Optional[str]:
    """Like :func:`clean` but returns ``None`` for empty results."""
    val = clean(text)
    return val or None


def slug_to_title(slug: str) -> str:
    """Turn a WikiWord page slug into a spaced title.

    ``"ChekhovsGun"`` -> ``"Chekhovs Gun"``;
    ``"BackToTheFuture"`` -> ``"Back To The Future"``.
    Acronym runs are preserved (``"WMG"`` stays ``"WMG"``).
    """
    if not slug:
        return ""
    # Insert a space before an uppercase letter that follows a lowercase letter
    # or that precedes a lowercase letter while following another uppercase.
    spaced = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", slug)
    spaced = re.sub(r"(?<=[A-Z])(?=[A-Z][a-z])", " ", spaced)
    return spaced.strip()
