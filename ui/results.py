"""The results page: career map, skill gap, roadmap, comparison and resume details."""

import streamlit as st

from navigator.charts import match_chart, roadmap_chart

from .career_map import build_data, show_map
from .components import (
    brand, count, match_card, roadmap_route, score_dial, skill_gauge, skill_list,
)

ALL_FIELDS = "All fields"
RANKS = ["Best match", "Second match", "Third match"]
STRONG_SCORE = 50    # a strong match lies inside the 50% ring of the map
# Stops characters in a file name from being read as Markdown formatting.
PLAIN = str.maketrans({character: "\\" + character for character in "\\`*_{}[]()#+-.!|~$:<>"})


# ---------- actions: Streamlit runs these before it draws the page again ----------

def start_again():
    """Forget the current resume and go back to the first page."""
    for key in ["analysis", "resume_name", "target_role"]:
        st.session_state.pop(key, None)


def set_target(role):
    st.session_state.target_role = role


# ---------- top of the page ----------

def show_header():
    with st.container(horizontal=True, horizontal_alignment="distribute",
                      vertical_alignment="center"):
        brand()
        st.button("Use another resume", icon=":material/upload_file:", on_click=start_again)


def core_text(gap):
    total = len(gap.matched_core) + len(gap.missing_core)
    return f"{len(gap.matched_core)} of {total} core skills"


def is_strong(score):
    return round(score) >= STRONG_SCORE     # rounded, like the scores on the page


def show_weak_match_note(matches):
    """Explain a low result, so that nobody reads it as career advice."""
    closest = matches.iloc[0]
    if not is_strong(closest["score"]):
        st.info(
            f"**No strong match yet.** The closest role is {closest['role']}, with a score of "
            f"{closest['score']:.0f}%. This app knows only {len(matches)} roles, so your career "
            "may not be one of them. If it is, write your skills in your resume by name, then "
            "upload it again.",
            icon=":material/info:",
        )


def show_course(navigator, analysis):
    """The map next to the target role. Returns the skill gap of that role."""
    matches = analysis.matches
    chart, panel = st.columns([1.35, 1], gap="large", vertical_alignment="center")

    with chart:
        details = {role: core_text(navigator.skill_gap(role, analysis.skills))
                   for role in matches["role"]}
        show_map(
            build_data(navigator.data.jobs, matches, st.session_state.target_role, details),
            key="map_results", on_choose=set_target,
        )
        st.caption("Closer to the centre means a better match. "
                   "Choose any dot to make it your target role.")

    with panel:
        role = st.session_state.target_role
        match = matches.set_index("role").loc[role]
        gap = navigator.skill_gap(role, analysis.skills)
        weeks = int(navigator.roadmap(gap)["weeks"].sum())
        label = "Your target role"
        if role == matches["role"].iloc[0]:
            label = "Your best match" if is_strong(match["score"]) else "Your closest match"

        st.html(f'<p class="eyebrow">{label}</p>')
        st.title(role, anchor=False)
        score_dial(match["score"], match["description"])
        found, time = st.columns(2)
        found.metric("Core skills found", core_text(gap).replace(" core skills", ""))
        time.metric("Time to close the gap", count(weeks, "week") if weeks else "No gap",
                    help="A rough estimate of the time to learn the missing core skills.")
        st.selectbox("Change target role", matches["role"], key="target_role",
                     help="Roles are listed from the best to the weakest match.")
        st.caption(f"Resume: {st.session_state.resume_name.translate(PLAIN)}")
        st.caption(":material/info: These results are guidance only. "
                   "They do not guarantee employment.")
    return gap


# ---------- tabs ----------

def show_matches(navigator, analysis):
    fields = [ALL_FIELDS] + sorted(navigator.data.jobs["field"].unique())
    field = st.pills("Career field", fields, default=ALL_FIELDS, key="field")

    matches = analysis.matches
    if field and field != ALL_FIELDS:
        matches = matches[matches["field"] == field]

    for column, rank, match in zip(st.columns(3), RANKS, matches.head(3).itertuples()):
        with column.container(border=True, key=f"card_match_{rank.split()[0].lower()}"):
            gap = navigator.skill_gap(match.role, analysis.skills)
            label = rank
            if rank == "Best match" and not is_strong(match.score):
                label = "Closest match"
            match_card(label, match.role, match.field, match.score, core_text(gap) + " found")
            is_target = match.role == st.session_state.target_role
            st.button(
                "Your target role" if is_target else "Set as target role",
                key=f"set_{rank}", on_click=set_target, args=[match.role],
                disabled=is_target, width="stretch",
                icon=":material/check:" if is_target else None,
            )

    chart, explanation = st.columns([1.7, 1], gap="large")
    with chart:
        st.subheader("Compare more roles", anchor=False)
        count = st.slider("Number of roles", 3, 10, 6)
        shown = matches.head(count)
        st.pyplot(match_chart(shown, st.session_state.target_role))
    with explanation:
        st.subheader("How the score works", anchor=False)
        st.markdown(
            "**70% skill coverage.** The share of the role's skills found in your resume. "
            "Core skills count twice as much as optional skills.\n\n"
            "**30% text similarity.** How close the words of your resume are to the job "
            "role, using TF-IDF and cosine similarity. This number is normally low, even "
            "for a good resume.\n\n"
            "Use the score to compare roles. It is not your chance of being hired."
        )

    with st.expander("See the numbers as a table"):
        percent = {name: st.column_config.NumberColumn(title, format="%.1f%%") for name, title
                   in [("score", "Score"), ("skill_coverage", "Skill coverage"),
                       ("text_similarity", "Text similarity")]}
        st.dataframe(
            shown[["role", "score", "skill_coverage", "text_similarity", "field"]],
            hide_index=True, width="stretch",
            column_config={"role": "Role", "field": "Field", **percent},
        )


