"""Finds known skills and frequent keywords in resume text."""

import re
from collections import Counter

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS


class SkillExtractor:
    """Searches the text for every skill name and alias in skills.csv.

    Each skill has a match_mode:
      normal - upper or lower case both match (python, Python, PYTHON)
      case   - the main name must be written "Excel" or "EXCEL", so that
               "I excel at sales" is not counted as the Excel program
      list   - for one-letter names such as C and R: they count only as an
               item in a list, for example "Python, R, SQL"
    """

    # A skill must not touch other word characters: "Java" is not in "JavaScript",
    # and "C" is not in "C++". A dot before it is also refused ("js" in "Node.js").
    START = r"(?<![\w.+#])"
    END = r"(?![\w+#])"

    RESUME_WORDS = {
        "university", "email", "phone", "resume", "using", "used", "january",
        "february", "march", "april", "june", "july", "august", "september",
        "october", "november", "december", "present", "year", "years", "month",
        "months", "skills", "education", "experience", "projects", "project",
        "com", "www", "http", "https", "gmail",
    }

    def __init__(self, skills_table):
        self.patterns = {
            row.skill: self._build_patterns(row.skill, row.aliases, row.match_mode)
            for row in skills_table.itertuples()
        }

    def _build_patterns(self, skill, aliases, match_mode):
        """Return the compiled search patterns of one skill."""
        patterns = []
        if match_mode == "list":
            before = r"(?:^|[,;|/:\u2022(])[ \t]*"
            after = r"(?=[ \t]*(?:$|[,;|/)\u2022]))"
            patterns.append(re.compile(before + re.escape(skill) + after, re.MULTILINE))
        elif match_mode == "case":
            names = f"(?:{self._flexible(skill)}|{self._flexible(skill.upper())})"
            patterns.append(re.compile(self.START + names + self.END))
        else:
            patterns.append(self._ignore_case(skill))

        patterns.extend(self._ignore_case(alias) for alias in aliases)
        return patterns

    def _ignore_case(self, name):
        return re.compile(self.START + self._flexible(name) + self.END, re.IGNORECASE)

    @staticmethod
    def _flexible(name):
        """Let 'machine learning' also match 'machine-learning' or a line break."""
        return r"[\s\-]+".join(re.escape(word) for word in name.split())

    def find_skills(self, text):
        """Return the skills found, in the order used by skills.csv."""
        return [
            skill for skill, patterns in self.patterns.items()
            if any(pattern.search(text) for pattern in patterns)
        ]

    def find_keywords(self, text, limit=12):
        """Return the most frequent useful words as (word, count) pairs."""
        text = re.sub(r"\S+@\S+|https?://\S+|www\.\S+", " ", text.lower())
        words = re.findall(r"[a-z][a-z+#]{2,}", text)
        useful = [word for word in words
                  if word not in ENGLISH_STOP_WORDS and word not in self.RESUME_WORDS]
        return Counter(useful).most_common(limit)
