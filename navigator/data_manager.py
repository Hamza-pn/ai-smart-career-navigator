"""Loads and cleans the two CSV datasets with Pandas."""

from pathlib import Path

import pandas as pd

DATA_FOLDER = Path(__file__).resolve().parent.parent / "data"


class DataManager:
    """Gives the rest of the program clean job-role and skill tables."""

    JOB_COLUMNS = ["role", "field", "description", "core_skills", "optional_skills"]
    SKILL_COLUMNS = ["skill", "category", "aliases", "match_mode", "level",
                     "weeks", "topics", "practice"]

    def __init__(self, data_folder=DATA_FOLDER):
        self.data_folder = Path(data_folder)
        self.skills = self._load_skills()
        self.jobs = self._load_jobs()
        self._check_job_skills()

    # ---------- loading ----------

    def _load_skills(self):
        table = self._read_csv("skills.csv", self.SKILL_COLUMNS, key="skill")
        table["aliases"] = table["aliases"].apply(self._split_list)
        table["level"] = table["level"].astype(int)
        table["weeks"] = table["weeks"].astype(int)
        return table

    def _load_jobs(self):
        table = self._read_csv("job_roles.csv", self.JOB_COLUMNS, key="role")
        for column in ["core_skills", "optional_skills"]:
            table[column] = table[column].apply(self._split_list)
        return table

    def _read_csv(self, file_name, columns, key):
        """Read one CSV, trim spaces, and drop empty or repeated rows."""
        # keep_default_na=False stops Pandas from turning empty cells into NaN.
        table = pd.read_csv(self.data_folder / file_name, dtype=str,
                            keep_default_na=False)
        absent = [column for column in columns if column not in table.columns]
        if absent:
            raise ValueError(f"{file_name} is missing columns: {', '.join(absent)}")

        table = table[columns].apply(lambda column: column.str.strip())
        table = table[table[key] != ""]
        table = table[~table[key].str.lower().duplicated()]
        return table.reset_index(drop=True)

    @staticmethod
    def _split_list(text):
        """Turn 'Python | SQL' into ['Python', 'SQL']."""
        return [item.strip() for item in text.split("|") if item.strip()]

    def _check_job_skills(self):
        """Stop early if a job asks for a skill that skills.csv does not contain."""
        known = set(self.skills["skill"])
        for job in self.jobs.itertuples():
            unknown = set(job.core_skills + job.optional_skills) - known
            if unknown:
                raise ValueError(f"{job.role} uses unknown skills: {sorted(unknown)}")

    # ---------- lookups ----------

    def get_job(self, role):
        """Return the row of one job role."""
        rows = self.jobs[self.jobs["role"] == role]
        if rows.empty:
            raise ValueError(f"Unknown job role: {role}")
        return rows.iloc[0]
