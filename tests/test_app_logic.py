import ast
from pathlib import Path

from logic import clean_text, filter_and_sort_challenges, is_safe_http_url, toggle_vote


def test_app_and_logic_compile():
    for path_str in ("app.py", "logic.py"):
        source = Path(path_str).read_text(encoding="utf-8")
        assert ast.parse(source, filename=path_str) is not None


def test_clean_text_and_url_validation():
    assert clean_text("  Civic   Pulse  ", max_len=10) == "Civic Puls"
    assert clean_text("   ", fallback="Fallback") == "Fallback"
    assert is_safe_http_url("https://github.com/piyush-sanglikar/HackSphere") is True
    assert is_safe_http_url("javascript:alert(1)") is False
    assert is_safe_http_url("not-a-url") is False


def test_filter_sort_and_single_vote_toggle():
    sample = [
        {"id": "1", "title": "Civic Hack", "organizer": "Lab", "category": "Hackathon", "mode": "Online", "registrations": 50, "days_left": 4, "brief": "Civic"},
        {"id": "2", "title": "AI Sprint", "organizer": "Lab", "category": "AI Challenge", "mode": "Hybrid", "registrations": 120, "days_left": 1, "brief": "AI"},
    ]
    soonest = filter_and_sort_challenges(sample, sort_by="Closing Soonest")
    assert soonest[0]["id"] == "2"

    subs = [{"id": "S1", "votes": 10}]
    subs, voted, now_voted = toggle_vote(subs, set(), "S1")
    assert now_voted is True and subs[0]["votes"] == 11 and "S1" in voted

    subs, voted, now_voted = toggle_vote(subs, voted, "S1")
    assert now_voted is False and subs[0]["votes"] == 10 and "S1" not in voted
