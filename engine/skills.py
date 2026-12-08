"""Skill taxonomy loading and text-based skill extraction."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "skills.json"
MAX_TEXT_CHARS = 20_000


@lru_cache(maxsize=1)
def load_taxonomy() -> dict[str, dict]:
    """Load the skill taxonomy from JSON (cached)."""
    with open(DATA_FILE, encoding="utf-8") as fh:
        return json.load(fh)


@lru_cache(maxsize=1)
def _patterns() -> dict[str, re.Pattern]:
    """Compile one regex per skill; lookarounds keep 'c++' and 'node.js' intact."""
    compiled = {}
    for skill, meta in load_taxonomy().items():
        alts = "|".join(re.escape(a) for a in sorted(meta["aliases"], key=len, reverse=True))
        compiled[skill] = re.compile(
            rf"(?<![A-Za-z0-9+#.]){alts}(?![A-Za-z0-9+#])", re.IGNORECASE
        )
    return compiled


def sanitize(text: str | None) -> str:
    """Trim to a safe length and strip control characters."""
    text = (text or "")[:MAX_TEXT_CHARS]
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", text)


def extract_skills(text: str | None) -> set[str]:
    """Return the set of taxonomy skills mentioned in the text."""
    clean = sanitize(text)
    return {skill for skill, pat in _patterns().items() if pat.search(clean)}


_PREFERRED_MARKERS = re.compile(
    r"(nice to have|preferred|good to have|bonus|desirable)", re.IGNORECASE
)


def split_job_description(text: str | None) -> tuple[set[str], set[str]]:
    """Split a JD into (required, preferred) skills.

    Everything after the first 'nice to have / preferred / bonus' marker
    counts as preferred; skills found in both parts stay required.
    """
    clean = sanitize(text)
    match = _PREFERRED_MARKERS.search(clean)
    if not match:
        return extract_skills(clean), set()
    required = extract_skills(clean[: match.start()])
    preferred = extract_skills(clean[match.start():]) - required
    return required, preferred
