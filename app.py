"""Placement Readiness Copilot: student preparation and campus placement intelligence."""
from __future__ import annotations

import csv
import io
import re
from typing import Any

import streamlit as st

from engine.database import (
    add_job,
    get_progress,
    init_db,
    list_jobs,
    list_students,
    save_progress,
    upsert_student,
)
from engine.planner import build_plan
from engine.resources import get_resource
from engine.scoring import match_score, rank_gaps, readiness_label
from engine.skills import extract_skills, load_taxonomy, split_job_description

MAX_UPLOAD_BYTES = 2 * 1024 * 1024
MAX_PDF_PAGES = 10
MAX_TEXT_CHARS = 50_000
MAX_LABEL_CHARS = 200
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
CSV_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")
DEPARTMENTS = [
    "Computer Engineering",
    "Information Technology",
    "AI & Data Science",
    "Electronics",
    "Mechanical",
    "Other",
]

st.set_page_config(
    page_title="Placement Readiness Copilot",
    page_icon="🎯",
    layout="wide",
)


@st.cache_data(show_spinner=False)
def get_taxonomy_count() -> int:
    """Return cached skill count from the built-in taxonomy."""
    return len(load_taxonomy())


def clean_text(value: str | None, max_chars: int = MAX_TEXT_CHARS) -> str:
    """Remove null bytes, trim outer whitespace, and cap string length."""
    if not value:
        return ""
    return value.replace("\x00", "").strip()[:max_chars]


def sanitize_csv_value(value: Any) -> Any:
    """Prefix spreadsheet formula triggers so exported CSV cells stay inert."""
    if isinstance(value, str):
        trimmed = value.lstrip("\t\r\n ")
        if trimmed.startswith(CSV_FORMULA_PREFIXES):
            return "'" + value
    return value


def extract_resume_text(upload: Any, pasted_text: str) -> tuple[str, str | None]:
    """Extract resume text from an uploaded PDF/TXT file or fallback to pasted text."""
    if upload is None:
        return pasted_text, None

    if upload.size > MAX_UPLOAD_BYTES:
        return "", "Uploaded file exceeds the 2 MB limit. Upload a smaller file or paste text."

    raw_bytes = upload.getvalue()
    if upload.name.lower().endswith(".pdf"):
        try:
            from pypdf import PdfReader

            reader = PdfReader(io.BytesIO(raw_bytes), strict=True)
            if len(reader.pages) > MAX_PDF_PAGES:
                return "", f"PDF exceeds the {MAX_PDF_PAGES}-page limit. Upload a shorter resume."
            pages_text = [(page.extract_text() or "") for page in reader.pages]
            extracted = clean_text("\n".join(pages_text))
            if not extracted:
                return "", "No selectable text found in this PDF. Paste your resume text instead."
            return extracted, None
        except Exception:  # noqa: BLE001
            return "", "Unable to parse this PDF. Try a text-based PDF or paste your resume text."

    decoded = clean_text(raw_bytes.decode("utf-8", errors="ignore"))
    return decoded or pasted_text, None