def show_gap(navigator, gap):
    skills = navigator.data.skills
    weeks = dict(zip(skills["skill"], skills["weeks"]))

    st.header(f"You have {core_text(gap)}", anchor=False)
    skill_gauge(len(gap.matched_core), len(gap.matched_core) + len(gap.missing_core))

    have, need = st.columns(2, gap="large")
    with have:
        st.subheader("Skills you have", anchor=False)
        st.markdown("**Core**")
        skill_list(gap.matched_core, "have")
        st.markdown("**Optional**")
        skill_list(gap.matched_optional, "have")
    with need:
        st.subheader("Skills to add", anchor=False)
        st.markdown("**Core: learn these first**")
        skill_list(gap.missing_core, "need", weeks)
        st.markdown("**Optional: useful extras**")
        skill_list(gap.missing_optional, "extra", weeks)
    st.caption("Do you already have one of the skills to add? "
               "Write it in your resume by name, then upload the resume again.")


def show_roadmap(navigator, gap):
    # When no core skill is missing, optional skills are the useful next step.
    include_optional = st.toggle(
        "Include optional skills", value=not gap.missing_core, key=f"optional_{gap.role}"
    )
    plan = navigator.roadmap(gap, include_optional)
    if plan.empty:
        if gap.missing_optional:
            st.success("You have every core skill. Switch on the optional skills to keep "
                       "learning.", icon=":material/check_circle:")
        else:
            st.success("Your resume shows every skill listed for this role.",
                       icon=":material/check_circle:")
        return

    weeks = count(int(plan["end_week"].max()), "week")
    goal = f"Every {'listed' if include_optional else 'core'} skill for {gap.role}"
    st.header(f"{count(len(plan), 'skill')} in about {weeks}", anchor=False)

    route, timeline = st.columns([1.25, 1], gap="large")
    with route:
        roadmap_route(plan, goal)
    with timeline:
        if len(plan) > 1:            # a timeline with one bar shows nothing new
            with st.container(key="timeline"):
                st.pyplot(roadmap_chart(plan))
        st.write("Study one skill at a time, for a few hours each week. "
                 "The weeks are a rough estimate for a beginner.")
        st.download_button(
            "Download roadmap (CSV)", plan.to_csv(index=False).encode("utf-8-sig"),
            file_name="learning_roadmap.csv", mime="text/csv",
            type="primary", icon=":material/download:",
        )


def show_resume_details(navigator, analysis):
    left, right = st.columns([1.7, 1], gap="large")
    with left:
        st.subheader(f"{len(analysis.skills)} skills found", anchor=False)
        skills = navigator.data.skills
        found = skills[skills["skill"].isin(analysis.skills)]
        for category, group in found.groupby("category", sort=False):
            st.markdown(f"**{category}**")
            skill_list(group["skill"], "have")
    with right:
        st.subheader("Frequent keywords", anchor=False)
        st.write(", ".join(f"{word} ({count})" for word, count in analysis.keywords) or "None")
    with st.expander("Text read from the PDF"):
        st.text(analysis.text)


# ---------- page ----------

def show(navigator, analysis):
    show_header()

    if not analysis.skills:
        st.title("No known skills found", anchor=False)
        st.warning(
            "Roles cannot be compared without skills. Add a Skills section to your resume that "
            "names your tools, for example Python, Excel or Photoshop.",
            icon=":material/warning:",
        )
        show_resume_details(navigator, analysis)
        return

    show_weak_match_note(analysis.matches)
    gap = show_course(navigator, analysis)
    tabs = st.tabs(["Skill gap", "Learning roadmap", "Compare roles", "Resume details"])
    with tabs[0]:
        show_gap(navigator, gap)
    with tabs[1]:
        show_roadmap(navigator, gap)
    with tabs[2]:
        show_matches(navigator, analysis)
    with tabs[3]:
        show_resume_details(navigator, analysis)
