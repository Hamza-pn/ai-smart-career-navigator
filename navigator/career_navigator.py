"""The main class: joins all the smaller classes into one simple interface."""

from dataclasses import dataclass

import pandas as pd

from .data_manager import DataManager
from .job_matcher import JobMatcher
from .resume_parser import ResumeParser
from .roadmap import RoadmapBuilder
from .skill_extractor import SkillExtractor
from .skill_gap import SkillGapAnalyzer


@dataclass
class ResumeAnalysis:
    """Everything learned from one resume."""

    text: str
    skills: list
    keywords: list
    matches: pd.DataFrame


class CareerNavigator:
    """Example:

        navigator = CareerNavigator()
        analysis = navigator.analyze_pdf(pdf_bytes)
        gap = navigator.skill_gap("Data Analyst", analysis.skills)
        plan = navigator.roadmap(gap)
    """

    def __init__(self, data_manager=None):
        self.data = data_manager or DataManager()
        self.parser = ResumeParser()
        self.extractor = SkillExtractor(self.data.skills)
        self.matcher = JobMatcher(self.data.jobs, self.data.skills["skill"])
        self.gap_analyzer = SkillGapAnalyzer()
        self.roadmap_builder = RoadmapBuilder(self.data.skills)

    def analyze_pdf(self, pdf_bytes):
        """Read a PDF and analyse its text."""
        return self.analyze_text(self.parser.extract_text(pdf_bytes))

    def analyze_text(self, text):
        """Find skills and keywords, then rank every job role."""
        skills = self.extractor.find_skills(text)
        return ResumeAnalysis(
            text=text,
            skills=skills,
            keywords=self.extractor.find_keywords(text),
            matches=self.matcher.rank(text, skills),
        )

    def skill_gap(self, role, resume_skills):
        """Compare the resume skills with one job role."""
        return self.gap_analyzer.analyze(self.data.get_job(role), resume_skills)

    def roadmap(self, gap, include_optional=False):
        """Build the learning plan for a skill gap."""
        return self.roadmap_builder.build(gap, include_optional)
