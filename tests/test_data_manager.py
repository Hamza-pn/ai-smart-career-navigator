import pytest

from navigator.data_manager import DataManager

SKILLS = ("skill,category,aliases,match_mode,level,weeks,topics,practice\n"
          " Python ,Code,py | python3,normal,1,4,Basics,Project\n"
          "python,Code,,normal,1,4,Repeated row,Project\n"
          ",Code,,normal,1,1,Empty name,Project\n")
JOBS = "role,field,description,core_skills,optional_skills\nCoder,IT,Writes code,{},\n"


def make_data(folder, core="Python"):
    (folder / "skills.csv").write_text(SKILLS, encoding="utf-8")
    (folder / "job_roles.csv").write_text(JOBS.format(core), encoding="utf-8")
    return DataManager(folder)


def test_cleaning_removes_spaces_duplicates_and_empty_rows(tmp_path):
    data = make_data(tmp_path)
    assert list(data.skills["skill"]) == ["Python"]
    assert data.skills.iloc[0]["aliases"] == ["py", "python3"]
    assert data.jobs.iloc[0]["optional_skills"] == []


def test_unknown_skill_in_a_job_is_reported(tmp_path):
    with pytest.raises(ValueError, match="unknown skills"):
        make_data(tmp_path, core="Pyton")


def test_missing_column_is_reported(tmp_path):
    (tmp_path / "skills.csv").write_text("skill\nPython\n", encoding="utf-8")
    with pytest.raises(ValueError, match="missing columns"):
        DataManager(tmp_path)


def test_real_datasets(navigator):
    skills, jobs = navigator.data.skills, navigator.data.jobs
    assert len(jobs) == 28
    assert skills["level"].isin([1, 2, 3]).all() and (skills["weeks"] > 0).all()
    assert skills["match_mode"].isin(["normal", "case", "list"]).all()
    assert (skills[["topics", "practice"]] != "").all().all()
    for job in jobs.itertuples():
        combined = job.core_skills + job.optional_skills
        assert job.core_skills and len(combined) == len(set(combined)), job.role


def test_every_skill_is_found_by_its_name_and_aliases(navigator):
    for row in navigator.data.skills.itertuples():
        for name in [row.skill, *row.aliases]:
            assert row.skill in navigator.extractor.find_skills(f"Skills: {name}, x"), name
