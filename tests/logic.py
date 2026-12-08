from urllib.parse import urlparse


CATEGORIES = ["Hackathon", "AI Challenge", "Innovation Sprint"]
MODES = ["Online", "Hybrid", "Offline"]
ROLES = ["UI/UX & Frontend", "Data & Deployment", "Backend & APIs"]
STAGES = ["Round 1: Idea & Architecture", "Round 2: Prototype Demo", "Final Pitch"]


def clean_text(value: str, max_len: int = 120, fallback: str = "") -> str:
    """Normalize whitespace, cap string length, and return a fallback if empty."""
    if not isinstance(value, str):
        return fallback
    trimmed = " ".join(value.strip().split())[:max_len]
    return trimmed if trimmed else fallback


def is_safe_http_url(url: str) -> bool:
    """Allow only http or https URLs with a valid network host."""
    if not url or not isinstance(url, str):
        return False
    parsed = urlparse(url.strip())
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def filter_and_sort_challenges(
    challenges: list[dict],
    query: str = "",
    category: str = "All Categories",
    mode: str = "All Modes",
    sort_by: str = "Closing Soonest",
) -> list[dict]:
    """Filter challenges by text/category/mode and return a sorted list."""
    q_lower = clean_text(query, max_len=100).lower()
    filtered = [
        item
        for item in challenges
        if (
            not q_lower
            or q_lower in item["title"].lower()
            or q_lower in item["organizer"].lower()
            or q_lower in item["brief"].lower()
        )
        and (category == "All Categories" or item["category"] == category)
        and (mode == "All Modes" or item["mode"] == mode)
    ]
    if sort_by == "Most Popular":
        return sorted(filtered, key=lambda x: x["registrations"], reverse=True)
    return sorted(filtered, key=lambda x: x["days_left"])


def toggle_vote(
    submissions: list[dict],
    voted_ids: set[str],
    submission_id: str,
) -> tuple[list[dict], set[str], bool]:
    """Toggle a single vote for submission_id. Returns (submissions, voted_ids, now_voted)."""
    updated_voted = set(voted_ids)
    now_voted = False
    for sub in submissions:
        if sub["id"] == submission_id:
            if submission_id in updated_voted:
                sub["votes"] = max(0, sub["votes"] - 1)
                updated_voted.remove(submission_id)
                now_voted = False
            else:
                sub["votes"] += 1
                updated_voted.add(submission_id)
                now_voted = True
            break
    return submissions, updated_voted, now_voted
