import pytest


@pytest.mark.parametrize("text, expected", [
    ("PYTHON and pandas", {"Python", "Pandas"}),
    ("sklearn; machine-learning", {"Scikit-learn", "Machine Learning"}),
    ("machine\nlearning", {"Machine Learning"}),
    ("JavaScript", {"JavaScript"}),                 # not Java
    ("Node.js", {"Node.js"}),                       # not JavaScript
    ("C++, C#", {"C++", "C#"}),                     # not C
    ("C/C++", {"C", "C++"}),
    ("Python, R, SQL", {"Python", "R", "SQL"}),
    ("Vitamin C research at R block", set()),
    ("I excel at sales and react quickly", set()),
    ("Excel, REACT", {"Excel", "React"}),
    ("ASP.NET developer", {".NET"}),
    ("MySQL and GitHub.", {"SQL", "Git"}),
    ("digital legitimate gitar", set()),            # "git" inside other words
    ("", set()),
])
def test_find_skills(navigator, text, expected):
    assert set(navigator.extractor.find_skills(text)) == expected


def test_keywords_ignore_emails_links_and_common_words(navigator):
    text = "the robot and the robot, ali@robotmail.com https://robots.example/page"
    assert navigator.extractor.find_keywords(text) == [("robot", 2)]
