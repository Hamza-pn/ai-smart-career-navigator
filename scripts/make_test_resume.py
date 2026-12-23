"""Creates a harder, realistic test resume with two columns. The person is invented.

Run from the project folder:  python scripts/make_test_resume.py
"""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import BaseDocTemplate, Frame, FrameBreak, PageTemplate, Paragraph

OUTPUT_FILE = Path(__file__).resolve().parent.parent / "samples" / "test_resume_two_column.pdf"
WIDTH, HEIGHT = A4
SIDEBAR = 185
NAVY = colors.HexColor("#1b365d")

BODY = ParagraphStyle("body", fontName="Helvetica", fontSize=9.5, leading=13.5, spaceAfter=3)
BULLET = ParagraphStyle("bullet", parent=BODY, leftIndent=10, bulletIndent=0)
JOB = ParagraphStyle("job", parent=BODY, fontName="Helvetica-Bold", spaceBefore=5)
HEADING = ParagraphStyle("heading", parent=BODY, fontName="Helvetica-Bold", fontSize=11.5,
                         textColor=NAVY, spaceBefore=11, spaceAfter=4)
NAME = ParagraphStyle("name", parent=HEADING, fontSize=21, leading=25, spaceBefore=0)

LEFT = [
    (HEADING, "CONTACT"),
    (BODY, "Haripur, Pakistan"), (BODY, "sana.example@example.com"), (BODY, "0300 0000000"),
    (HEADING, "TECHNICAL SKILLS"),
    (BODY, "<b>Languages:</b> Python, C++, SQL"),
    (BODY, "<b>Libraries:</b> pandas, numpy, scikit-learn, seaborn"),
    (BODY, "<b>Databases:</b> MySQL, MongoDB"),
    (BODY, "<b>Tools:</b> Jupyter Notebook, VS Code, GitHub, MS Excel, Power BI"),
    (HEADING, "SOFT SKILLS"),
    (BULLET, "Team player"), (BULLET, "Problem-solving"), (BULLET, "Time management"),
    (HEADING, "LANGUAGES"), (BODY, "Urdu (native), English (fluent)"),
    (HEADING, "INTERESTS"), (BODY, "Cricket, hiking, photography"),
]

RIGHT = [
    (NAME, "Sana Example"),
    (BODY, "Junior Data Analyst | BS Artificial Intelligence graduate"),
    (HEADING, "PROFILE"),
    (BODY, "Motivated graduate who enjoys turning messy data into clear answers. I excel at "
           "working under pressure, react quickly to change and go the extra mile."),
    (HEADING, "EXPERIENCE"),
    (JOB, "Data Intern, Example Retail Company (June 2025 - August 2025)"),
    (BULLET, "Performed data cleaning on 12,000 sales records and removed duplicate entries."),
    (BULLET, "Built interactive dashboards that helped managers follow weekly sales."),
    (BULLET, "Wrote queries with joins and window functions to answer business questions."),
    (JOB, "Student Ambassador, University Society (2023 - 2025)"),
    (BULLET, "Improved my public speaking by presenting at four student events."),
    (HEADING, "PROJECTS"),
    (JOB, "Customer Churn Prediction"),
    (BULLET, "Trained classification models using supervised learning and reached 84% accuracy."),
    (JOB, "Urdu News Classifier"),
    (BULLET, "Used natural language processing and TF-IDF to sort news into five topics."),
    (JOB, "Smart Attendance System"),
    (BULLET, "Detected faces from a webcam with OpenCV and saved the results to a database."),
    (HEADING, "EDUCATION"),
    (JOB, "BS Artificial Intelligence, Example University (2021 - 2025)"),
    (BODY, "CGPA 3.4 / 4.0. Courses: probability, databases, object-oriented programming, "
           "data structures and algorithms."),
    (HEADING, "CERTIFICATES"),
    (BODY, "Introduction to Statistics, online course, 2024. Vitamin C awareness volunteer, 2023."),
]


def paint_sidebar(canvas, document):
    canvas.setFillColor(colors.HexColor("#edf2f8"))
    canvas.rect(0, 0, SIDEBAR, HEIGHT, stroke=0, fill=1)


def paragraphs(items):
    return [Paragraph(text, style, bulletText="\u2022" if style is BULLET else None)
            for style, text in items]


if __name__ == "__main__":
    frames = [Frame(12, 20, SIDEBAR - 22, HEIGHT - 50),
              Frame(SIDEBAR + 12, 20, WIDTH - SIDEBAR - 34, HEIGHT - 50)]
    document = BaseDocTemplate(str(OUTPUT_FILE), pagesize=A4, title="Test resume")
    document.addPageTemplates(PageTemplate(frames=frames, onPage=paint_sidebar))
    document.build(paragraphs(LEFT) + [FrameBreak()] + paragraphs(RIGHT))
    print("Created", OUTPUT_FILE.name)
