"""Scores every job role against a resume."""

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class JobMatcher:
    """Combines two measurements into one matching score.

    1. Skill coverage: how much of the role's skill list the resume contains.
       A core skill counts 2 points and an optional skill counts 1 point.
    2. Text similarity: the cosine similarity between the TF-IDF vector of the
       resume and the TF-IDF vector of the job role.

    score = 0.7 * skill coverage + 0.3 * text similarity
    """

    COVERAGE_WEIGHT = 0.7
    SIMILARITY_WEIGHT = 0.3
    CORE_POINTS = 2
    OPTIONAL_POINTS = 1

    def __init__(self, jobs, skill_names):
        self.jobs = jobs
        self.skill_names = list(skill_names)
        self.skill_position = {name: i for i, name in enumerate(self.skill_names)}
        self.points = self._build_points_matrix()

        # The token pattern keeps names such as "c++", "c#" and "r", which the
        # default pattern of scikit-learn throws away.
        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True,
            token_pattern=r"[a-z0-9][a-z0-9+#]*",
        )
        self.job_vectors = self.vectorizer.fit_transform(self._job_documents())

    def _build_points_matrix(self):
        """One row per job, one column per skill, each cell 0, 1 or 2 points."""
        points = np.zeros((len(self.jobs), len(self.skill_names)))
        for row, job in enumerate(self.jobs.itertuples()):
            for skill in job.optional_skills:
                points[row, self.skill_position[skill]] = self.OPTIONAL_POINTS
            for skill in job.core_skills:
                points[row, self.skill_position[skill]] = self.CORE_POINTS
        return points

    def _job_documents(self):
        """Join the text of each job into one document for TF-IDF."""
        return [
            " ".join([job.role, job.description, *job.core_skills, *job.optional_skills])
            for job in self.jobs.itertuples()
        ]

    def skill_coverage(self, resume_skills):
        """Return a value from 0 to 1 for every job."""
        has_skill = np.zeros(len(self.skill_names))
        for skill in resume_skills:
            has_skill[self.skill_position[skill]] = 1
        return (self.points @ has_skill) / self.points.sum(axis=1)

    def text_similarity(self, resume_text, resume_skills):
        """Return a value from 0 to 1 for every job."""
        # The standard skill names are added so that "sklearn" in a resume can
        # still match "Scikit-learn" in a job role.
        document = resume_text + " " + " ".join(resume_skills)
        resume_vector = self.vectorizer.transform([document])
        return cosine_similarity(resume_vector, self.job_vectors)[0]

    def rank(self, resume_text, resume_skills):
        """Return the job table with scores (0-100), best match first."""
        coverage = self.skill_coverage(resume_skills)
        similarity = self.text_similarity(resume_text, resume_skills)
        score = self.COVERAGE_WEIGHT * coverage + self.SIMILARITY_WEIGHT * similarity

        results = self.jobs[["role", "field", "description"]].copy()
        results["score"] = np.round(score * 100, 1)
        results["skill_coverage"] = np.round(coverage * 100, 1)
        results["text_similarity"] = np.round(similarity * 100, 1)
        results = results.sort_values(["score", "role"], ascending=[False, True])
        return results.reset_index(drop=True)
