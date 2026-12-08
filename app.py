import pandas as pd
import streamlit as st

# ---------------------------------------------------------
# 1. PAGE CONFIG & UNSTOP-INSPIRED DASHBOARD STYLING
# ---------------------------------------------------------
st.set_page_config(
    page_title="HackSphere | Hackathon & Builder Hub",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
    .block-container {padding-top: 1.2rem; padding-bottom: 2rem;}
    .hero-banner {
        background: linear-gradient(120deg, #1E3A8A 0%, #0F172A 65%, #1E1B4B 100%);
        border: 1px solid #334155;
        border-radius: 14px;
        padding: 22px 26px;
        margin-bottom: 18px;
    }
    .pill-tag {
        display: inline-block;
        padding: 3px 10px;
        margin: 2px 4px 2px 0;
        border-radius: 999px;
        font-size: 0.76rem;
        font-weight: 600;
        background-color: #1E293B;
        border: 1px solid #475569;
        color: #E2E8F0;
    }
    .prize-badge {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 8px;
        font-size: 0.78rem;
        font-weight: 600;
        background-color: #064E3B;
        border: 1px solid #10B981;
        color: #A7F3D0;
    }
</style>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# 2. PERSISTENT SESSION STATE
# ---------------------------------------------------------
if "challenges" not in st.session_state:
    st.session_state.challenges = [
        {
            "id": "HS-01",
            "title": "UrbanPulse Civic & Mobility Sprint",
            "organizer": "Deccan Civic Labs",
            "category": "Hackathon",
            "mode": "Hybrid",
            "prize": "₹75,000 + Cloud Credits",
            "registrations": 340,
            "days_left": 3,
            "tags": ["Civic Tech", "Maps", "Python"],
            "brief": "Build fast, clutter-free tools for local transit visibility, civic issue reporting, or neighborhood discovery.",
        },
        {
            "id": "HS-02",
            "title": "HealthBridge AI Triage Challenge",
            "organizer": "MedAI Collective",
            "category": "AI Challenge",
            "mode": "Online",
            "prize": "₹60,000 + GPU Grants",
            "registrations": 515,
            "days_left": 5,
            "tags": ["AI / ML", "Healthcare", "Streamlit"],
            "brief": "Design practical symptom/triage workflows or vernacular health assistants with transparent fallbacks.",
        },
        {
            "id": "HS-03",
            "title": "EcoGrid Smart Sustainability Hack",
            "organizer": "GreenFuture Network",
            "category": "Innovation Sprint",
            "mode": "Offline",
            "prize": "₹50,000 + Hardware Kits",
            "registrations": 218,
            "days_left": 7,
            "tags": ["Sustainability", "Analytics", "IoT"],
            "brief": "Create interactive dashboards and alert systems for energy efficiency, air quality, or waste tracking.",
        },
        {
            "id": "HS-04",
            "title": "BharatFin Micro-Merchant Builder",
            "organizer": "DPI Sandbox",
            "category": "Hackathon",
            "mode": "Online",
            "prize": "₹80,000 + Incubation",
            "registrations": 420,
            "days_left": 2,
            "tags": ["FinTech", "APIs", "UX"],
            "brief": "Simplify bookkeeping, cashflow tracking, and digital onboarding for small shops and students.",
        },
    ]

if "registered_ids" not in st.session_state:
    st.session_state.registered_ids = {"HS-01"}

if "bookmarked_ids" not in st.session_state:
    st.session_state.bookmarked_ids = {"HS-02"}

if "submissions" not in st.session_state:
    st.session_state.submissions = [
        {
            "project": "NagarSetu Live",
            "team": "CivicPulse",
            "challenge": "UrbanPulse Civic & Mobility Sprint",
            "round": "Round 2: Prototype Demo",
            "status": "Shortlisted",
            "votes": 34,
            "score": 8.9,
        },
        {
            "project": "ArogyaVoice Lite",
            "team": "MedSynth AI",
            "challenge": "HealthBridge AI Triage Challenge",
            "round": "Round 1: Idea & Architecture",
            "status": "Under Review",
            "votes": 27,
            "score": 8.5,
        },
    ]

if "my_profile" not in st.session_state:
    st.session_state.my_profile = {
        "name": "Piyush",
        "role": "Builder / Full-Stack",
        "team_name": "HackSphere Squad",
        "ready_to_team": True,
    }

# ---------------------------------------------------------
# 3. SIDEBAR NAVIGATION & BUILDER CARD
# ---------------------------------------------------------
with st.sidebar:
    st.title("⚡ HackSphere")
    st.caption("Opportunities · Teams · Submissions · Leaderboard")

    page = st.radio(
        "Dashboard Sections",
        [
            "🧭 Explore Hub",
            "📌 My Dashboard",
            "🧩 Team & Squad Board",
            "📤 Submit & Vote Arena",
            "🏆 Leaderboard & Insights",
        ],
    )

    st.divider()
    st.subheader("👤 Builder Pass")
    st.write(f"**{st.session_state.my_profile['name']}** · {st.session_state.my_profile['role']}")
    st.caption(f"Squad: `{st.session_state.my_profile['team_name']}`")

    c_a, c_b = st.columns(2)
    c_a.metric("Registered", len(st.session_state.registered_ids))
    c_b.metric("Saved", len(st.session_state.bookmarked_ids))

# ---------------------------------------------------------
# 4. VIEW 1: UNSTOP-STYLE EXPLORE HUB
# ---------------------------------------------------------
if page == "🧭 Explore Hub":
    st.markdown(
        """
        <div class="hero-banner">
            <h2 style="margin:0 0 6px 0; color:#FFFFFF;">Discover Hackathons, Sprints & Builder Challenges</h2>
            <p style="margin:0; color:#CBD5E1;">Filter live challenges, bookmark opportunities, register in one click, and track active rounds.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Search & Filter Bar
    s1, s2, s3, s4 = st.columns([2, 1.2, 1.2, 1.2])
    search_q = s1.text_input("Search challenges, tracks, or organizers", placeholder="e.g., Civic, AI, Sustainability...")
    cat_filter = s2.selectbox("Category", ["All", "Hackathon", "AI Challenge", "Innovation Sprint"])
    mode_filter = s3.selectbox("Mode", ["All", "Online", "Hybrid", "Offline"])
    sort_by = s4.selectbox("Sort By", ["Closing Soonest", "Most Popular", "Highest Prize"])

    def prize_num(p_str: str) -> int:
        digits = "".join(ch for ch in p_str if ch.isdigit())
        return int(digits) if digits else 0

    filtered = []
    for ch in st.session_state.challenges:
        q = search_q.strip().lower()
        matches_q = (
            not q
            or q in ch["title"].lower()
            or q in ch["brief"].lower()
            or q in ch["organizer"].lower()
            or any(q in t.lower() for t in ch["tags"])
        )
        matches_cat = cat_filter == "All" or ch["category"] == cat_filter
        matches_mode = mode_filter == "All" or ch["mode"] == mode_filter
        if matches_q and matches_cat and matches_mode:
            filtered.append(ch)

    if sort_by == "Closing Soonest":
        filtered.sort(key=lambda x: x["days_left"])
    elif sort_by == "Most Popular":
        filtered.sort(key=lambda x: x["registrations"], reverse=True)
    else:
        filtered.sort(key=lambda x: prize_num(x["prize"]), reverse=True)

    st.caption(f"Showing **{len(filtered)}** active opportunities")

    # 2-Column Card Grid
    for i in range(0, len(filtered), 2):
        cols = st.columns(2)
        for idx_in_row, ch in enumerate(filtered[i : i + 2]):
            is_reg = ch["id"] in st.session_state.registered_ids
            is_saved = ch["id"] in st.session_state.bookmarked_ids

            with cols[idx_in_row]:
                with st.container(border=True):
                    top_l, top_r = st.columns([3, 1.2])
                    with top_l:
                        st.markdown(f"<span class='pill-tag'>{ch['category']}</span> <span class='pill-tag'>{ch['mode']}</span>", unsafe_allow_html=True)
                    with top_r:
                        st.caption(f"⏳ **{ch['days_left']}d left**")

                    st.subheader(ch["title"])
                    st.caption(f"By **{ch['organizer']}** · {ch['registrations']} builders joined")
                    st.write(ch["brief"])
                    st.markdown(f"<span class='prize-badge'>🏆 {ch['prize']}</span>", unsafe_allow_html=True)

                    st.write("")
                    b1, b2 = st.columns([2, 1])
                    with b1:
                        if is_reg:
                            if st.button("✓ Registered", key=f"unreg_{ch['id']}", use_container_width=True):
                                st.session_state.registered_ids.remove(ch["id"])
                                ch["registrations"] -= 1
                                st.rerun()
                        else:
                            if st.button("Register Now", key=f"reg_{ch['id']}", type="primary", use_container_width=True):
                                st.session_state.registered_ids.add(ch["id"])
                                ch["registrations"] += 1
                                st.rerun()
                    with b2:
                        save_label = "★ Saved" if is_saved else "☆ Save"
                        if st.button(save_label, key=f"save_{ch['id']}", use_container_width=True):
                            if is_saved:
                                st.session_state.bookmarked_ids.remove(ch["id"])
                            else:
                                st.session_state.bookmarked_ids.add(ch["id"])
                            st.rerun()

# ---------------------------------------------------------
# 5. VIEW 2: PERSONAL BUILDER DASHBOARD
# ---------------------------------------------------------
elif page == "📌 My Dashboard":
    st.title("My Builder Dashboard")
    st.write("Track your active registrations, saved challenges, and round-by-round readiness.")

    with st.expander("✏️ Edit Builder Profile"):
        with st.form("profile_form"):
            p_col1, p_col2, p_col3 = st.columns(3)
            p_name = p_col1.text_input("Display Name", value=st.session_state.my_profile["name"])
            p_role = p_col2.text_input("Primary Role", value=st.session_state.my_profile["role"])
            p_team = p_col3.text_input("Team Name", value=st.session_state.my_profile["team_name"])
            if st.form_submit_button("Update Pass", type="primary"):
                st.session_state.my_profile["name"] = p_name.strip() or "Builder"
                st.session_state.my_profile["role"] = p_role.strip() or "Developer"
                st.session_state.my_profile["team_name"] = p_team.strip() or "Solo / Squad"
                st.success("Builder pass updated!")
                st.rerun()

    st.subheader("🎟️ Registered Challenges")
    my_regs = [c for c in st.session_state.challenges if c["id"] in st.session_state.registered_ids]
    if not my_regs:
        st.info("You haven't registered for any challenge yet. Go to **Explore Hub** and click **Register Now**.")
    else:
        for ch in my_regs:
            with st.container(border=True):
                c1, c2, c3 = st.columns([2.5, 1.5, 1])
                with c1:
                    st.markdown(f"**{ch['title']}** · `{ch['mode']}`")
                    st.caption(f"Organizer: {ch['organizer']} · Prize: {ch['prize']}")
                with c2:
                    st.write(f"Deadline: **{ch['days_left']} days left**")
                with c3:
                    round_pct = st.slider(
                        "Prep %",
                        0,
                        100,
                        65,
                        key=f"prep_{ch['id']}",
                    )
                    st.progress(round_pct)

# ---------------------------------------------------------
# 6. VIEW 3: TEAM & SQUAD BOARD
# ---------------------------------------------------------
elif page == "🧩 Team & Squad Board":
    st.title("Team Formation & Squad Board")
    st.write("Connect with teammates by role or publish a call for collaborators.")

    if "squads" not in st.session_state:
        st.session_state.squads = [
            {"name": "CivicPulse", "challenge": "UrbanPulse Civic & Mobility Sprint", "need": "UI/UX & Frontend", "spots": 2},
            {"name": "MedSynth AI", "challenge": "HealthBridge AI Triage Challenge", "need": "Data & Deployment", "spots": 1},
            {"name": "EcoGrid Makers", "challenge": "EcoGrid Smart Sustainability Hack", "need": "Backend & APIs", "spots": 2},
        ]

    need_filter = st.selectbox("Filter by Needed Role", ["All Roles", "UI/UX & Frontend", "Data & Deployment", "Backend & APIs"])

    for idx, sq in enumerate(st.session_state.squads):
        if need_filter != "All Roles" and sq["need"] != need_filter:
            continue
        with st.container(border=True):
            s1, s2, s3 = st.columns([2.5, 1.2, 1])
            with s1:
                st.subheader(sq["name"])
                st.caption(f"Challenge: **{sq['challenge']}** · Looking for: `{sq['need']}`")
            with s2:
                st.metric("Open Spots", sq["spots"])
            with s3:
                if sq["spots"] > 0:
                    if st.button("Apply to Join", key=f"apply_{idx}", type="primary", use_container_width=True):
                        sq["spots"] -= 1
                        st.success(f"Applied to {sq['name']}!")
                        st.rerun()
                else:
                    st.button("Filled", key=f"filled_{idx}", disabled=True, use_container_width=True)

    st.divider()
    st.subheader("➕ Post a Teammate Request")
    with st.form("post_squad_form", clear_on_submit=True):
        f1, f2, f3 = st.columns(3)
        sq_name = f1.text_input("Squad Name", placeholder="e.g., Pune Builders")
        sq_need = f2.selectbox("Role Needed", ["UI/UX & Frontend", "Data & Deployment", "Backend & APIs"])
        sq_spots = f3.number_input("Spots Open", 1, 4, 2)
        sq_chal = st.selectbox("Target Challenge", [c["title"] for c in st.session_state.challenges])
        if st.form_submit_button("Publish Request", type="primary"):
            if sq_name.strip():
                st.session_state.squads.append({
                    "name": sq_name.strip(),
                    "challenge": sq_chal,
                    "need": sq_need,
                    "spots": int(sq_spots),
                })
                st.success("Squad listing published!")
                st.rerun()
            else:
                st.warning("Please enter a Squad Name.")

# ---------------------------------------------------------
# 7. VIEW 4: SUBMIT & VOTE ARENA
# ---------------------------------------------------------
elif page == "📤 Submit & Vote Arena":
    st.title("Project Submissions & Live Voting")
    st.write("Submit your project entry for an active round or upvote top community builds.")

    with st.expander("🚀 Submit Project Entry"):
        with st.form("sub_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            proj_title = c1.text_input("Project Name", placeholder="e.g., HackSphere Live")
            team_name = c2.text_input("Team Name", value=st.session_state.my_profile["team_name"])
            chal_sel = st.selectbox("Challenge", [c["title"] for c in st.session_state.challenges])
            round_sel = st.selectbox("Current Round", ["Round 1: Idea & Architecture", "Round 2: Prototype Demo", "Final Pitch"])
            if st.form_submit_button("Submit Entry", type="primary"):
                if proj_title.strip():
                    st.session_state.submissions.append({
                        "project": proj_title.strip(),
                        "team": team_name.strip() or "Solo Builder",
                        "challenge": chal_sel,
                        "round": round_sel,
                        "status": "Submitted",
                        "votes": 1,
                        "score": 8.4,
                    })
                    st.success("Project submitted!")
                    st.rerun()
                else:
                    st.warning("Project Name is required.")

    for idx, sub in enumerate(st.session_state.submissions):
        with st.container(border=True):
            m1, m2, m3 = st.columns([3, 1.3, 1])
            with m1:
                st.subheader(sub["project"])
                st.caption(f"Team **{sub['team']}** · `{sub['round']}` · Status: **{sub['status']}**")
                st.write(f"Challenge: {sub['challenge']}")
            with m2:
                st.metric("Votes", sub["votes"])
            with m3:
                if st.button("▲ Vote", key=f"sub_vote_{idx}", type="primary", use_container_width=True):
                    sub["votes"] += 1
                    st.rerun()

# ---------------------------------------------------------
# 8. VIEW 5: LEADERBOARD & INSIGHTS
# ---------------------------------------------------------
elif page == "🏆 Leaderboard & Insights":
    st.title("Live Leaderboard & Challenge Insights")

    df_sub = pd.DataFrame(st.session_state.submissions).sort_values(by="votes", ascending=False)
    df_ch = pd.DataFrame(st.session_state.challenges)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Top Voted Projects")
        st.bar_chart(df_sub.set_index("project")["votes"], height=300)
    with col2:
        st.subheader("Registrations by Challenge")
        st.bar_chart(df_ch.set_index("title")["registrations"], height=300)

    st.subheader("📊 Submission Standings")
    st.dataframe(df_sub, use_container_width=True, hide_index=True)
