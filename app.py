"""Streamlit dashboard. Start it with:  streamlit run app.py"""

import streamlit as st

from navigator import CareerNavigator
from ui import landing, results
from ui.components import load_style

st.set_page_config(page_title="AI Smart Career Navigator", page_icon=":material/explore:",
                   layout="wide")


@st.cache_resource(show_spinner="Loading job roles...")
def load_navigator():
    """Load the datasets and fit TF-IDF once, not on every click."""
    return CareerNavigator()


def main():
    load_style()
    navigator = load_navigator()
    # session_state keeps the results while the user clicks around the page.
    if "analysis" in st.session_state:
        results.show(navigator, st.session_state.analysis)
    else:
        landing.show(navigator)


main()
