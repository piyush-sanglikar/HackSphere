"""Weighted match score and gap ranking."""
from __future__ import annotations

from dataclasses import dataclass

from .skills import load_taxonomy

REQUIRED_WEIGHT = 3
PREFERRED_WEIGHT = 1


@dataclass(frozen=True)
class Gap:
    """A missing skill with the data used to prioritise it."""

    skill: str
    required: bool
    unlocks: int  # how many other missing skills depend on this one
    hours: int


def match_score(resume: set[str], required: set[str], preferred: set[str]) -> float:
    """Score 0-100: required skills weigh 3x preferred skills.

    score = 100 * (3*req_matched + 1*pref_matched) / (3*req_total + 1*pref_total)
    Returns 0.0 when the job description contains no recognised skills.
    """
    total = REQUIRED_WEIGHT * len(required) + PREFERRED_WEIGHT * len(preferred)
    if total == 0:
        return 0.0
    got = REQUIRED_WEIGHT * len(resume & required) + PREFERRED_WEIGHT * len(resume & preferred)
    return round(100 * got / total, 1)


def rank_gaps(resume: set[str], required: set[str], preferred: set[str]) -> list[Gap]:
    """Missing skills, ordered: required first, then most-unlocking, then cheapest."""
    taxonomy = load_taxonomy()
    missing_req = required - resume
    missing = missing_req | (preferred - resume)
    gaps = [
        Gap(
            skill,
            skill in missing_req,
            sum(1 for other in missing if skill in taxonomy[other]["prereqs"]),
            taxonomy[skill]["hours"],
        )
        for skill in missing
    ]
    return sorted(gaps, key=lambda g: (not g.required, -g.unlocks, g.hours, g.skill))


def readiness_label(score: float) -> str:
    """Plain-text label so meaning never depends on colour alone."""
    if score >= 75:
        return "Ready to apply"
    if score >= 50:
        return "Almost there"
    return "Needs preparation"
