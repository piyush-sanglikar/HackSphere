import pytest

from engine.planner import build_plan, study_order
from engine.scoring import match_score, rank_gaps, readiness_label
from engine.skills import extract_skills, sanitize, split_job_description


def test_extracts_special_character_skills():
    assert {"c++", "node.js"} <= extract_skills("Strong in C++ and Node.js")


def test_no_false_match_inside_words():
    assert "java" not in extract_skills("I love javascript")


def test_empty_text():
    assert extract_skills("") == set()
    assert extract_skills(None) == set()


def test_sanitize_truncates_and_strips_control_chars():
    assert len(sanitize("a" * 50_000)) == 20_000
    assert "\x00" not in sanitize("a\x00b")


def test_split_required_and_preferred():
    req, pref = split_job_description("Need Python and SQL. Nice to have: Docker")
    assert req == {"python", "sql"}
    assert pref == {"docker"}


def test_score_identical_is_100():
    s = {"python", "sql"}
    assert match_score(s, s, set()) == 100.0


def test_score_no_overlap_is_0():
    assert match_score({"java"}, {"python"}, {"sql"}) == 0.0


def test_score_empty_jd_is_0():
    assert match_score({"python"}, set(), set()) == 0.0


def test_required_weighs_more_than_preferred():
    assert match_score({"python"}, {"python"}, {"sql"}) == 75.0
    assert match_score({"sql"}, {"python"}, {"sql"}) == 25.0


def test_gaps_required_first():
    gaps = rank_gaps(set(), {"sql"}, {"git"})
    assert gaps[0].skill == "sql" and gaps[0].required


def test_gaps_empty_when_all_matched():
    assert rank_gaps({"python"}, {"python"}, set()) == []


def test_prerequisites_come_first():
    gaps = rank_gaps(set(), {"machine learning"}, set())
    order = study_order(gaps, set())
    assert order.index("python") < order.index("machine learning")
    assert order.index("statistics") < order.index("machine learning")


def test_known_prereq_is_skipped():
    gaps = rank_gaps({"python"}, {"pandas"}, set())
    assert study_order(gaps, {"python"}) == ["pandas"]


def test_plan_reports_overflow_when_time_too_short():
    gaps = rank_gaps(set(), {"data structures"}, set())  # needs 40h
    sessions, left = build_plan(gaps, set(), days=5, hours_per_day=2)  # only 10h
    assert sum(s.hours for s in sessions) == 10
    assert left == ["data structures"]


def test_plan_complete_when_enough_time():
    gaps = rank_gaps(set(), {"git"}, set())
    sessions, left = build_plan(gaps, set(), days=3, hours_per_day=2)
    assert left == [] and sum(s.hours for s in sessions) == 4


def test_plan_rejects_bad_input():
    with pytest.raises(ValueError):
        build_plan([], set(), days=0, hours_per_day=1)


@pytest.mark.parametrize(
    "score,label", [(80, "Ready to apply"), (60, "Almost there"), (10, "Needs preparation")]
)
def test_labels(score, label):
    assert readiness_label(score) == label


def test_large_input_is_handled():
    assert isinstance(extract_skills("python " * 100_000), set)
