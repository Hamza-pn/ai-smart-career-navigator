"""The first page: explains the app and asks for a resume."""

from pathlib import Path

import streamlit as st

from navigator import ResumeError

from .career_map import build_data, show_map
from .components import brand

SAMPLE_FOLDER = Path(__file__).resolve().parent.parent / "samples"
SAMPLES = {
    "Data student": "sample_data_student.pdf",
    "Web developer": "sample_web_developer.pdf",
    "Design graduate": "sample_design_marketing.pdf",
}


def choose_resume():
    """Show the upload box and sample buttons. Returns (name, bytes) or None."""
    upload = st.file_uploader("Upload your resume (PDF)", type=["pdf"])
    chosen = (upload.name, upload.getvalue()) if upload else None

    st.markdown("**No resume ready?** Try a sample:")
    with st.container(horizontal=True, gap="small"):
        for label, file_name in SAMPLES.items():
            if st.button(label):
                chosen = (f"Sample: {label}", (SAMPLE_FOLDER / file_name).read_bytes())
    return chosen


def start_results(name, analysis):
    """Remember the analysis and start with the best match as the target role."""
    st.session_state.analysis = analysis
    st.session_state.resume_name = name
    st.session_state.target_role = analysis.matches["role"].iloc[0]


def show(navigator):
    brand()
    jobs = navigator.data.jobs
    with st.container(key="hero"):
        intro, chart = st.columns([1, 1.2], gap="large", vertical_alignment="center")

    with intro:
        st.title("See where your skills can take you", anchor=False)
        st.html('<p class="lead">Upload your resume and find your place on the map. '
                "See which careers are close, which skills are missing, and what to "
                "learn first.</p>")
        with st.container(border=True, key="card_upload"):
            chosen = choose_resume()
            if chosen:
                name, pdf_bytes = chosen
                try:
                    analysis = navigator.analyze_pdf(pdf_bytes)
                except ResumeError as error:
                    st.error(str(error), icon=":material/error:")
                else:
                    start_results(name, analysis)
                    st.rerun()      # draw the page again, now with the results
            st.caption("Your resume is read in memory. This app does not save it.")

    with chart:
        show_map(build_data(jobs), key="map_start")

    st.html(f"""
    <ol class="route">
      <li><strong>Read</strong>
        <span>The app reads your PDF and finds your skills and keywords.</span></li>
      <li><strong>Compare</strong>
        <span>Your resume is scored against {len(jobs)} roles in
        {jobs["field"].nunique()} career fields.</span></li>
      <li><strong>Learn</strong>
        <span>You get the missing skills and a week-by-week plan.</span></li>
    </ol>""")
    st.caption("Results are guidance only. They do not guarantee employment.")
