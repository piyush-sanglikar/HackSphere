# 🎯 Placement Readiness Copilot

![CI](https://github.com/piyush-sanglikar/HackSphere/actions/workflows/ci.yml/badge.svg)

**Live app:** https://hacksphere-d6ex28esdquunlgu6s6gzo.streamlit.app/

## Vertical
Campus: career development and placement preparation.

## Problem
Students apply to jobs without knowing which skills they lack or how to use the weeks before an
interview. Placement cells have no quick way to give each student personalised guidance.

## Solution
Paste a resume and a job description. The app returns a weighted match score, a ranked list of
skill gaps, and a day-by-day study plan that respects prerequisites and the student's available time.

## Approach and logic
1. **Skill extraction**: whole-word regex matching against a taxonomy (`data/skills.json`, aliases included).
2. **Score**: `100 × (3·required matched + 1·preferred matched) ÷ (3·required total + 1·preferred total)`.
   Skills after a "nice to have / preferred / bonus" marker count as preferred.
3. **Gap ranking**: required first, then skills that unlock other missing skills, then fewest hours.
4. **Planner**: depth-first prerequisite ordering (e.g. Python and Statistics before Machine Learning),
   then greedy filling of the available hours; skills that do not fit are reported.

## Tech stack
Python 3.11, Streamlit, pypdf, pytest, ruff, GitHub Actions.

## Security and privacy
Uploads are limited to PDF/TXT up to 2 MB, parsed in memory, never executed or stored. Text is
length-capped and control characters are stripped. No API keys are used; secrets would live in
environment variables, never in the repo.

## Testing
`pytest -q` runs 20+ tests covering extraction, scoring, ranking, the planner, and edge cases
(empty input, no overlap, oversized text, invalid parameters). CI runs lint and tests on every push.

## Accessibility
Every input has a label and help text; status is always shown in words ("matched", "missing",
"Required") as well as icons; the score has a text label and the method is explained in-app.

## Assumptions
- Skills are limited to the built-in taxonomy; unknown skills are ignored.
- Study-hour estimates are averages for a beginner.
- Resumes are English text-based PDFs (scanned images are not supported).

## Run locally
```
pip install -r requirements.txt
streamlit run app.py
pytest -q
```
