import pytest


def test_scores_are_sorted_and_between_0_and_100(navigator):
    matches = navigator.analyze_text("Python SQL Excel statistics").matches
    assert len(matches) == len(navigator.data.jobs)
    assert matches["score"].is_monotonic_decreasing
    assert matches["score"].between(0, 100).all()


def test_coverage_counts_core_skills_twice(navigator):
    # Data Analyst: 6 core skills (12 points) and 4 optional skills (4 points).
    row = list(navigator.data.jobs["role"]).index("Data Analyst")
    coverage = navigator.matcher.skill_coverage(["SQL", "Tableau"])
    assert coverage[row] == pytest.approx(3 / 16)


def test_score_uses_the_documented_formula(navigator):
    best = navigator.analyze_text("Python SQL Excel statistics").matches.iloc[0]
    expected = 0.7 * best["skill_coverage"] + 0.3 * best["text_similarity"]
    assert best["score"] == pytest.approx(expected, abs=0.11)


def test_resume_with_all_skills_of_a_role_ranks_that_role_first(navigator):
    for job in navigator.data.jobs.itertuples():
        text = ", ".join(job.core_skills + job.optional_skills)
        best = navigator.analyze_text(text).matches.iloc[0]
        assert best["role"] == job.role
        assert best["skill_coverage"] == 100


def test_unrelated_text_scores_near_zero(navigator):
    analysis = navigator.analyze_text("zzz qqq")
    assert analysis.skills == [] and analysis.matches["score"].max() == 0


def test_skill_gap(navigator):
    gap = navigator.skill_gap("Data Analyst", ["SQL", "Tableau", "Java"])
    assert gap.matched_core == ["SQL"] and gap.matched_optional == ["Tableau"]
    assert "Python" in gap.missing_core and "Power BI" in gap.missing_optional


def test_unknown_role(navigator):
    with pytest.raises(ValueError, match="Unknown job role"):
        navigator.skill_gap("Astronaut", [])


def test_roadmap_order_and_weeks(navigator):
    gap = navigator.skill_gap("DevOps Engineer", ["Git"])
    plan = navigator.roadmap(gap, include_optional=True)
    assert set(plan["skill"]) == set(gap.missing_core + gap.missing_optional)
    levels = plan["stage"].map({"Foundation": 1, "Intermediate": 2, "Advanced": 3})
    assert levels.is_monotonic_increasing
    assert plan["start_week"].iloc[0] == 1
    assert (plan["start_week"].iloc[1:].values == plan["end_week"].iloc[:-1].values + 1).all()
    assert plan["end_week"].iloc[-1] == plan["weeks"].sum()


def test_roadmap_is_empty_when_nothing_is_missing(navigator):
    job = navigator.data.get_job("Data Analyst")
    gap = navigator.skill_gap("Data Analyst", job["core_skills"])
    assert navigator.roadmap(gap).empty
