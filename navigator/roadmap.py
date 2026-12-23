"""Turns missing skills into an ordered learning plan."""

import numpy as np
import pandas as pd


class RoadmapBuilder:
    """Orders missing skills from foundation to advanced and adds week numbers."""

    LEVEL_NAMES = {1: "Foundation", 2: "Intermediate", 3: "Advanced"}

    def __init__(self, skills_table):
        self.skills = skills_table

    def build(self, gap, include_optional=False):
        """Return one row per skill to learn, in the suggested order."""
        importance = {skill: "Core" for skill in gap.missing_core}
        if include_optional:
            importance.update({skill: "Optional" for skill in gap.missing_optional})

        plan = self.skills[self.skills["skill"].isin(list(importance))].copy()
        plan["importance"] = plan["skill"].map(importance)

        # Easier skills come first. Inside a level, "Core" sorts before "Optional".
        plan = plan.sort_values(["level", "importance", "weeks", "skill"])
        plan["stage"] = plan["level"].map(self.LEVEL_NAMES)

        # Skills are studied one after another, so a running total gives the weeks.
        plan["end_week"] = np.cumsum(plan["weeks"].to_numpy(dtype=int))
        plan["start_week"] = plan["end_week"] - plan["weeks"] + 1
        plan.insert(0, "step", np.arange(1, len(plan) + 1))

        columns = ["step", "skill", "stage", "importance", "start_week", "end_week",
                   "weeks", "topics", "practice"]
        return pd.DataFrame(plan[columns]).reset_index(drop=True)
