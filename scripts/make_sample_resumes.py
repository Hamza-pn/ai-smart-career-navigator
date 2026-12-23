"""Creates the sample resumes used in the demo. All people are invented.

Run from the project folder:  python scripts/make_sample_resumes.py
"""

from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

OUTPUT_FOLDER = Path(__file__).resolve().parent.parent / "samples"

RESUMES = {
    "sample_data_student.pdf": (
        "Sample Student One",
        {
            "Profile": ["Final-year computer science student who enjoys finding answers in data."],
            "Education": ["BS Computer Science, 2023 - 2027"],
            "Skills": ["Python, Pandas, NumPy, SQL, Microsoft Excel, Statistics, Matplotlib, Git"],
            "Projects": [
                "Student Results Report: cleaned three years of marks with Pandas and "
                "presented the trends in charts.",
                "House Price Prediction: compared two machine learning models with sklearn.",
            ],
            "Other": ["Good communication skills and teamwork in group projects."],
        },
    ),
    "sample_web_developer.pdf": (
        "Sample Student Two",
        {
            "Profile": ["Fresh graduate interested in building websites that are easy to use."],
            "Education": ["BS Software Engineering, 2022 - 2026"],
            "Skills": ["HTML5, CSS3, Bootstrap, JavaScript, React.js, GitHub, Figma"],
            "Projects": [
                "Online Book Shop: responsive shop pages in React with a shopping cart.",
                "Weather Page: showed live forecasts from a public REST API.",
            ],
            "Experience": ["Web intern, 2 months: fixed layout bugs and wrote test cases."],
        },
    ),
    "sample_design_marketing.pdf": (
        "Sample Student Three",
        {
            "Profile": ["Creative graduate who likes visual design and online campaigns."],
            "Education": ["Bachelor of Design, 2021 - 2025"],
            "Skills": ["Adobe Photoshop, Adobe Illustrator, Typography, Logo design, Canva"],
            "Experience": [
                "Volunteer designer: made posters and managed social media pages for a "
                "student society.",
                "Wrote captions and short articles as part of content creation work.",
            ],
        },
    ),
}


def make_resume(path, name, sections):
    styles = getSampleStyleSheet()
    story = [Paragraph(name, styles["Title"]),
             Paragraph("student@example.com", styles["Normal"]), Spacer(1, 12)]
    for heading, lines in sections.items():
        story.append(Paragraph(heading, styles["Heading2"]))
        story.extend(Paragraph(line, styles["Normal"]) for line in lines)
        story.append(Spacer(1, 8))
    SimpleDocTemplate(str(path), pagesize=A4, title=name).build(story)


if __name__ == "__main__":
    OUTPUT_FOLDER.mkdir(exist_ok=True)
    for file_name, (name, sections) in RESUMES.items():
        make_resume(OUTPUT_FOLDER / file_name, name, sections)
        print("Created", file_name)
