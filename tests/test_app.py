"""Runs the real Streamlit page without a browser."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from navigator import ResumeError

APP = str(Path(__file__).resolve().parent.parent / "app.py")
SAMPLES = ["Data student", "Web developer", "Design graduate"]


@pytest.fixture
def app():
    return AppTest.from_file(APP, default_timeout=30).run()


def click(app, label):
    next(button for button in app.button if button.label == label).click().run()
    assert not app.exception
    return app


def test_landing_page(app):
    assert not app.exception
    assert app.title[0].value == "See where your skills can take you"
    assert [button.label for button in app.button] == SAMPLES
    assert not app.tabs


@pytest.mark.parametrize("name", SAMPLES)
def test_sample_shows_results(app, name):
    click(app, name)
    assert app.title[0].value == app.selectbox[0].value     # the best role is the headline
    assert not app.info                                     # a strong match needs no note
    assert any("guidance only" in caption.value for caption in app.caption)
    assert [tab.label for tab in app.tabs] == [
        "Skill gap", "Learning roadmap", "Compare roles", "Resume details"]


def test_sample_target_button_changes_the_role(app):
    click(app, "Web developer")
    assert app.selectbox[0].value == "Frontend Developer"
    click(app, "Set as target role")
    assert app.selectbox[0].value == "Full Stack Developer"
    assert [metric.value for metric in app.metric] == ["5 of 7", "6 weeks"]


def test_sample_can_be_replaced_by_another_resume(app):
    click(app, "Web developer")
    click(app, "Set as target role")
    click(app, "Use another resume")
    assert not app.tabs
    click(app, "Data student")
    assert app.selectbox[0].value == "Data Scientist"   # not the role chosen before


def test_every_role_can_be_selected(app):
    click(app, "Data student")
    for role in list(app.selectbox[0].options):
        app.selectbox[0].select(role).run()
        assert not app.exception, role


def test_every_field_can_be_selected(app, navigator):
    click(app, "Data student")
    for field in [*navigator.data.jobs["field"].unique(), None]:
        app.session_state["field"] = field
        app.run()
        assert not app.exception, field


def open_page_with_text(monkeypatch, result):
    """Open the app as if the sample PDF contained the given text or error."""
    def fake_extract(self, pdf_bytes):
        if isinstance(result, Exception):
            raise result
        return result

    monkeypatch.setattr("navigator.resume_parser.ResumeParser.extract_text", fake_extract)
    return click(AppTest.from_file(APP, default_timeout=30).run(), "Data student")


def test_edge_unreadable_file_shows_the_message(monkeypatch):
    app = open_page_with_text(monkeypatch, ResumeError("The file is a scan."))
    assert app.error[0].value == "The file is a scan."
    assert len(app.button) == 3          # the user can try again on the same page


def test_edge_no_skills_shows_a_warning(monkeypatch):
    app = open_page_with_text(monkeypatch, "I enjoy cooking and gardening")
    assert app.title[0].value == "No known skills found"
    assert not app.tabs


def test_edge_weak_match_is_not_called_the_best(monkeypatch):
    app = open_page_with_text(monkeypatch, "Accountant. Bookkeeping, tax returns, MS Excel")
    assert "No strong match yet" in app.info[0].value
    page = " ".join(block.value for block in app.get("html")).lower()
    assert page.count("closest match") == 2          # beside the map and on the first card
    assert "best match" not in page


def test_edge_all_skills_found(monkeypatch, navigator):
    job = navigator.data.get_job("Data Analyst")
    text = ", ".join(job["core_skills"] + job["optional_skills"])
    app = open_page_with_text(monkeypatch, text)
    assert "every skill" in app.success[0].value
