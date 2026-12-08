import pandas as pd
import streamlit as st

# ---------------------------------------------------------
# 1. PAGE CONFIG & STYLING
# ---------------------------------------------------------
st.set_page_config(
    page_title="HackSphere | Interactive Hackathon Platform",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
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
""",
    unsafe_allow_html=True,
)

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

    role = (
        st.segmented_control(
            "Active Role",
            ["Participant", "Mentor", "Judge"],
            default="Participant",
        )
        or "Participant"
    )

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
    st.caption(
        f"Progress: **{completed_count}/{len(st.session_state.checklist)}** milestones done"
    )

# ---------------------------------------------------------
# 4. VIEW 1: COMMAND CENTER
# ---------------------------------------------------------
if nav == "🏠 Command Center":
    st.title("HackSphere Command Center")
    st.write(
        f"Viewing as **{role}** · Switch roles anytime in the sidebar to unlock Mentor or Judge actions."
    )

    total_votes = sum(p["votes"] for p in st.session_state.projects)
    open_slots = sum(
        max(0, t["max_size"] - len(t["members"])) for t in st.session_state.teams
    )
    open_tickets = sum(
        1 for tk in st.session_state.mentor_tickets if tk["status"] != "Resolved"
    )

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
        schedule = pd.DataFrame(
            [
                {
                    "Time": "09:00 AM",
                    "Milestone": "Opening & Track Unlock",
                    "Status": "Completed",
                },
                {
                    "Time": "11:00 AM",
                    "Milestone": "Squad Lock & Repo Init",
                    "Status": "Completed",
                },
                {
                    "Time": "04:00 PM",
                    "Milestone": "Mentor Architecture Check",
                    "Status": "Live Now",
                },
                {
                    "Time": "09:30 PM",
                    "Milestone": "Mid-Sprint Prototype Demo",
                    "Status": "Upcoming",
                },
                {
                    "Time": "10:00 AM",
                    "Milestone": "Code Freeze & Final Pitch",
                    "Status": "Upcoming",
                },
            ]
        )
        st.dataframe(schedule, use_container_width=True, hide_index=True)

# ---------------------------------------------------------
# 5. VIEW 2: SMART TEAM MATCHER
# ---------------------------------------------------------
elif nav == "🤝 Smart Team Matcher":
    st.title("Smart Team Matcher & Squad Builder")
    st.write(
        "Pick your skills to compute live compatibility scores and join or leave squads with one click."
    )

    f1, f2, f3 = st.columns([1.2, 1.5, 1])
    your_name = f1.text_input("Your Builder Name", value="Piyush")
    your_skills = f2.multiselect(
        "Your Skills",
        [
            "Python",
            "Streamlit",
            "React",
            "UI/UX",
            "Maps API",
            "PyTorch",
            "FastAPI",
            "IoT",
            "APIs",
            "Analytics",
        ],
        default=["Python", "Streamlit", "UI/UX"],
    )
    track_filter = f3.selectbox(
        "Filter Track",
        ["All Tracks"] + sorted({t["track"] for t in st.session_state.teams}),
    )

    st.divider()

    for team in st.session_state.teams:
        if track_filter != "All Tracks" and team["track"] != track_filter:
            continue

        overlap = set(your_skills).intersection(set(team["skills"]))
        match_pct = int((len(overlap) / max(1, len(team["skills"]))) * 100)
        seats_left = max(0, team["max_size"] - len(team["members"]))
        already_joined = team["id"] in st.session_state.joined_teams

        with st.container(border=True):
            c1, c2, c3 = st.columns([2.4, 1, 1])
            with c1:
                st.subheader(f"{team['team_name']} · `{team['track']}`")
                st.write(
                    f"**Needs:** {team['looking_for']} · **Members ({len(team['members'])}/{team['max_size']}):** {', '.join(team['members'])}"
                )
                badges = "".join(
                    f"<span class='skill-badge'>{s}</span>" for s in team["skills"]
                )
                st.markdown(badges, unsafe_allow_html=True)
            with c2:
                st.metric("Skill Match", f"{match_pct}%", f"{len(overlap)} shared")
            with c3:
                if already_joined:
                    if st.button(
                        "Leave Squad",
                        key=f"leave_{team['id']}",
                        use_container_width=True,
                    ):
                        if your_name in team["members"]:
                            team["members"].remove(your_name)
                        st.session_state.joined_teams.remove(team["id"])
                        st.rerun()
                elif seats_left > 0:
                    if st.button(
                        f"Join ({seats_left} left)",
                        key=f"join_{team['id']}",
                        type="primary",
                        use_container_width=True,
                    ):
                        member_label = your_name.strip() or "Guest Builder"
                        if member_label not in team["members"]:
                            team["members"].append(member_label)
                        st.session_state.joined_teams.add(team["id"])
                        st.rerun()
                else:
                    st.button(
                        "Full",
                        key=f"full_{team['id']}",
                        disabled=True,
                        use_container_width=True,
                    )

    st.divider()
    with st.expander("➕ Create a New Squad Listing"):
        with st.form("create_squad_form", clear_on_submit=True):
            nc1, nc2 = st.columns(2)
            new_team_name = nc1.text_input(
                "Squad Name", placeholder="e.g., PuneCivic Labs"
            )
            new_team_track = nc2.selectbox(
                "Track",
                [
                    "Smart Cities & Civic Tech",
                    "AI & Healthcare",
                    "Sustainability & IoT",
                    "FinTech & Digital Public Infrastructure",
                ],
            )
            nc3, nc4, nc5 = st.columns(3)
            new_role = nc3.text_input(
                "Role Needed", placeholder="Frontend / API Integration"
            )
            new_skills = nc4.multiselect(
                "Desired Stack",
                [
                    "Python",
                    "Streamlit",
                    "React",
                    "UI/UX",
                    "Maps API",
                    "PyTorch",
                    "FastAPI",
                    "IoT",
                    "APIs",
                    "Analytics",
                ],
                default=["Python", "Streamlit"],
            )
            new_max = nc5.number_input("Max Team Size", 2, 5, 4)

            if st.form_submit_button("Launch Squad", type="primary"):
                if new_team_name.strip() and new_role.strip():
                    st.session_state.teams.append(
                        {
                            "id": len(st.session_state.teams) + 1,
                            "team_name": new_team_name.strip(),
                            "track": new_team_track,
                            "looking_for": new_role.strip(),
                            "skills": new_skills or ["Python"],
                            "members": [your_name.strip() or "Founder"],
                            "max_size": int(new_max),
                            "contact": "@lead_builder",
                        }
                    )
                    st.success(f"Squad '{new_team_name}' is now live!")
                    st.rerun()
                else:
                    st.warning("Enter both a Squad Name and Role Needed.")

# ---------------------------------------------------------
# 6. VIEW 3: PROJECT GALLERY & LIVE FEEDBACK ARENA
# ---------------------------------------------------------
elif nav == "💡 Project Gallery & Arena":
    st.title("Live Prototype Gallery & Feedback Arena")
    st.write(
        "Test deployed apps, toggle upvotes, and leave actionable feedback for builders."
    )

    with st.expander("🚀 Submit a Live Prototype"):
        with st.form("submit_build_form", clear_on_submit=True):
            p1, p2 = st.columns(2)
            title = p1.text_input("Project Title", placeholder="e.g., HackSphere Live")
            team = p2.text_input("Team Name", placeholder="e.g., CivicPulse")
            track = st.selectbox(
                "Track",
                [
                    "Smart Cities & Civic Tech",
                    "AI & Healthcare",
                    "Sustainability & IoT",
                    "FinTech & Digital Public Infrastructure",
                ],
            )
            tagline = st.text_area(
                "What does it do?",
                placeholder="Describe the core user problem and live functionality.",
            )
            u1, u2 = st.columns(2)
            repo = u1.text_input(
                "GitHub Repo URL", value="https://github.com/piyush-sanglikar/HackSphere"
            )
            demo = u2.text_input(
                "Live App URL",
                value="https://hacksphere-d6ex28esdquunlgu6s6gzo.streamlit.app/",
            )

            if st.form_submit_button("Publish Prototype", type="primary"):
                if title.strip() and tagline.strip():
                    st.session_state.projects.append(
                        {
                            "id": 100 + len(st.session_state.projects) + 1,
                            "title": title.strip(),
                            "team": team.strip() or "Independent",
                            "track": track,
                            "tagline": tagline.strip(),
                            "repo": repo.strip(),
                            "demo": demo.strip(),
                            "votes": 1,
                            "scores": {
                                "Innovation": 8.5,
                                "Execution": 8.5,
                                "UX": 8.5,
                                "Impact": 8.5,
                            },
                            "comments": [],
                        }
                    )
                    st.success("Prototype added to gallery!")
                    st.rerun()
                else:
                    st.warning("Please provide both a Project Title and description.")

    sort_mode = st.radio(
        "Sort By", ["Most Upvoted", "Highest Judge Average"], horizontal=True
    )
    projects_sorted = sorted(
        st.session_state.projects,
        key=lambda p: (
            p["votes"]
            if sort_mode == "Most Upvoted"
            else sum(p["scores"].values()) / 4
        ),
        reverse=True,
    )

    for proj in projects_sorted:
        avg_score = sum(proj["scores"].values()) / len(proj["scores"])
        voted = proj["id"] in st.session_state.upvoted_ids

        with st.container(border=True):
            col_main, col_side = st.columns([3.5, 1])
            with col_main:
                st.subheader(proj["title"])
                st.caption(
                    f"Team **{proj['team']}** · `{proj['track']}` · Judge Avg: **{avg_score:.2f}/10**"
                )
                st.write(proj["tagline"])
                st.markdown(
                    f"[🔗 GitHub Repo]({proj['repo']}) &nbsp;|&nbsp; [🌐 Live Demo]({proj['demo']})"
                )

                with st.expander(f"💬 Peer Feedback ({len(proj['comments'])})"):
                    for c in proj["comments"]:
                        st.write(f"- {c}")
                    fb = st.text_input(
                        "Add quick feedback",
                        key=f"fb_input_{proj['id']}",
                        placeholder="Share UX or feature feedback...",
                    )
                    if st.button("Post Comment", key=f"fb_btn_{proj['id']}"):
                        if fb.strip():
                            proj["comments"].append(f"[{role}] {fb.strip()}")
                            st.rerun()

            with col_side:
                st.metric("Votes", proj["votes"])
                btn_label = "✓ Upvoted" if voted else "▲ Upvote"
                if st.button(
                    btn_label,
                    key=f"vote_{proj['id']}",
                    type="secondary" if voted else "primary",
                    use_container_width=True,
                ):
                    if voted:
                        proj["votes"] -= 1
                        st.session_state.upvoted_ids.remove(proj["id"])
                    else:
                        proj["votes"] += 1
                        st.session_state.upvoted_ids.add(proj["id"])
                    st.rerun()

# ---------------------------------------------------------
# 7. VIEW 4: LIVE MENTOR HELP DESK
# ---------------------------------------------------------
elif nav == "🆘 Live Mentor Help Desk":
    st.title("Live Mentor Help Desk")
    st.write(
        "Teams request unblocking help; switch to **Mentor** role in the sidebar to claim and resolve tickets."
    )

    with st.form("ticket_form", clear_on_submit=True):
        tc1, tc2, tc3 = st.columns([1.2, 1.2, 1])
        tk_team = tc1.text_input("Your Team Name", placeholder="e.g., CivicPulse")
        tk_topic = tc2.selectbox(
            "Help Category",
            [
                "Backend / API",
                "Streamlit Deployment",
                "UI/UX Simplification",
                "Pitch & Demo Flow",
            ],
        )
        tk_urgency = tc3.selectbox("Urgency", ["Medium", "High", "Critical"])
        tk_issue = st.text_input(
            "Describe what you're stuck on",
            placeholder="e.g., Need help structuring session_state for live filtering",
        )

        if st.form_submit_button("Request Mentor", type="primary"):
            if tk_team.strip() and tk_issue.strip():
                st.session_state.mentor_tickets.insert(
                    0,
                    {
                        "id": len(st.session_state.mentor_tickets) + 1,
                        "team": tk_team.strip(),
                        "topic": tk_topic,
                        "issue": tk_issue.strip(),
                        "urgency": tk_urgency,
                        "status": "Open",
                        "mentor": "Unassigned",
                    },
                )
                st.success("Ticket added to live mentor queue!")
                st.rerun()
            else:
                st.warning("Enter your Team Name and issue description.")

    st.divider()
    for tk in st.session_state.mentor_tickets:
        with st.container(border=True):
            c1, c2, c3 = st.columns([2.6, 1, 1.2])
            with c1:
                st.subheader(f"#{tk['id']} · {tk['team']} ({tk['topic']})")
                st.write(tk["issue"])
                st.caption(
                    f"Urgency: **{tk['urgency']}** · Assigned Mentor: **{tk['mentor']}**"
                )
            with c2:
                st.write(f"**Status:** {tk['status']}")
            with c3:
                if role == "Mentor":
                    if tk["status"] == "Open":
                        if st.button(
                            "Claim Ticket",
                            key=f"claim_{tk['id']}",
                            type="primary",
                            use_container_width=True,
                        ):
                            tk["status"] = "In Progress"
                            tk["mentor"] = "Active Mentor"
                            st.rerun()
                    elif tk["status"] == "In Progress":
                        if st.button(
                            "Mark Resolved",
                            key=f"resolve_{tk['id']}",
                            use_container_width=True,
                        ):
                            tk["status"] = "Resolved"
                            st.rerun()
                else:
                    st.caption("Switch role to **Mentor** to manage tickets")

# ---------------------------------------------------------
# 8. VIEW 5: PITCH & README STUDIO
# ---------------------------------------------------------
elif nav == "🎯 Pitch & README Studio":
    st.title("Interactive Pitch & README Generator")
    st.write(
        "Generate a crisp 3-minute demo script and a deployment-ready GitHub `README.md` in seconds."
    )

    g1, g2 = st.columns(2)
    proj_name = g1.text_input("Project Name", value="HackSphere")
    target_user = g2.text_input(
        "Target User", value="Hackathon organizers, builders, and judges"
    )
    core_problem = st.text_input(
        "Core Problem Solved",
        value="Disconnected spreadsheets, messy team formation, and static demo days",
    )
    key_features = st.text_area(
        "Key Interactive Features (one per line)",
        value="Smart skill-based squad matching\nLive prototype gallery with peer feedback & upvoting\nReal-time mentor help queue\nInteractive judge scoring console & live leaderboard",
    )

    features_list = [f.strip() for f in key_features.splitlines() if f.strip()]
    bullets_md = "\n".join(["- **" + feat + "**" for feat in features_list])

    tab_pitch, tab_readme = st.tabs(
        ["🎤 3-Minute Demo Pitch Script", "📄 Copy-Ready README.md"]
    )

    with tab_pitch:
        st.subheader("Timed Stage Script (180 Seconds)")
        st.markdown(
            "**0:00 – 0:30 | The Hook & Problem**  \n"
            '"Hi everyone, we\'re presenting **'
            + proj_name
            + "**. Right now, "
            + target_user
            + " struggle with "
            + core_problem.lower()
            + '."\n\n'
            "**0:30 – 2:15 | Live Product Walkthrough**  \n"
            '"Instead of static forms, **'
            + proj_name
            + "** runs as a live interactive workspace featuring:\n"
            + bullets_md
            + '\nLet me show you how a participant, mentor, and judge interact with it live right now..."\n\n'
            "**2:15 – 3:00 | Impact & What's Next**  \n"
            '"Everything is built with a clean, zero-clutter interface so any first-time user can navigate immediately without instructions. Thank you!"'
        )

    with tab_readme:
        readme_lines = [
            "# " + proj_name,
            "",
            "> Interactive platform built for **"
            + target_user
            + "** to solve **"
            + core_problem.lower()
            + "**.",
            "",
            "## Key Features",
            bullets_md,
            "",
            "## Quick Start (Local)",
            "```bash",
            "git clone [https://github.com/piyush-sanglikar/HackSphere.git](https://github.com/piyush-sanglikar/HackSphere.git)",
            "cd HackSphere",
            "pip install -r requirements.txt",
            "streamlit run app.py",
            "```",
        ]
        readme_text = "\n".join(readme_lines)
        st.code(readme_text, language="markdown")

# ---------------------------------------------------------
# 9. VIEW 6: JUDGE CONSOLE & LIVE LEADERBOARD
# ---------------------------------------------------------
elif nav == "🏆 Judge Console & Leaderboard":
    st.title("Live Leaderboard & Judge Scoring Console")

    if role == "Judge":
        st.success(
            "🧑‍⚖️ **Judge Mode Active:** Adjust scores below to update the live leaderboard immediately."
        )
        project_titles = [p["title"] for p in st.session_state.projects]
        chosen_title = st.selectbox("Select Prototype to Score", project_titles)
        target_proj = next(
            p for p in st.session_state.projects if p["title"] == chosen_title
        )

        sc1, sc2, sc3, sc4 = st.columns(4)
        s_inn = sc1.slider(
            "Innovation",
            min_value=1.0,
            max_value=10.0,
            value=float(target_proj["scores"]["Innovation"]),
            step=0.5,
        )
        s_exe = sc2.slider(
            "Technical Execution",
            min_value=1.0,
            max_value=10.0,
            value=float(target_proj["scores"]["Execution"]),
            step=0.5,
        )
        s_ux = sc3.slider(
            "UX Simplicity",
            min_value=1.0,
            max_value=10.0,
            value=float(target_proj["scores"]["UX"]),
            step=0.5,
        )
        s_imp = sc4.slider(
            "Real-World Impact",
            min_value=1.0,
            max_value=10.0,
            value=float(target_proj["scores"]["Impact"]),
            step=0.5,
        )

        if st.button("Save Official Judge Scores", type="primary"):
            target_proj["scores"] = {
                "Innovation": s_inn,
                "Execution": s_exe,
                "UX": s_ux,
                "Impact": s_imp,
            }
            st.success(f"Updated scores for {chosen_title}!")
            st.rerun()
    else:
        st.info(
            "Switch **Active Role** to **Judge** in the left sidebar to score prototypes live."
        )

    st.divider()
    rows = []
    for p in st.session_state.projects:
        sc = p["scores"]
        weighted = round(
            sc["Innovation"] * 0.25
            + sc["Execution"] * 0.30
            + sc["UX"] * 0.20
            + sc["Impact"] * 0.25,
            2,
        )
        row_item = {
            "Project": p["title"],
            "Team": p["team"],
            "Track": p["track"],
            "Votes": p["votes"],
            "Innovation": sc["Innovation"],
            "Execution": sc["Execution"],
            "UX": sc["UX"],
            "Impact": sc["Impact"],
            "Weighted Score": weighted,
        }
        rows.append(row_item)

    df_board = pd.DataFrame(rows).sort_values(by="Weighted Score", ascending=False)
