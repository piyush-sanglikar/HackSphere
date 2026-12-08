import streamlit as st
import pandas as pd

# ---------------------------------------------------------
# 1. PAGE CONFIG & STYLING
# ---------------------------------------------------------
st.set_page_config(
    page_title="HackSphere | Interactive Hackathon Platform",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .block-container {padding-top: 1.4rem; padding-bottom: 2rem;}
    .skill-badge {
        display: inline-block;
        padding: 3px 10px;
        margin: 2px 4px 2px 0;
        border-radius: 999px;
        font-size: 0.78rem;
        background-color: #1F2937;
        border: 1px solid #3B82F6;
        color: #93C5FD;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. PERSISTENT SESSION STATE INITIALIZATION
# ---------------------------------------------------------
if "teams" not in st.session_state:
    st.session_state.teams = [
        {
            "id": 1,
            "team_name": "CivicPulse",
            "track": "Smart Cities & Civic Tech",
            "looking_for": "Frontend / Maps UI",
            "skills": ["Python", "Streamlit", "Maps API", "UI/UX"],
            "members": ["Aarav", "Meera"],
            "max_size": 4,
            "contact": "@aarav_dev",
        },
        {
            "id": 2,
            "team_name": "MedSynth AI",
            "track": "AI & Healthcare",
            "looking_for": "ML / Backend Engineer",
            "skills": ["Python", "PyTorch", "FastAPI", "Data"],
            "members": ["Sneha", "Kabir", "Riya"],
            "max_size": 4,
            "contact": "@sneha_ml",
        },
        {
            "id": 3,
            "team_name": "GreenGrid",
            "track": "Sustainability & IoT",
            "looking_for": "Full-Stack / Dashboard Dev",
            "skills": ["IoT", "Python", "APIs", "Analytics"],
            "members": ["Rohan"],
            "max_size": 3,
            "contact": "@rohan_iot",
        },
    ]

if "projects" not in st.session_state:
    st.session_state.projects = [
        {
            "id": 101,
            "title": "NagarSetu — Ward-Level Civic Issue Tracker",
            "team": "CivicPulse",
            "track": "Smart Cities & Civic Tech",
            "tagline": "Crowdsourced pothole, drainage, and streetlight reporting with live ward heatmaps.",
            "repo": "https://github.com/piyush-sanglikar/HackSphere",
            "demo": "https://hacksphere-d6ex28esdquunlgu6s6gzo.streamlit.app/",
            "votes": 28,
            "scores": {"Innovation": 9.0, "Execution": 8.5, "UX": 9.2, "Impact": 8.8},
            "comments": ["Clean map filters!", "Super intuitive for everyday citizens."],
        },
        {
            "id": 102,
            "title": "DiagnoScan Lite",
            "team": "MedSynth AI",
            "track": "AI & Healthcare",
            "tagline": "Offline-capable symptom triage assistant for rural primary health centers.",
            "repo": "https://github.com/piyush-sanglikar/HackSphere",
            "demo": "https://hacksphere-d6ex28esdquunlgu6s6gzo.streamlit.app/",
            "votes": 22,
            "scores": {"Innovation": 8.8, "Execution": 8.4, "UX": 8.0, "Impact": 9.1},
            "comments": ["Great offline fallback handling."],
        },
    ]

if "mentor_tickets" not in st.session_state:
    st.session_state.mentor_tickets = [
        {
            "id": 1,
            "team": "CivicPulse",
            "topic": "Deployment & Caching",
            "issue": "Optimizing map load time on mobile browsers",
            "urgency": "High",
            "status": "Open",
            "mentor": "Unassigned",
        },
        {
            "id": 2,
            "team": "GreenGrid",
            "topic": "Pitch & Demo Flow",
            "issue": "Trimming 5-minute demo down to a sharp 3-minute story",
            "urgency": "Medium",
            "status": "In Progress",
            "mentor": "Mentor Priya",
        },
    ]

if "upvoted_ids" not in st.session_state:
    st.session_state.upvoted_ids = set()

if "joined_teams" not in st.session_state:
    st.session_state.joined_teams = set()

if "checklist" not in st.session_state:
    st.session_state.checklist = {
        "Problem statement & user flow locked": True,
        "GitHub repo & live deployment connected": True,
        "Core interactive demo tested end-to-end": False,
        "Mentor checkpoint completed": False,
        "3-minute demo pitch rehearsed": False,
    }

# ---------------------------------------------------------
# 3. SIDEBAR: ROLE SWITCHER, NAVIGATION & LIVE PULSE
# ---------------------------------------------------------
with st.sidebar:
    st.title("🚀 HackSphere")
    st.caption("Interactive Hackathon Operating System")

    role = st.segmented_control(
        "Active Role",
        ["Participant", "Mentor", "Judge"],
        default="Participant",
    ) or "Participant"

    st.divider()

    nav = st.radio(
        "Workspace",
        [
            "🏠 Command Center",
            "🤝 Smart Team Matcher",
            "💡 Project Gallery & Arena",
            "🆘 Live Mentor Help Desk",
            "🎯 Pitch & README Studio",
            "🏆 Judge Console & Leaderboard",
        ],
    )

    st.divider()
    st.subheader("⏱️ Sprint Tracker")
    hours_left = st.slider("Hours Remaining", 0, 36, 12)
    elapsed_pct = int(((36 - hours_left) / 36) * 100)
    st.progress(elapsed_pct, text=f"{hours_left}h left · {elapsed_pct}% sprint elapsed")

    st.divider()
    st.subheader("✅ Readiness Checklist")
    completed_count = 0
    for task, state in st.session_state.checklist.items():
        checked = st.checkbox(task, value=state)
        st.session_state.checklist[task] = checked
        if checked:
            completed_count += 1
    st.caption(f"Progress: **{completed_count}/{len(st.session_state.checklist)}** milestones done")

# ---------------------------------------------------------
# 4. VIEW 1: COMMAND CENTER
# ---------------------------------------------------------
if nav == "🏠 Command Center":
    st.title("HackSphere Command Center")
    st.write(f"Viewing as **{role}** · Switch roles anytime in the sidebar to unlock Mentor or Judge actions.")

    total_votes = sum(p["votes"] for p in st.session_state.projects)
    open_slots = sum(max(0, t["max_size"] - len(t["members"])) for t in st.session_state.teams)
    open_tickets = sum(1 for tk in st.session_state.mentor_tickets if tk["status"] != "Resolved")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Active Squads", len(st.session_state.teams), f"{open_slots} open seats")
    m2.metric("Live Prototypes", len(st.session_state.projects), "Deployed")
    m3.metric("Community Upvotes", total_votes, "Live")
    m4.metric("Active Mentor Tickets", open_tickets, "Queue")

    st.divider()
    left_col, right_col = st.columns([1.25, 1])

    with left_col:
        st.subheader("🧭 Interactive Track Explorer")
        tracks = {
            "Smart Cities & Civic Tech": {
                "problem": "Solve everyday urban friction—local discovery, transit visibility, safety alerts, or civic reporting.",
                "judging_focus": "Everyday usability, speed, and zero-clutter navigation.",
                "prize": "₹50,000 + Incubation Credits",
            },
            "AI & Healthcare": {
                "problem": "Build practical triage assistants, vernacular medical summaries, or clinic workflow tools.",
                "judging_focus": "Accuracy, low-bandwidth resilience, and clear human-in-the-loop guardrails.",
                "prize": "₹50,000 + Compute Grant",
            },
            "Sustainability & IoT": {
                "problem": "Track energy, air quality, or waste streams with actionable real-time alerts.",
                "judging_focus": "Live sensor/API integration and measurable impact.",
                "prize": "₹40,000 + Hardware Kits",
            },
            "FinTech & Digital Public Infrastructure": {
                "problem": "Empower micro-merchants and students with instant bookkeeping, invoicing, or fraud alerts.",
                "judging_focus": "Trust, clarity, and frictionless onboarding.",
                "prize": "₹40,000 + Fintech Sandbox Access",
            },
        }
        selected_track = st.selectbox("Select a Track to Inspect", list(tracks.keys()))
        t_data = tracks[selected_track]
        st.info(f"**Problem Focus:** {t_data['problem']}")
        st.write(f"**What Judges Reward:** {t_data['judging_focus']}")
        st.write(f"**Track Award:** `{t_data['prize']}`")

    with right_col:
        st.subheader("📅 Live Run-of-Show")
        schedule = pd.DataFrame([
            {"Time": "09:00 AM", "Milestone": "Opening & Track Unlock", "Status": "Completed"},
            {"Time": "11:00 AM", "Milestone": "Squad Lock & Repo Init", "Status": "Completed"},
            {"Time": "04:00 PM", "Milestone": "Mentor Architecture Check
