"""The interactive career map: prepares its data and sends it to the browser.

The drawing is done by career_map.js. Python decides where every role belongs:
  bearing - the direction of a role. Roles of the same field are neighbours.
  score   - the distance from the centre. A better match is closer.
"""

from pathlib import Path

import numpy as np
import streamlit as st

FOLDER = Path(__file__).resolve().parent
NAMED_ROLES = 5      # the best matches always show their names


def _component():
    """Tell Streamlit about the map. Doing this again with the same files changes nothing."""
    return st.components.v2.component(
        "career_map",
        html='<div class="map"></div>',
        css=(FOLDER / "career_map.css").read_text(encoding="utf-8"),
        js=(FOLDER / "career_map.js").read_text(encoding="utf-8"),
    )


def bearings(jobs):
    """Give every role a fixed direction, with a gap between two fields."""
    ordered = jobs.sort_values("field", kind="stable")
    field_number = ordered["field"].ne(ordered["field"].shift()).cumsum().to_numpy() - 1
    slots = np.arange(len(ordered)) + field_number
    degrees = slots * 360 / (len(ordered) + field_number[-1] + 1)
    return dict(zip(ordered["role"], degrees.round(2).tolist()))


def build_data(jobs, matches=None, target=None, details=None):
    """Collect what the browser needs. Without matches, the map has no scores."""
    direction = bearings(jobs)
    ranking = matches["role"].tolist() if matches is not None else []
    scores = dict(zip(matches["role"], matches["score"].tolist())) if ranking else {}
    roles = [
        {
            "name": job.role,
            "field": job.field,
            "bearing": direction[job.role],
            "score": scores.get(job.role),
            "rank": ranking.index(job.role) + 1 if ranking else None,
            "detail": (details or {}).get(job.role, ""),
        }
        for job in jobs.itertuples()
    ]
    fields = [
        {
            "name": field,
            "start": min(direction[role] for role in group["role"]),
            "end": max(direction[role] for role in group["role"]),
        }
        for field, group in jobs.groupby("field")
    ]
    return {"roles": roles, "fields": fields, "target": target, "named": NAMED_ROLES}


def show_map(data, key, on_choose=None):
    """Draw the map. on_choose(role) runs when the user clicks a role."""
    def clicked():
        role = st.session_state[key].get("chosen")
        if role and on_choose:
            on_choose(role)

    _component()(data=data, key=key, on_chosen_change=clicked)
