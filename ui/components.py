"""Small pieces of HTML that the pages use. Their style is in static/style.css."""

from html import escape
from pathlib import Path

import streamlit as st

STYLE_FILE = Path(__file__).resolve().parent.parent / "static" / "style.css"


def load_style():
    st.html(f"<style>{STYLE_FILE.read_text(encoding='utf-8')}</style>")


def brand():
    st.html('<div class="brand">AI Smart Career Navigator</div>')   # logo: see style.css


def count(number, word):
    """Return '1 week' or '3 weeks'."""
    return f"{number} {word}" if number == 1 else f"{number} {word}s"


def score_dial(score, sentence):
    """The matching score as a ring, next to one sentence."""
    st.html(f"""
    <div class="score">
      <div class="dial" style="--value:{score:.0f}%"><b>{score:.0f}%</b></div>
      <p>{escape(sentence)}</p>
    </div>""")


def skill_gauge(found, total):
    """One block per core skill: filled when found, empty when missing."""
    blocks = '<i class="on"></i>' * found + "<i></i>" * (total - found)
    st.html(f'<div class="gauge" role="img" '
            f'aria-label="{found} of {total} core skills found">{blocks}</div>')


def skill_list(skills, kind, weeks=None):
    """Show skills as labels. kind is 'have', 'need' or 'extra'."""
    if not len(skills):
        st.write("None")
        return
    items = []
    for skill in skills:
        time = f"<small>{count(weeks[skill], 'week')}</small>" if weeks else ""
        items.append(f"<li>{escape(skill)}{time}</li>")
    st.html(f'<ul class="skills {kind}">{"".join(items)}</ul>')


def match_card(rank, role, field, score, core_text):
    """One career suggestion with its score bar."""
    st.html(f"""
    <div class="match">
      <span class="rank">{escape(rank)}</span>
      <span class="role">{escape(role)}</span>
      <span class="note">{escape(field)}</span>
      <span class="value">{score:.0f}%</span>
      <div class="meter"><i style="width:{score:.0f}%"></i></div>
      <span class="note">{escape(core_text)}</span>
    </div>""")


def roadmap_route(plan, goal):
    """The learning steps as stops on a route that ends at the goal."""
    stops = []
    for step in plan.itertuples():
        weeks = (f"Week {step.start_week}" if step.weeks == 1
                 else f"Weeks {step.start_week}\u2013{step.end_week}")
        stops.append(f"""
        <li class="{step.importance.lower()}">
          <span class="stop">{step.step}</span>
          <div class="skill">{escape(step.skill)}</div>
          <div class="when">{weeks} \u00b7 {step.stage} \u00b7 {step.importance} skill</div>
          <p><strong>Study:</strong> {escape(step.topics)}</p>
          <p><strong>Practise:</strong> {escape(step.practice)}</p>
        </li>""")
    stops.append(f"""
        <li class="goal">
          <span class="stop"></span>
          <div class="skill">{escape(goal)}</div>
          <div class="when">End of week {plan["end_week"].max()}</div>
        </li>""")
    st.html(f'<ol class="roadmap">{"".join(stops)}</ol>')
