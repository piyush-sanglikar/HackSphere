"""Dependency-aware study planner."""
from __future__ import annotations

from dataclasses import dataclass

from .scoring import Gap
from .skills import load_taxonomy


@dataclass(frozen=True)
class Session:
    """A block of study time on a given day."""

    day: int
    skill: str
    hours: float


def study_order(gaps: list[Gap], resume: set[str]) -> list[str]:
    """Order skills so prerequisites come first; pulls in missing prerequisites.

    Depth-first walk over the priority-sorted gaps, emitting each skill's
    unmet prerequisites before the skill itself.
    """
    taxonomy = load_taxonomy()
    order: list[str] = []
    seen: set[str] = set()

    def visit(skill: str) -> None:
        if skill in seen or skill in resume:
            return
        seen.add(skill)
        for pre in taxonomy[skill]["prereqs"]:
            visit(pre)
        order.append(skill)

    for gap in gaps:
        visit(gap.skill)
    return order


def build_plan(
    gaps: list[Gap], resume: set[str], days: int, hours_per_day: float
) -> tuple[list[Session], list[str]]:
    """Fill the available time greedily; return (sessions, skills that did not fit)."""
    if days < 1 or hours_per_day <= 0:
        raise ValueError("days must be >= 1 and hours_per_day must be > 0")
    taxonomy = load_taxonomy()
    sessions: list[Session] = []
    day, free = 1, float(hours_per_day)
    order = study_order(gaps, resume)
    for idx, skill in enumerate(order):
        need = float(taxonomy[skill]["hours"])
        while need > 0:
            if day > days:
                return sessions, order[idx:]
            chunk = min(need, free)
            sessions.append(Session(day, skill, chunk))
            need -= chunk
            free -= chunk
            if free <= 0:
                day, free = day + 1, float(hours_per_day)
    return sessions, []
