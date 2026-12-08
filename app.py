import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta

# ---------------------------------------------------------
# 1. PAGE CONFIG & CLEAN STYLING
# ---------------------------------------------------------
st.set_page_config(
    page_title="HackSphere | Interactive Hackathon Hub",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
    .metric-card {
        background-color: #161B22;
        border: 1px solid #30363D;
        border-radius: 10px;
        padding: 16px;
        text-align: center;
    }
    .tag-pill {
        display: inline-block;
        padding: 2px 10px;
        margin: 2px;
        border-radius: 12px;
        font-size: 0.8rem;
        background-color: #21262D;
        border: 1px solid #388BFD;
        color: #58A6FF;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. INITIALIZE PERSISTENT SESSION STATE
# ---------------------------------------------------------
if "teams" not in st.session_state:
    st.session_state.teams = [
        {
            "team_name": "CivicPulse",
            "track": "Smart Cities & Civic Tech",
            "looking_for": "Frontend / UI-UX",
            "skills": ["React", "Maps API", "Python"],
            "open_slots": 2,
            "contact": "@aarav_dev",
        },
        {
            "team_name": "MedSynth AI",
            "track": "AI & Healthcare",
            "looking_for": "ML Engineer",
            "skills": ["PyTorch", "FastAPI", "Streamlit"],
            "open_slots": 1,
            "contact": "@sneha_ml",
        },
        {
            "team_name": "GreenGrid",
            "track": "Sustainability & IoT",
            "looking_for": "Hardware / Full-Stack",
            "skills": ["ESP32", "Node.js", "Grafana"],
            "open_slots": 2,
            "contact": "@rohan_iot",
        },
    ]

if "projects" not in st.session_state:
    st.session_state.projects = [
        {
            "title": "NagarSetu — Local Civic Issue Tracker",
            "team": "CivicPulse",
            "track": "Smart Cities & Civic Tech",
            "summary": "Real-time pothole, waterlogging, and streetlight reporting with ward-level heatmaps.",
            "repo": "https://github.com/example/nagarsetu",
            "demo": "https://streamlit.app",
            "votes": 24,
            "innovation": 9.0,
            "execution": 8.5,
        },
        {
            "title": "DiagnoScan Lite",
            "team": "MedSynth AI",
            "track": "AI & Healthcare",
            "summary": "Offline-first triage assistant for rural clinics using lightweight vision models.",
            "repo": "https://github.com/example/diagnoscan",
            "demo": "https://streamlit.app",
            "votes": 19,
            "innovation": 8.8,
            "execution": 8.2,
        },
    ]

if "schedule_completed" not in st.session_state:
    st.session_state.schedule_completed = {
        "Opening Ceremony & Track Reveal": True,
        "Team Lock-in & Repo Setup": True,
        "Mentor Checkpoint 1": False,
        "Mid-Hackathon Prototype Freeze": False,
        "Final Pitch & Live Demo": False,
    }

# ---------------------------------------------------------
# 3. SIDEBAR: LIVE EVENT PULSE & QUICK NAVIGATION
# ---------------------------------------------------------
with st.sidebar:
    st.title("🚀 HackSphere")
    st.caption("Build. Collaborate. Ship Live.")

    nav = st.radio(
        "Navigate",
        [
            "🏠 Command Center",
            "🤝 Team Finder & Formation",
            "💡 Project Gallery & Voting",
            "🎯 Idea & Pitch Evaluator",
            "📊 Live Analytics & Leaderboard",
        ],
    )

    st.divider()
    st.subheader("⏱️ Submission Countdown")
    hours_left = st.slider("Simulate Hours Remaining", 1, 36, 14)
    progress_pct = int(((36 - hours_left) / 36) * 100)
    st.progress(progress_pct, text=f"{hours_left}h remaining ({progress_pct}% elapsed)")

    st.divider()
    st.subheader("✅ Builder Checklist")
    for milestone, done in st.session_state.schedule_completed.items():
        st.session_state.schedule_completed[milestone] = st.checkbox(milestone, value=done)

# ---------------------------------------------------------
# 4. VIEW 1: COMMAND CENTER
# ---------------------------------------------------------
if nav == "🏠 Command Center":
    st.title("HackSphere Command Center")
    st.write("Central workspace for builders, mentors, and judges to coordinate in real time.")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Active Teams", len(st.session_state.teams), "+2 today")
    c2.metric("Submitted Prototypes", len(st.session_state.projects), "Live")
    total_votes = sum(p["votes"] for p in st.session_state.projects)
    c3.metric("Community Votes", total_votes, "+7 last hr")
    open_spots = sum(t["open_slots"] for t in st.session_state.teams)
    c4.metric("Open Team Slots", open_spots, "Recruiting")

    st.divider()

    col_left, col_right = st.columns([1.3, 1])

    with col_left:
        st.subheader("🧭 Hackathon Tracks & Problem Statements")
        track_choice = st.selectbox(
            "Explore Track Details",
            [
                "Smart Cities & Civic Tech",
                "AI & Healthcare",
                "Sustainability & IoT",
                "FinTech & Digital Public Infrastructure",
            ],
        )

        track_details = {
            "Smart Cities & Civic Tech": {
                "brief": "Build citizen-first tools for urban mobility, local discovery, safety alerts, and municipal transparency.",
                "prize": "₹50,000 + Cloud Credits",
                "api_hint": "OpenStreetMap, Leaflet/Folium, GTFS Transit Feeds, Public Civic Datasets",
            },
            "AI & Healthcare": {
                "brief": "Create accessible diagnostic aids, vernacular health assistants, or hospital workflow optimizers.",
                "prize": "₹50,000 + GPU Compute Grants",
                "api_hint": "Hugging Face Inference, Whisper ASR, FHIR Mock APIs",
            },
            "Sustainability & IoT": {
                "brief": "Monitor energy consumption, urban air quality, or waste segregation with real-time dashboards.",
                "prize": "₹40,000 + Hardware Kits",
                "api_hint": "OpenAQ API, MQTT Brokers, Plotly Live Streams",
            },
            "FinTech & Digital Public Infrastructure": {
                "brief": "Simplify micro-merchant bookkeeping, fraud detection, or vernacular financial literacy.",
                "prize": "₹40,000 + Incubation Fast-Track",
                "api_hint": "Account Aggregator Sandboxes, OCR Receipt Parsers",
            },
        }

        info = track_details[track_choice]
        st.info(f"**Challenge Brief:** {info['brief']}")
        st.write(f"**Track Prize:** {info['prize']}")
        st.write(f"**Recommended Stack / Data:** `{info['api_hint']}`")

    with col_right:
        st.subheader("📅 Live Event Schedule")
        schedule_df = pd.DataFrame(
            [
                {"Time": "09:00 AM", "Session": "Kickoff & Problem Release", "Venue": "Main Auditorium"},
                {"Time": "11:30 AM", "Session": "Team Lock-in & Repo Init", "Venue": "Discord / Hub"},
                {"Time": "04:00 PM", "Session": "Mentor Architecture Review", "Venue": "Table 1–12"},
                {"Time": "09:00 PM", "Session": "Mid-Night Build Sprint", "Venue": "Hacking Zone"},
                {"Time": "10:00 AM (+1)", "Session": "Code Freeze & Demo Pitch", "Venue": "Demo Stage"},
            ]
        )
        st.dataframe(schedule_df, use_container_width=True, hide_index=True)

# ---------------------------------------------------------
# 5. VIEW 2: TEAM FINDER & FORMATION
# ---------------------------------------------------------
elif nav == "🤝 Team Finder & Formation":
    st.title("Team Finder & Squad Builder")
    st.write("Filter open squads by track or post your own team listing immediately.")

    filter_track = st.multiselect(
        "Filter by Track",
        options=list({t["track"] for t in st.session_state.teams}),
        default=[],
    )

    filtered_teams = [
        t for t in st.session_state.teams if not filter_track or t["track"] in filter_track
    ]

    for idx, team in enumerate(filtered_teams):
        with st.container(border=True):
            t_col1, t_col2, t_col3 = st.columns([2.2, 1.3, 1])
            with t_col1:
                st.subheader(f"{team['team_name']} · `{team['track']}`")
                st.write(f"**Looking for:** {team['looking_for']} | **Contact:** `{team['contact']}`")
                tags_html = "".join([f"<span class='tag-pill'>{s}</span>" for s in team["skills"]])
                st.markdown(tags_html, unsafe_allow_html=True)
            with t_col2:
                st.metric("Open Slots", team["open_slots"])
            with t_col3:
                if team["open_slots"] > 0:
                    if st.button("Request to Join", key=f"join_{idx}", use_container_width=True):
                        team["open_slots"] -= 1
                        st.success(f"Join request sent to {team['team_name']}!")
                        st.rerun()
                else:
                    st.button("Squad Full", key=f"full_{idx}", disabled=True, use_container_width=True)

    st.divider()
    st.subheader("➕ Post a New Team Listing")
    with st.form("new_team_form", clear_on_submit=True):
        f1, f2 = st.columns(2)
        t_name = f1.text_input("Team Name", placeholder="e.g., Deccan Builders")
        t_track = f2.selectbox(
            "Track",
            [
                "Smart Cities & Civic Tech",
                "AI & Healthcare",
                "Sustainability & IoT",
                "FinTech & Digital Public Infrastructure",
            ],
        )
        f3, f4, f5 = st.columns(3)
        t_role = f3.text_input("Role Needed", placeholder="e.g., Backend / UI Designer")
        t_skills = f4.text_input("Tech Stack (comma-separated)", placeholder="Python, Streamlit, GitHub")
        t_slots = f5.number_input("Open Slots", min_value=1, max_value=4, value=2)
        t_contact = st.text_input("Discord / GitHub Handle", placeholder="@yourhandle")

        if st.form_submit_button("Publish Team Listing", type="primary"):
            if t_name.strip() and t_role.strip():
                st.session_state.teams.append(
                    {
                        "team_name": t_name.strip(),
                        "track": t_track,
                        "looking_for": t_role.strip(),
                        "skills": [s.strip() for s in t_skills.split(",") if s.strip()] or ["Generalist"],
                        "open_slots": int(t_slots),
                        "contact": t_contact.strip() or "@builder",
                    }
                )
                st.success(f"Team '{t_name}' added to the board!")
                st.rerun()
            else:
                st.warning("Please enter both a Team Name and Role Needed.")

# ---------------------------------------------------------
# 6. VIEW 3: PROJECT GALLERY & LIVE VOTING
# ---------------------------------------------------------
elif nav == "💡 Project Gallery & Voting":
    st.title("Live Prototype Showcase & Upvoting")
    st.write("Submit your live app & GitHub repo, test peer builds, and upvote top prototypes.")

    with st.expander("🚀 Submit Your Hackathon Project", expanded=False):
        with st.form("submit_project_form", clear_on_submit=True):
            p1, p2 = st.columns(2)
            p_title = p1.text_input("Project Title", placeholder="e.g., HackSphere Live")
            p_team = p2.text_input("Team Name", placeholder="e.g., Solo / Squad Name")
            p_track = st.selectbox(
                "Category Track",
                [
                    "Smart Cities & Civic Tech",
                    "AI & Healthcare",
                    "Sustainability & IoT",
                    "FinTech & Digital Public Infrastructure",
                ],
            )
            p_summary = st.text_area("Elevator Pitch (2–3 lines)", placeholder="What problem does it solve and how does it work?")
            u1, u2 = st.columns(2)
            p_repo = u1.text_input("GitHub Repository URL", value="https://github.com/piyush-sanglikar/HackSphere")
            p_demo = u2.text_input("Live App URL", value="https://hacksphere-d6ex28esdquunlgu6s6gzo.streamlit.app/")

            if st.form_submit_button("Submit Project to Gallery", type="primary"):
                if p_title.strip() and p_summary.strip():
                    st.session_state.projects.append(
                        {
                            "title": p_title.strip(),
                            "team": p_team.strip() or "Independent Builder",
                            "track": p_track,
                            "summary": p_summary.strip(),
                            "repo": p_repo.strip(),
                            "demo": p_demo.strip(),
                            "votes": 1,
                            "innovation": 8.5,
                            "execution": 8.5,
                        }
                    )
                    st.success("Project submitted and live in the gallery!")
                    st.rerun()
                else:
                    st.warning("Project Title and Elevator Pitch are required.")

    st.divider()
    sort_by = st.radio("Sort Gallery By", ["Most Upvoted", "Highest Judge Score"], horizontal=True)

    sorted_projects = sorted(
        st.session_state.projects,
        key=lambda x: x["votes"] if sort_by == "Most Upvoted" else (x["innovation"] + x["execution"]),
        reverse=True,
    )

    for idx, proj in enumerate(sorted_projects):
        with st.container(border=True):
            c_info, c_vote = st.columns([4, 1])
            with c_info:
                st.subheader(proj["title"])
                st.caption(f"By **{proj['team']}** · Track: `{proj['track']}`")
                st.write(proj["summary"])
                st.markdown(f"[🔗 GitHub Repo]({proj['repo']}) &nbsp;|&nbsp; [🌐 Live Demo]({proj['demo']})")
            with c_vote:
                st.metric("Upvotes", proj["votes"])
                if st.button("▲ Upvote", key=f"vote_{idx}", use_container_width=True):
                    proj["votes"] += 1
                    st.rerun()

# ---------------------------------------------------------
# 7. VIEW 4: INTERACTIVE IDEA & PITCH EVALUATOR
# ---------------------------------------------------------
elif nav == "🎯 Idea & Pitch Evaluator":
    st.title("Hackathon Idea & Pitch Readiness Simulator")
    st.write("Test how judges will score your idea before stepping on stage.")

    col_in, col_out = st.columns([1.2, 1])

    with col_in:
        idea_name = st.text_input("Project Name", value="HackSphere")
        problem_clarity = st.slider("1. Real-World Problem Severity (1–10)", 1, 10, 8)
        working_demo = st.slider("2. Live Working Prototype Completeness (1–10)", 1, 10, 9)
        ux_simplicity = st.slider("3. Everyday User Simplicity & Clutter-Free UI (1–10)", 1, 10, 8)
        tech_depth = st.slider("4. Technical Execution & Data Integration (1–10)", 1, 10, 8)
        pitch_time = st.number_input("Planned Pitch Duration (minutes)", 1.0, 10.0, 3.0, step=0.5)

    with col_out:
        weighted_score = (
            problem_clarity * 0.25
            + working_demo * 0.35
            + ux_simplicity * 0.20
            + tech_depth * 0.20
        )
        st.subheader(f"Readiness Score: {weighted_score:.2f} / 10")
        st.progress(int(weighted_score * 10))

        if weighted_score >= 8.5:
            st.success("🏆 **Podium Contender:** Strong working demo and clear user value.")
        elif weighted_score >= 7.0:
            st.info("⚡ **Solid Finalist:** Tighten your 30-second hook and highlight live functionality.")
        else:
            st.warning("🛠️ **Needs Polish:** Prioritize a working end-to-end user flow over extra slides.")

        if pitch_time > 4.0:
            st.error("⏱️ Warning: Most hackathon pitches enforce a strict 3–4 minute cap. Trim intro slides.")
        else:
            st.caption(f"✅ {pitch_time} min fits standard demo-day pacing (60s problem + 120s live demo).")

# ---------------------------------------------------------
# 8. VIEW 5: LIVE ANALYTICS & LEADERBOARD
# ---------------------------------------------------------
elif nav == "📊 Live Analytics & Leaderboard":
    st.title("Live Hackathon Analytics & Judge Leaderboard")

    df_projects = pd.DataFrame(st.session_state.projects)
    df_projects["Total Judge Score"] = (df_projects["innovation"] + df_projects["execution"]).round(1)

    chart_c1, chart_c2 = st.columns(2)

    with chart_c1:
        st.subheader("Votes by Prototype")
        fig_votes = px.bar(
            df_projects,
            x="title",
            y="votes",
            color="track",
            text="votes",
            labels={"title": "Project", "votes": "Community Votes"},
        )
        fig_votes.update_layout(showlegend=True, height=360)
        st.plotly_chart(fig_votes, use_container_width=True)

    with chart_c2:
        st.subheader("Teams by Track")
        df_teams = pd.DataFrame(st.session_state.teams)
        track_counts = df_teams["track"].value_counts().reset_index()
        track_counts.columns = ["Track", "Teams"]
        fig_tracks = px.pie(track_counts, names="Track", values="Teams", hole=0.45)
        fig_tracks.update_layout(height=360)
        st.plotly_chart(fig_tracks, use_container_width=True)

    st.subheader("🏅 Official Judge Standings")
    st.dataframe(
        df_projects[["title", "team", "track", "votes", "innovation", "execution", "Total Judge Score"]].sort_values(
            by="Total Judge Score", ascending=False
        ),
        use_container_width=True,
        hide_index=True,
    )
