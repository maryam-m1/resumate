from io import BytesIO

from docx import Document
from docx.shared import Cm, Pt
from fpdf import FPDF

REPLACEMENTS = {"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-",
                "‑": "-", "…": "...", "•": "-", " ": " ", " ": " "}


def to_docx(content: str) -> bytes:
    document = Document()
    for section in document.sections:
        section.left_margin = section.right_margin = section.top_margin = section.bottom_margin = Cm(2.5)
    style = document.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)
    for paragraph in content.split("\n\n"):
        document.add_paragraph(paragraph.strip("\n"))
    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def to_pdf(content: str) -> bytes:
    for source, target in REPLACEMENTS.items():
        content = content.replace(source, target)
    content = content.encode("latin-1", "replace").decode("latin-1")
    pdf = FPDF(format="A4")
    pdf.set_margins(25, 25, 25)
    pdf.set_auto_page_break(True, 25)
    pdf.add_page()
    pdf.set_font("Times", size=12)
    for paragraph in content.split("\n\n"):
        pdf.multi_cell(0, 6, paragraph.strip("\n"), align="L", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)
    return bytes(pdf.output())
