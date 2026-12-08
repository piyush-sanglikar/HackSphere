import html
import pandas as pd
import streamlit as st

from logic import (
    CATEGORIES,
    MODES,
    ROLES,
    STAGES,
    clean_text,
    filter_and_sort_challenges,
    is_safe_http_url,
    toggle_vote,
)

st.set_page_config(
    page_title="HackSphere | Hackathon & Builder Hub",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
        max-width: 1280px;
    }
    .hub-header {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 60%, #172554 100%);
        border: 1px solid #334155;
        border-radius: 14px;
        padding: 24px 28px;
        margin-bottom: 20px;
    }
    .hub-header h1 {
        margin: 0 0 6px 0;
        font-size: 1.75rem;
        font-weight: 700;
        color: #F8FAFC;
    }
    .hub-header p {
        margin: 0;
        font-size: 0.98rem;
        color: #CBD5E1;
    }
    .badge-soft {
        display: inline-block;
        padding: 3px 10px;
        margin-right: 6px;
        border-radius: 6px;
        font-size: 0.76rem;
        font-weight: 600;
        background-color: #1E293B;
        border: 1px solid #475569;
        color: #F8FAFC;
    }
    .badge-prize {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 6px;
        font-size: 0.78rem;
        font-weight: 600;
        background-color: #064E3B;
        border: 1px solid #10B981;
        color: #ECFDF5;
    }
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_data
def default_challenges() -> list[dict]:
    return [
        {
            "id": "HS-01",
            "title": "UrbanPulse Civic & Mobility Sprint",
            "organizer": "Maharashtra Civic Tech Lab",
            "category": "Hackathon",
            "mode": "Hybrid",
            "prize": "₹75,000 + Cloud Credits",
            "registrations": 340,
            "days_left": 3,
            "brief": "Build fast, clear tools for local transit visibility, civic issue reporting, or neighborhood discovery.",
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
            "brief": "Design practical triage workflows or vernacular health assistants with reliable fallbacks.",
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
            "brief": "Create clear dashboards and alert workflows for energy use, air quality, or waste tracking.",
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
            "brief": "Simplify bookkeeping, cashflow visibility, and digital onboarding for small businesses.",
        },
    ]


if "challenges" not in st.session_state:
    st.session_state.challenges = [dict(item) for item in default_challenges()]
if "registered_ids" not in st.session_state:
    st.session_state.registered_ids = {"HS-01"}
if "bookmarked_ids" not in st.session_state:
    st.session_state.bookmarked_ids = {"HS-02"}
if "squads" not in st.session_state:
    st.session_state.squads = [
        {
            "name": "CivicPulse",
            "challenge": "UrbanPulse Civic & Mobility Sprint",
            "need": "UI/UX & Frontend",
            "spots": 2,
        },
        {
            "name": "MedSynth AI",
            "challenge": "HealthBridge AI Triage Challenge",
            "need": "Data & Deployment",
            "spots": 1,
        },
        {
            "name": "EcoGrid Makers",
            "challenge": "EcoGrid Smart Sustainability Hack",
            "need": "Backend & APIs",
            "spots": 2,
        },
    ]
if "submissions" not in st.session_state:
    st.session_state.submissions = [
        {
            "id": "SUB-1",
            "project": "NagarSetu Live",
            "team": "CivicPulse",
            "challenge": "UrbanPulse Civic & Mobility Sprint",
            "round": "Round 2: Prototype Demo",
            "status": "Shortlisted",
            "votes": 34,
            "repo_url": "https://github.com/piyush-sanglikar/HackSphere",
        },
        {
            "id": "SUB-2",
            "project": "ArogyaVoice Lite",
            "team": "MedSynth AI",
            "challenge": "HealthBridge AI Triage Challenge",
            "round": "Round 1: Idea & Architecture",
            "status": "Under Review",
            "votes": 27,
            "repo_url": "https://github.com/piyush-sanglikar/HackSphere",
        },
    ]
if "voted_submissions" not in st.session_state:
    st.session_state.voted_submissions = set()
