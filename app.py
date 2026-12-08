"""Placement Readiness Copilot - Streamlit UI (logic lives in engine/)."""
from __future__ import annotations

import io

import streamlit as st

from engine.planner import build_plan
from engine.scoring import match_score, rank_gaps, readiness_label
from engine.skills import extract_skills, load_taxonomy, split_job_description

MAX_UPLOAD_BYTES = 2 * 1024 * 1024
MAX_PDF_PAGES = 10

st.set_page_config(page_title="Placement Readiness Copilot", page_icon="🎯", layout="wide")


@st.cache_data
def taxonomy_size() -> int:
    """Number of skills in the taxonomy (cached)."""
    return len(load_taxonomy())


def read_upload(file) -> str:
    """Read a TXT or PDF upload safely (size-capped, never executed or stored)."""
    if file.size > MAX_UPLOAD_BYTES:
        st.error("File is larger than 2 MB. Please upload a smaller file.")
        return ""
    data = file.getvalue()
    if file.name.lower().endswith(".pdf"):
        try:
            from pypdf import PdfReader

            reader = PdfReader(io.BytesIO(data))
            return "\n".join((p.extract_text() or "") for p in reader.pages[:MAX_PDF_PAGES])
        except Exception:  # noqa: BLE001 - any parse failure falls back to pasted text
            st.error("Could not read this PDF. Try pasting the text instead.")
            return ""
    return data.decode("utf-8", errors="ignore")


st.title("🎯 Placement Readiness Copilot")
st.write(
    "Paste your resume and a job description. You get a match score, "
    "your skill gaps, and a day-by-day study plan. Nothing is stored."
)

left, right = st.columns(2)
with left:
    st.subheader("1. Your resume")
    upload = st.file_uploader(
        "Upload resume (PDF or TXT, max 2 MB)",
        type=["pdf", "txt"],
        help="Optional. You can also paste text below.",
    )
    resume_text = st.text_area(
        "Or paste your resume text",
        height=220,
        help="Skills such as Python, SQL, React are detected automatically.",
    )
    if upload:
        resume_text = read_upload(upload) or resume_text
with right:
    st.subheader("2. Job description")
    jd_text = st.text_area(
        "Paste the job description",
        height=290,
        help="Add a 'Nice to have' section to mark optional skills.",
    )

st.subheader("3. Your preparation time")
c1, c2 = st.columns(2)
days = c1.number_input("Days until interview", 1, 180, 14, help="Whole days available to prepare.")
hours = c2.number_input(
    "Study hours per day", 0.5, 12.0, 2.0, step=0.5, help="Realistic hours per day."
)

if st.button("Analyse my readiness", type="primary"):
    resume = extract_skills(resume_text)
    required, preferred = split_job_description(jd_text)

    if not required and not preferred:
        st.warning(
            "No known skills found in the job description. Try including skills like Python or SQL."
        )
        st.stop()

    score = match_score(resume, required, preferred)
    st.header("Results")
    st.metric("Match score", f"{score}%", readiness_label(score))
    st.progress(int(score), text=f"{score}% match: {readiness_label(score)}")

    col_a, col_b = st.columns(2)
    gaps = rank_gaps(resume, required, preferred)
    with col_a:
        st.subheader("Skills you have")
        have = sorted(resume & (required | preferred))
        st.write(
            ", ".join(f"✅ {s} (matched)" for s in have)
            or "None of the requested skills were found."
        )
    with col_b:
        st.subheader("Skill gaps (priority order)")
        if not gaps:
            st.success("No gaps found. You match every skill in this job description.")
        for g in gaps:
            kind = "Required" if g.required else "Preferred"
            st.write(f"❌ **{g.skill}**: {kind}, about {g.hours} h to learn (missing)")

    if gaps:
        sessions, leftover = build_plan(gaps, resume, int(days), float(hours))
        st.subheader("Your study plan")
        st.table([{"Day": s.day, "Topic": s.skill, "Hours": s.hours} for s in sessions])
        if leftover:
            st.warning(
                "Not enough time for: " + ", ".join(leftover)
                + ". Increase days or hours, or focus on required skills first."
            )

with st.expander("How this score is calculated"):
    st.markdown(
        f"- Skills are matched against a built-in taxonomy of {taxonomy_size()} skills "
        "using whole-word matching.\n"
        "- **Score = 100 × (3 × required matched + 1 × preferred matched) ÷ "
        "(3 × required total + 1 × preferred total).**\n"
        "- Gaps are ranked: required first, then skills that unlock others, then quickest to learn.\n"
        "- The plan teaches prerequisites first (e.g. SQL and Pandas before Data Analysis) "
        "and fits topics into your available hours."
    )
