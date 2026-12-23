"""Compares the skills in a resume with the skills of one job role."""

from dataclasses import dataclass


@dataclass
class SkillGap:
    """The result of the comparison for one role."""

    role: str
    matched_core: list
    missing_core: list
    matched_optional: list
    missing_optional: list


class SkillGapAnalyzer:
    """Splits a role's skills into those found and those missing."""

    def analyze(self, job, resume_skills):
        found = set(resume_skills)
        return SkillGap(
            role=job["role"],
            matched_core=[skill for skill in job["core_skills"] if skill in found],
            missing_core=[skill for skill in job["core_skills"] if skill not in found],
            matched_optional=[skill for skill in job["optional_skills"] if skill in found],
            missing_optional=[skill for skill in job["optional_skills"] if skill not in found],
        )
