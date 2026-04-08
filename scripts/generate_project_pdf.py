from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import ListFlowable, ListItem, PageBreak, Paragraph, SimpleDocTemplate, Spacer


ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
OUTPUT_FILE = DOCS_DIR / "TaskFlow_Project_Documentation.pdf"


def load_lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines()


def build_styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="TitleCenter",
            parent=styles["Title"],
            alignment=TA_CENTER,
            textColor=colors.HexColor("#0f172a"),
            fontSize=24,
            leading=30,
            spaceAfter=18,
        )
    )
    styles.add(
        ParagraphStyle(
            name="SectionHeading",
            parent=styles["Heading1"],
            fontSize=16,
            leading=20,
            textColor=colors.HexColor("#0f5f73"),
            spaceBefore=12,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="SubHeading",
            parent=styles["Heading2"],
            fontSize=12,
            leading=16,
            textColor=colors.HexColor("#92400e"),
            spaceBefore=8,
            spaceAfter=6,
        )
    )
    styles.add(
        ParagraphStyle(
            name="BodySmall",
            parent=styles["BodyText"],
            fontSize=10,
            leading=14,
            spaceAfter=6,
        )
    )
    return styles


def append_markdown_story(story: list, lines: list[str], styles) -> None:
    bullet_buffer: list[str] = []

    def flush_bullets():
        nonlocal bullet_buffer
        if not bullet_buffer:
            return
        items = [
            ListItem(Paragraph(item, styles["BodySmall"]), leftIndent=12)
            for item in bullet_buffer
        ]
        story.append(ListFlowable(items, bulletType="bullet", bulletFontSize=8, leftIndent=14))
        story.append(Spacer(1, 0.08 * inch))
        bullet_buffer = []

    for raw_line in lines:
        line = raw_line.strip()

        if not line:
            flush_bullets()
            story.append(Spacer(1, 0.08 * inch))
            continue

        if line.startswith("# "):
            flush_bullets()
            story.append(Paragraph(line[2:], styles["SectionHeading"]))
            continue

        if line.startswith("## "):
            flush_bullets()
            story.append(Paragraph(line[3:], styles["SectionHeading"]))
            continue

        if line.startswith("### "):
            flush_bullets()
            story.append(Paragraph(line[4:], styles["SubHeading"]))
            continue

        if line.startswith("- "):
            bullet_buffer.append(line[2:])
            continue

        if line.startswith("```"):
            flush_bullets()
            continue

        flush_bullets()
        story.append(Paragraph(line, styles["BodySmall"]))

    flush_bullets()


def add_page_number(canvas, _doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 9)
    canvas.setFillColor(colors.HexColor("#64748b"))
    canvas.drawRightString(560, 20, f"Page {canvas.getPageNumber()}")
    canvas.restoreState()


def build_pdf() -> None:
    styles = build_styles()
    story: list = []

    story.append(Spacer(1, 0.7 * inch))
    story.append(Paragraph("TaskFlow", styles["TitleCenter"]))
    story.append(Paragraph("Deep Project Documentation", styles["TitleCenter"]))
    story.append(
        Paragraph(
            "Responsive Flask-based task management system for a final year college project.",
            styles["BodySmall"],
        )
    )
    story.append(Spacer(1, 0.3 * inch))

    documents = [
        DOCS_DIR / "PROJECT_DOCUMENTATION.md",
        DOCS_DIR / "DEPLOYMENT_GUIDE.md",
        DOCS_DIR / "QA_REPORT.md",
    ]

    for index, document in enumerate(documents):
        append_markdown_story(story, load_lines(document), styles)
        if index < len(documents) - 1:
            story.append(PageBreak())

    pdf = SimpleDocTemplate(
        str(OUTPUT_FILE),
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=36,
        bottomMargin=36,
        title="TaskFlow Project Documentation",
        author="Codex",
    )
    pdf.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)


if __name__ == "__main__":
    build_pdf()
    print(f"Generated: {OUTPUT_FILE}")