if "profile" not in st.session_state:
    st.session_state.profile = {
        "name": "Piyush",
        "role": "Full-Stack & Civic Builder",
        "squad": "HackSphere Squad",
    }

with st.sidebar:
    st.title("⚡ HackSphere")
    st.caption("Hackathons · Teams · Submissions · Standings")

    section = st.radio(
        "Workspace Sections",
        [
            "🧭 Explore Challenges",
            "📌 My Workspace",
            "🧩 Find a Team",
            "📤 Submissions & Voting",
            "🏆 Leaderboard",
        ],
    )

    st.divider()
    st.markdown(f"**{html.escape(st.session_state.profile['name'])}**")
    st.caption(
        f"{html.escape(st.session_state.profile['role'])} · `{html.escape(st.session_state.profile['squad'])}`"
    )

    k1, k2 = st.columns(2)
    k1.metric("Registered", len(st.session_state.registered_ids))
    k2.metric("Bookmarked", len(st.session_state.bookmarked_ids))

if section == "🧭 Explore Challenges":
    st.markdown(
        """
        <div class="hub-header">
            <h1>HackSphere Challenge Hub</h1>
            <p>Browse active hackathons and builder sprints, filter by mode or track, and register in one click.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    s1, s2, s3 = st.columns(3)
    s1.metric("Active Challenges", len(st.session_state.challenges))
    s2.metric(
        "Total Builders Enrolled",
        sum(c["registrations"] for c in st.session_state.challenges),
    )
    s3.metric("Your Active Registrations", len(st.session_state.registered_ids))

    f1, f2, f3, f4 = st.columns([2.2, 1.2, 1.2, 1.2])
    query = f1.text_input("Search challenges", placeholder="Search by title, organizer, or topic...")
    cat_sel = f2.selectbox("Category", ["All Categories"] + CATEGORIES)
    mode_sel = f3.selectbox("Mode", ["All Modes"] + MODES)
    sort_sel = f4.selectbox("Sort by", ["Closing Soonest", "Most Popular"])

    visible_challenges = filter_and_sort_challenges(
        st.session_state.challenges,
        query=query,
        category=cat_sel,
        mode=mode_sel,
        sort_by=sort_sel,
    )

    if not visible_challenges:
        st.info("No challenges match your current filter. Clear search text or select **All Categories**.")
    else:
        for i in range(0, len(visible_challenges), 2):
            row_cols = st.columns(2)
            for idx, ch in enumerate(visible_challenges[i : i + 2]):
                is_reg = ch["id"] in st.session_state.registered_ids
                is_saved = ch["id"] in st.session_state.bookmarked_ids
                safe_cat = html.escape(ch["category"])
                safe_mode = html.escape(ch["mode"])
                safe_prize = html.escape(ch["prize"])

                with row_cols[idx]:
                    with st.container(border=True):
                        top_left, top_right = st.columns([3, 1])
                        with top_left:
                            st.markdown(
                                f"<span class='badge-soft'>{safe_cat}</span><span class='badge-soft'>{safe_mode}</span>",
                                unsafe_allow_html=True,
                            )
                        with top_right:
                            st.caption(f"**{ch['days_left']}d left**")

                        st.subheader(ch["title"])
                        st.caption(f"{ch['organizer']} · {ch['registrations']} participants")
                        st.write(ch["brief"])
                        st.markdown(f"<span class='badge-prize'>{safe_prize}</span>", unsafe_allow_html=True)
                        st.write("")

                        act1, act2 = st.columns([2, 1])
                        with act1:
                            if is_reg:
                                if st.button("Registered ✓", key=f"unreg_{ch['id']}", use_container_width=True):
                                    st.session_state.registered_ids.remove(ch["id"])
                                    ch["registrations"] = max(0, ch["registrations"] - 1)
                                    st.rerun()
                            else:
                                if st.button("Register", key=f"reg_{ch['id']}", type="primary", use_container_width=True):
                                    st.session_state.registered_ids.add(ch["id"])
                                    ch["registrations"] += 1
                                    st.rerun()
                        with act2:
                            btn_txt = "Saved ★" if is_saved else "Save ☆"
                            if st.button(btn_txt, key=f"bm_{ch['id']}", use_container_width=True):
                                if is_saved:
                                    st.session_state.bookmarked_ids.remove(ch["id"])
                                else:
                                    st.session_state.bookmarked_ids.add(ch["id"])
                                st.rerun()

elif section == "📌 My Workspace":
    st.title("My Workspace")
    st.caption("Update your builder profile and track readiness for registered challenges.")

    with st.expander("Edit Builder Profile", expanded=False):
        with st.form("edit_profile"):
            p1, p2, p3 = st.columns(3)
            name_in = p1.text_input("Name", max_chars=60, value=st.session_state.profile["name"])
            role_in = p2.text_input("Primary Role", max_chars=80, value=st.session_state.profile["role"])
            squad_in = p3.text_input("Squad Name", max_chars=60, value=st.session_state.profile["squad"])
            if st.form_submit_button("Save Profile", type="primary"):
                st.session_state.profile["name"] = clean_text(name_in, max_len=60, fallback="Builder")
                st.session_state.profile["role"] = clean_text(role_in, max_len=80, fallback="Developer")
                st.session_state.profile["squad"] = clean_text(squad_in, max_len=60, fallback="Solo Builder")
                st.success("Profile saved.")
                st.rerun()

    st.subheader("Registered Challenges")
    enrolled = [c for c in st.session_state.challenges if c["id"] in st.session_state.registered_ids]
    if not enrolled:
        st.info("No active registrations yet. Open **Explore Challenges** to register.")
    else:
        for ch in enrolled:
            with st.container(border=True):
                c1, c2, c3 = st.columns([2.5, 1.2, 1.3])
                with c1:
                    st.markdown(f"**{ch['title']}**")
                    st.caption(f"{ch['mode']} · {ch['days_left']} days remaining · {ch['prize']}")
                with c2:
                    st.write(f"Squad: `{st.session_state.profile['squad']}`")
                with c3:
                    prep = st.slider(f"Readiness percentage for {ch['title']}", 0, 100, 70, key=f"ready_{ch['id']}")
                    st.progress(prep, text=f"{prep}% ready")

elif section == "🧩 Find a Team":
    st.title("Team & Squad Directory")
    st.caption("Join an existing team needing your skill set or post an open role in seconds.")

    role_filter = st.selectbox("Filter by Needed Role", ["All Roles"] + ROLES)

    for idx, sq in enumerate(st.session_state.squads):
        if role_filter != "All Roles" and sq["need"] != role_filter:
            continue
        with st.container(border=True):
            s1, s2, s3 = st.columns([2.6, 1, 1.1])
            with s1:
                st.subheader(sq["name"])
                st.caption(f"{sq['challenge']} · Looking for **{sq['need']}**")
            with s2:
                st.metric("Open Spots", sq["spots"])
            with s3:
                if sq["spots"] > 0:
                    if st.button("Join Team", key=f"join_sq_{idx}", type="primary", use_container_width=True):
                        sq["spots"] = max(0, sq["spots"] - 1)
                        st.success(f"Joined {sq['name']}.")
                        st.rerun()
                else:
                    st.button("Team Full", key=f"full_sq_{idx}", disabled=True, use_container_width=True)

    st.divider()
    st.subheader("Post a Teammate Request")
    with st.form("add_squad_form", clear_on_submit=True):
        f1, f2, f3 = st.columns(3)
        sq_name = f1.text_input("Team Name", max_chars=60, placeholder="e.g., Deccan Innovators")
        sq_need = f2.selectbox("Role Needed", ROLES)
        sq_spots = f3.number_input("Open Spots", 1, 4, 2)
        sq_chal = st.selectbox("Challenge", [c["title"] for c in st.session_state.challenges])
        if st.form_submit_button("Post Listing", type="primary"):
            cleaned_sq = clean_text(sq_name, max_len=60)
            if cleaned_sq:
                st.session_state.squads.append(
                    {
                        "name": cleaned_sq,
                        "challenge": sq_chal,
                        "need": sq_need,
                        "spots": int(sq_spots),
                    }
                )
                st.success("Team listing posted.")
                st.rerun()
            else:
                st.warning("Enter a Team Name before posting.")

elif section == "📤 Submissions & Voting":
    st.title("Submissions & Community Voting")
    st.caption("Submit a project build for the current round or upvote standout entries.")

    with st.expander("Submit a Project Entry", expanded=False):
        with st.form("submit_entry", clear_on_submit=True):
            c1, c2 = st.columns(2)
            proj_name = c1.text_input("Project Title", max_chars=80, placeholder="e.g., HackSphere")
            team_name = c2.text_input("Team Name", max_chars=60, value=st.session_state.profile["squad"])
            chal_name = st.selectbox("Challenge", [c["title"] for c in st.session_state.challenges])
            round_name = st.selectbox("Stage", STAGES)
            repo_url = st.text_input(
                "Repository or Demo URL (https://)",
                max_chars=200,
                value="https://github.com/piyush-sanglikar/HackSphere",
            )
            if st.form_submit_button("Submit Entry", type="primary"):
                cleaned_proj = clean_text(proj_name, max_len=80)
                if not cleaned_proj:
                    st.warning("Please enter a Project Title.")
                elif not is_safe_http_url(repo_url):
                    st.warning("Enter a valid http or https URL for the repository or demo.")
                else:
                    new_id = f"SUB-{len(st.session_state.submissions) + 1}"
                    st.session_state.submissions.append(
                        {
                            "id": new_id,
                            "project": cleaned_proj,
                            "team": clean_text(team_name, max_len=60, fallback="Solo Builder"),
                            "challenge": chal_name,
                            "round": round_name,
                            "status": "Submitted",
                            "votes": 1,
                            "repo_url": repo_url.strip(),
                        }
                    )
                    st.session_state.voted_submissions.add(new_id)
                    st.success("Project entry submitted.")
                    st.rerun()

    for sub in st.session_state.submissions:
        has_voted = sub["id"] in st.session_state.voted_submissions
        with st.container(border=True):
            m1, m2, m3 = st.columns([3, 1.1, 1.1])
            with m1:
                st.subheader(sub["project"])
                st.caption(f"**{sub['team']}** · {sub['round']} · Status: **{sub['status']}**")
                st.write(sub["challenge"])
                if is_safe_http_url(sub.get("repo_url", "")):
                    st.markdown(f"[Repository / Demo Link]({sub['repo_url']})")
            with m2:
                st.metric("Votes", sub["votes"])
            with m3:
                label = "Voted ✓" if has_voted else "▲ Upvote"
                if st.button(
                    label,
                    key=f"up_{sub['id']}",
                    type="secondary" if has_voted else "primary",
                    use_container_width=True,
                ):
                    st.session_state.submissions, st.session_state.voted_submissions, _ = toggle_vote(
                        st.session_state.submissions,
                        st.session_state.voted_submissions,
                        sub["id"],
                    )
                    st.rerun()

elif section == "🏆 Leaderboard":
    st.title("Live Leaderboard & Insights")
    st.caption("Real-time comparison of community votes and challenge participation.")

    df_sub = pd.DataFrame(st.session_state.submissions).sort_values(by="votes", ascending=False)
    df_ch = pd.DataFrame(st.session_state.challenges)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Votes by Project")
        st.bar_chart(df_sub.set_index("project")["votes"], height=300)
    with c2:
        st.subheader("Participants by Challenge")
        st.bar_chart(df_ch.set_index("title")["registrations"], height=300)

    st.subheader("Current Standings")
    display_cols = ["project", "team", "challenge", "round", "status", "votes"]
    standings_df = df_sub[display_cols]
    st.dataframe(standings_df, use_container_width=True, hide_index=True)

    st.download_button(
        label="Download Standings CSV",
        data=standings_df.to_csv(index=False).encode("utf-8"),
        file_name="hacksphere_standings.csv",
        mime="text/csv",
    )
