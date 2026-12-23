import io

import pytest
from pypdf import PdfWriter

from navigator import ResumeError, ResumeParser


def make_pdf(pages=1, password=None):
    """Create a PDF with blank pages, like a scan without readable text."""
    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(width=300, height=300)
    if password:
        writer.encrypt(password, algorithm="RC4-128")
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


@pytest.mark.parametrize("content, message", [
    (b"", "empty"),
    (b"PK\x03\x04 a Word file", "not a PDF"),
    (b"%PDF-1.7 damaged", "damaged"),
    (make_pdf(), "No readable text"),
    (make_pdf(pages=16), "more than 15 pages"),
    (make_pdf(password="secret"), "password"),
])
def test_bad_files_give_a_clear_message(content, message):
    with pytest.raises(ResumeError, match=message):
        ResumeParser().extract_text(content)


def test_clean_text_keeps_lines():
    assert ResumeParser.clean_text("a\u00a0  b\n\n \n c\u2013d ") == "a b\n c-d"


def test_clean_text_separates_joined_letters():
    joined = "sta\ufb00 \ufb01le \ufb02ow o\ufb03ce o\ufb04ine"
    assert ResumeParser.clean_text(joined) == "staff file flow office offline"


@pytest.mark.parametrize("bullet", ["\u2022", "\x7f", "\uf0b7", "\u25cf", "\u25aa", "-", "*"])
def test_one_letter_skills_are_found_after_any_bullet(navigator, bullet):
    text = ResumeParser.clean_text(f"Skills\n{bullet} R\n{bullet} C\n{bullet} Python")
    assert set(navigator.extractor.find_skills(text)) == {"R", "C", "Python"}


def test_two_column_resume(navigator, sample):
    analysis = navigator.analyze_pdf(sample("test_resume_two_column.pdf"))
    # The text also contains "I excel at", "react quickly" and "Vitamin C".
    assert set(analysis.skills) == {
        "Python", "C++", "SQL", "Pandas", "NumPy", "Scikit-learn", "Matplotlib", "MongoDB",
        "Git", "Excel", "Power BI", "Teamwork", "Problem Solving", "Data Cleaning",
        "Data Visualization", "Communication", "Machine Learning", "NLP", "OpenCV",
        "Statistics", "OOP", "Data Structures",
    }
    top_five = list(analysis.matches["role"].head(5))
    assert top_five[0] == "Data Analyst"
    assert "Game Developer" not in top_five


@pytest.mark.parametrize("file_name, role", [
    ("sample_data_student.pdf", "Data Scientist"),
    ("sample_web_developer.pdf", "Frontend Developer"),
    ("sample_design_marketing.pdf", "Graphic Designer"),
])
def test_sample_resumes(navigator, sample, file_name, role):
    assert navigator.analyze_pdf(sample(file_name)).matches.iloc[0]["role"] == role
