"""Reads the text of a PDF resume."""

import io
import re

from pypdf import PdfReader


class ResumeError(Exception):
    """A problem with the uploaded file that the user can understand and fix."""


class ResumeParser:
    """Extracts plain text from PDF bytes. Nothing is saved to disk."""

    MIN_LETTERS = 50   # fewer letters than this means there is no usable text
    MAX_PAGES = 15     # a resume is short; this keeps huge files from being slow

    # A bullet symbol at the start of a line. \uf0b7 and \uf0a7 come from Word.
    BULLETS = r"^ ?[\x7f\uf0b7\uf0a7\u25cf\u25cb\u25a0\u25aa\u25e6\u2023\u00b7*-] "

    # Some fonts join letters into one symbol, for example the "ff" in "offline".
    JOINED_LETTERS = str.maketrans({
        "\ufb00": "ff", "\ufb01": "fi", "\ufb02": "fl", "\ufb03": "ffi", "\ufb04": "ffl",
    })

    def extract_text(self, pdf_bytes):
        if not pdf_bytes:
            raise ResumeError("This file is empty. Please choose another PDF.")
        # A PDF starts with the characters %PDF, whatever its file name says.
        if b"%PDF" not in pdf_bytes[:1024]:
            raise ResumeError("This is not a PDF file. Please save your resume as a PDF.")

        text = self.clean_text(self._read_pages(pdf_bytes))

        letters = sum(character.isalpha() for character in text)
        if letters < self.MIN_LETTERS:
            raise ResumeError(
                "No readable text was found. The PDF may be a scan or a photo. "
                "Please export your resume as a PDF from Word or Google Docs."
            )
        return text

    def _read_pages(self, pdf_bytes):
        try:
            reader = PdfReader(io.BytesIO(pdf_bytes))
            # Some PDFs are encrypted but open with an empty password.
            if reader.is_encrypted and not reader.decrypt(""):
                raise ResumeError("This PDF has a password. Please upload an unlocked copy.")
            if len(reader.pages) > self.MAX_PAGES:
                raise ResumeError(
                    f"This PDF has more than {self.MAX_PAGES} pages. "
                    "Please upload only your resume."
                )
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except ResumeError:
            raise
        except Exception as error:   # pypdf raises many types for damaged files
            raise ResumeError("This PDF is damaged and could not be read.") from error

    @staticmethod
    def clean_text(text):
        """Repair common PDF problems but keep the line breaks."""
        text = text.replace("\u00a0", " ").translate(ResumeParser.JOINED_LETTERS)
        text = re.sub(r"[\u2010-\u2015]", "-", text)      # all dash types become "-"
        text = re.sub(r"[ \t]+", " ", text)
        # PDFs store bullets as many different symbols. Make them all the same.
        text = re.sub(ResumeParser.BULLETS, "\u2022 ", text, flags=re.MULTILINE)
        text = re.sub(r"\n\s*\n+", "\n", text)
        return text.strip()
