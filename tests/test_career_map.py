import json

from ui import career_map
from ui.career_map import bearings, build_data


def test_every_role_has_its_own_direction(navigator):
    directions = sorted(bearings(navigator.data.jobs).values())
    gaps = [after - before for before, after in zip(directions, directions[1:])]
    assert len(directions) == 28
    assert min(gaps) > 10 and directions[-1] < 360


def test_roles_of_one_field_are_neighbours(navigator):
    fields = sorted(build_data(navigator.data.jobs)["fields"], key=lambda field: field["start"])
    for field, following in zip(fields, fields[1:]):
        assert field["end"] < following["start"]


def test_map_contains_the_scores_and_the_target(navigator):
    matches = navigator.analyze_text("HTML, CSS, JavaScript, React, Git").matches
    data = build_data(navigator.data.jobs, matches, "Data Analyst", {"Data Analyst": "0 of 6"})
    roles = {role["name"]: role for role in data["roles"]}
    best = matches.iloc[0]
    assert roles[best["role"]]["rank"] == 1 and roles[best["role"]]["score"] == best["score"]
    assert data["target"] == "Data Analyst" and roles["Data Analyst"]["detail"] == "0 of 6"
    json.dumps(data)         # the browser receives this as JSON


def test_map_without_a_resume_has_no_scores(navigator):
    assert all(role["score"] is None for role in build_data(navigator.data.jobs)["roles"])


def test_click_on_the_map_reports_the_role(navigator, monkeypatch):
    chosen, sent = [], {}
    monkeypatch.setattr(career_map, "_component", lambda: lambda **values: sent.update(values))
    monkeypatch.setattr(career_map.st, "session_state", {"map": {"chosen": "Data Analyst"}})
    career_map.show_map(build_data(navigator.data.jobs), key="map", on_choose=chosen.append)
    sent["on_chosen_change"]()        # Streamlit calls this after a click
    assert chosen == ["Data Analyst"]