def render_styles() -> None:
    st.markdown(
        """
        <style>
        .block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1200px; }
        .hero {
            padding: 1.4rem 1.6rem;
            border: 1px solid rgba(128, 128, 128, 0.28);
            border-radius: 16px;
            margin-bottom: 1.25rem;
        }
        .hero h2 { margin-top: 0; margin-bottom: 0.35rem; font-size: 1.45rem; }
        .hero p { margin-bottom: 0; opacity: 0.9; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def show_student_workspace() -> None:
    st.markdown(
        "<div class='hero'>"
        "<h2>Build a placement preparation plan aligned to your target role</h2>"
        "<p>Compare your resume against a job description, identify priority skill gaps, "
        "and generate a time-bounded study roadmap.</p>"
        "</div>",
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2, gap="large")
    with col1:
        st.subheader("1. Student profile and resume")
        name = clean_text(
            st.text_input("Full name", max_chars=MAX_LABEL_CHARS),
            MAX_LABEL_CHARS,
        )
        email = clean_text(
            st.text_input("Email address", max_chars=MAX_LABEL_CHARS),
            MAX_LABEL_CHARS,
        ).lower()
        department = st.selectbox("Academic department", DEPARTMENTS)
        year = st.selectbox("Current year of study", [1, 2, 3, 4], index=2)

        upload = st.file_uploader(
            "Upload resume (PDF or TXT, up to 2 MB)",
            type=["pdf", "txt"],
            help="Resumes are parsed in memory and raw resume text is not stored.",
        )
        pasted_resume = clean_text(
            st.text_area(
                "Or paste resume text",
                height=180,
                max_chars=MAX_TEXT_CHARS,
                help="Resume text is processed in memory and not saved to the database.",
            )
        )

        resume_text, upload_error = extract_resume_text(upload, pasted_resume)
        if upload_error:
            st.error(upload_error)

    with col2:
        st.subheader("2. Target opportunity and study budget")
        jd_text = clean_text(
            st.text_area(
                "Job description",
                height=280,
                max_chars=MAX_TEXT_CHARS,
                help="Include required skills and an optional 'Nice to have' or 'Preferred' section.",
            )
        )
        days = int(
            st.number_input("Days available to prepare", min_value=1, max_value=180, value=14, step=1)
        )
        hours = float(
            st.number_input("Study hours per day", min_value=0.5, max_value=12.0, value=2.0, step=0.5)
        )
        st.caption("Scores are explainable taxonomy-based estimates for guidance, not hiring decisions.")

    if st.button("Analyse my readiness", type="primary", use_container_width=True):
        if not name or not EMAIL_RE.match(email):
            st.error("Enter your full name and a valid email address before saving your profile.")
            return
        if not resume_text:
            st.error("Upload a resume or paste resume text before running readiness analysis.")
            return

        resume_skills = extract_skills(resume_text)
        required_skills, preferred_skills = split_job_description(jd_text)
        if not required_skills and not preferred_skills:
            st.warning(
                "No recognised skills found in the job description. "
                "Include skills such as Python, SQL, Git, or React."
            )
            return

        score = float(match_score(resume_skills, required_skills, preferred_skills))
        upsert_student(name, email, department, int(year), resume_skills, score)

        ranked_gaps = rank_gaps(resume_skills, required_skills, preferred_skills)
        st.session_state["active_student_email"] = email
        st.session_state["active_resume_skills"] = sorted(resume_skills)
        st.session_state["active_required_skills"] = sorted(required_skills)
        st.session_state["active_preferred_skills"] = sorted(preferred_skills)
        st.session_state["active_gaps"] = [gap.skill for gap in ranked_gaps]
        st.session_state["active_score"] = score
        st.session_state["active_days"] = days
        st.session_state["active_hours"] = hours

    if "active_score" not in st.session_state:
        return

    score = float(st.session_state["active_score"])
    current_email = st.session_state["active_student_email"]
    resume_set = set(st.session_state["active_resume_skills"])
    required_set = set(st.session_state.get("active_required_skills", []))
    preferred_set = set(st.session_state.get("active_preferred_skills", []))
    target_set = required_set | preferred_set
    gap_names: list[str] = st.session_state["active_gaps"]
    gap_set = set(gap_names)

    st.subheader("3. Readiness report and preparation roadmap")
    completed_skills = get_progress(current_email)
    completed_in_gaps = completed_skills & gap_set

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Role match", f"{score:.1f}%", readiness_label(score))
    m2.metric("Skills detected", len(resume_set))
    m3.metric("Priority skill gaps", len(gap_names))
    m4.metric("Gaps completed", f"{len(completed_in_gaps)}/{len(gap_names)}")

    clamped_score = max(0, min(100, int(round(score))))
    st.progress(clamped_score, text=f"{score:.1f}% weighted match ({readiness_label(score)})")

    matched_skills = sorted(resume_set & target_set)
    have_col, gap_col = st.columns(2)
    with have_col:
        st.markdown("#### Matched target skills")
        st.write(", ".join(matched_skills) if matched_skills else "No target role skills matched yet.")
    with gap_col:
        st.markdown("#### Priority skill gaps")
        st.write(", ".join(gap_names) if gap_names else "No gaps detected for recognised skills.")

    gaps = rank_gaps(resume_set, required_set, preferred_set)
    sessions, leftover = build_plan(
        gaps,
        resume_set,
        int(st.session_state["active_days"]),
        float(st.session_state["active_hours"]),
    )

    st.markdown("#### Preparation roadmap")
    if sessions:
        st.dataframe(
            [{"Day": s.day, "Skill": s.skill, "Hours": round(s.hours, 1)} for s in sessions],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No study sessions generated for the current gap list and time budget.")

    if leftover:
        st.warning("Insufficient study time to cover: " + ", ".join(leftover))

    if gap_names:
        st.markdown("#### Learning resources")
        for skill in gap_names:
            label, url = get_resource(skill)
            st.markdown(f"- **{skill.title()}** — [{label}]({url})")

        st.markdown("#### Track completed skills")
        multiselect_key = f"completed_skills_{current_email}_{'_'.join(gap_names[:5])}"
        selected_completed = st.multiselect(
            "Select skills you have practised or completed",
            options=gap_names,
            default=sorted(completed_in_gaps),
            key=multiselect_key,
        )
        if st.button("Save my progress"):
            save_progress(current_email, set(selected_completed))
            st.success("Progress saved to your student profile.")


def show_officer_workspace() -> None:
    st.markdown(
        "<div class='hero'>"
        "<h2>Campus placement intelligence</h2>"
        "<p>Track cohort readiness, spot shared skill gaps across roles, and export summary data.</p>"
        "</div>",
        unsafe_allow_html=True,
    )

    students = list_students()
    jobs = list_jobs()
    ready_count = sum(float(s["readiness"]) >= 75.0 for s in students)
    avg_readiness = (sum(float(s["readiness"]) for s in students) / len(students)) if students else 0.0

    a, b, c, d = st.columns(4)
    a.metric("Student profiles", len(students))
    b.metric("Ready (>= 75%)", ready_count)
    c.metric("Average readiness", f"{avg_readiness:.1f}%")
    d.metric("Active opportunities", len(jobs))

    if not students:
        st.info("No student profiles yet. Switch to the Student workspace to create the first profile.")
        return

    st.subheader("Student readiness overview")
    st.bar_chart({s["name"]: float(s["readiness"]) for s in students})
    st.dataframe(
        [
            {
                "Student": s["name"],
                "Department": s["department"],
                "Year": s["year"],
                "Readiness": f"{float(s['readiness']):.1f}%",
                "Skills": ", ".join(sorted(s["skills"])) if s["skills"] else "None",
            }
            for s in students
        ],
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Campus-wide skill gaps")
    skill_counts: dict[str, int] = {}
    for job in jobs:
        for skill in job["required"]:
            missing_in_job = sum(skill not in s["skills"] for s in students)
            skill_counts[skill] = skill_counts.get(skill, 0) + missing_in_job

    if skill_counts:
        ranked = sorted(skill_counts.items(), key=lambda item: (-item[1], item[0]))
        st.bar_chart({skill: count for skill, count in ranked[:12]})
        st.caption(
            "Counts represent missing required-skill occurrences across posted opportunities and student profiles."
        )
    else:
        st.info("Add job opportunities in the Recruiter workspace to calculate campus-wide skill gaps.")

    csv_buffer = io.StringIO()
    writer = csv.writer(csv_buffer)
    writer.writerow(["student", "department", "year", "readiness_percent"])
    for student in students:
        writer.writerow([
            sanitize_csv_value(student["name"]),
            sanitize_csv_value(student["department"]),
            sanitize_csv_value(student["year"]),
            sanitize_csv_value(round(float(student["readiness"]), 2)),
        ])

    st.download_button(
        "Download student summary CSV",
        data=csv_buffer.getvalue(),
        file_name="placement_readiness_summary.csv",
        mime="text/csv",
    )


def show_recruiter_workspace() -> None:
    st.markdown(
        "<div class='hero'>"
        "<h2>Connect opportunities with student skills</h2>"
        "<p>Publish role requirements and compare them against eligible student skill profiles.</p>"
        "</div>",
        unsafe_allow_html=True,
    )

    with st.form("job_form"):
        company = clean_text(
            st.text_input("Company name", max_chars=MAX_LABEL_CHARS),
            MAX_LABEL_CHARS,
        )
        title = clean_text(
            st.text_input("Job or internship title", max_chars=MAX_LABEL_CHARS),
            MAX_LABEL_CHARS,
        )
        department = st.selectbox("Eligible department", ["All", *DEPARTMENTS])
        location = (
            clean_text(
                st.text_input("Location or work mode", value="Not specified", max_chars=MAX_LABEL_CHARS),
                MAX_LABEL_CHARS,
            )
            or "Not specified"
        )
        required_text = clean_text(
            st.text_area(
                "Required skills",
                placeholder="Python, SQL, Git, Data Structures",
                max_chars=MAX_TEXT_CHARS,
            )
        )
        preferred_text = clean_text(
            st.text_area(
                "Preferred skills (optional)",
                placeholder="Pandas, communication",
                max_chars=MAX_TEXT_CHARS,
            )
        )
        submitted = st.form_submit_button("Publish opportunity", type="primary")

    if submitted:
        required = extract_skills(required_text)
        preferred = extract_skills(preferred_text) - required
        if not company or not title or not required:
            st.error("Enter a company name, role title, and at least one recognised required skill.")
        else:
            add_job(company, title, department, required, preferred, location)
            st.success("Opportunity added. Candidate matches are updated below.")

    jobs = list_jobs()
    students = list_students()
    st.subheader("Opportunities and candidate matches")
    if not jobs:
        st.info("No opportunities yet. Add a role above to calculate candidate matches.")
        return

    for job in jobs:
        with st.expander(f"{job['company']} · {job['title']}"):
            st.write("**Required:** " + (", ".join(sorted(job["required"])) or "None"))
            st.write("**Preferred:** " + (", ".join(sorted(job["preferred"])) or "None"))
            st.write(f"**Location:** {job['location']} · **Department:** {job['department']}")

            scored_candidates: list[tuple[float, dict[str, Any]]] = []
            for student in students:
                if job["department"] not in ("All", student["department"]):
                    continue
                role_match = float(match_score(set(student["skills"]), job["required"], job["preferred"]))
                scored_candidates.append((
                    role_match,
                    {
                        "Student": student["name"],
                        "Department": student["department"],
                        "Job match": f"{role_match:.1f}%",
                        "Readiness": f"{float(student['readiness']):.1f}%",
                    },
                ))

            scored_candidates.sort(key=lambda item: item[0], reverse=True)
            if scored_candidates:
                st.dataframe(
                    [row for _, row in scored_candidates],
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.info("No matching student profiles for this department yet.")


def main() -> None:
    init_db()
    render_styles()

    st.title("🎯 Placement Readiness Copilot")
    st.caption("Campus & Industries Ecosystem · Students · Placement Cell · Recruiters")

    with st.sidebar:
        st.header("Workspace")
        view = st.radio(
            "Choose workspace",
            ["Student", "Placement Officer", "Recruiter"],
            help="Hackathon prototype with open role switching; not production authentication.",
        )
        st.divider()
        st.caption(
            "Privacy: resume text is processed in memory. Only profile skills, "
            "readiness score, and progress are saved in SQLite."
        )

    if view == "Student":
        show_student_workspace()
    elif view == "Placement Officer":
        show_officer_workspace()
    else:
        show_recruiter_workspace()

    with st.expander("How the readiness score works"):
        st.markdown(
            f"- The built-in taxonomy currently covers **{get_taxonomy_count()} skills** and their aliases.\n"
            "- **Score = 100 × (3 × required matched + preferred matched) ÷ (3 × required total + preferred total).**\n"
            "- Required skills carry three times the weight of preferred skills.\n"
            "- Learning plans respect known prerequisites and the time budget.\n"
            "- Scores are decision-support estimates, not guarantees of interview or hiring outcomes."
        )

    st.divider()
    st.caption(
        "Hackathon prototype. Role switching is open for demonstration; add verified authentication, "
        "role-based access controls, and managed database hosting before real institutional use."
    )


if __name__ == "__main__":
    main()
