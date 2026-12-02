"""Build printable A4 PDFs from the FYDP markdown documents.

Run from the repository root:

    .venv\\Scripts\\python.exe docs\\fydp\\build_pdfs.py
"""

from __future__ import annotations

import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    CondPageBreak,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent
PAGE_W, PAGE_H = A4
LEFT = 0.75 * inch
RIGHT = 0.75 * inch
CONTENT_W = PAGE_W - LEFT - RIGHT

DOCS = [
    ("Project_Allocation_Form.md", "Project_Allocation_Form.pdf", "Allocation Form"),
    ("FYDP-I_SRS.md", "FYDP-I_SRS.pdf", "FYDP-I SRS"),
    ("Progress_Report.md", "Progress_Report.pdf", "Progress Report"),
    ("FYDP-II_Final_Report.md", "FYDP-II_Final_Report.pdf", "FYDP-II Report"),
]


def clean(text: str) -> str:
    return (
        text.replace("\u2014", " - ")
        .replace("\u2013", "-")
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2022", "-")
        .replace("\u00a0", " ")
    )


def xml_escape(text: str) -> str:
    return (
        clean(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def inline(text: str) -> str:
    text = xml_escape(text.strip())
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`([^`]+)`", r"<font face='Courier' size='9'>\1</font>", text)
    return text


def styles():
    return {
        "cover_uni": ParagraphStyle(
            "cover_uni",
            fontName="Times-Bold",
            fontSize=16,
            leading=20,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#1a365d"),
            spaceAfter=4,
        ),
        "cover_sub": ParagraphStyle(
            "cover_sub",
            fontName="Times-Roman",
            fontSize=12,
            leading=16,
            alignment=TA_CENTER,
            spaceAfter=3,
        ),
        "cover_title": ParagraphStyle(
            "cover_title",
            fontName="Times-Bold",
            fontSize=18,
            leading=22,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#1a365d"),
            spaceBefore=10,
            spaceAfter=8,
        ),
        "h1": ParagraphStyle(
            "h1",
            fontName="Times-Bold",
            fontSize=14,
            leading=18,
            textColor=colors.HexColor("#1a365d"),
            spaceBefore=12,
            spaceAfter=8,
        ),
        "h2": ParagraphStyle(
            "h2",
            fontName="Times-Bold",
            fontSize=12,
            leading=16,
            textColor=colors.HexColor("#1a365d"),
            spaceBefore=10,
            spaceAfter=4,
        ),
        "h3": ParagraphStyle(
            "h3",
            fontName="Times-Bold",
            fontSize=11,
            leading=14,
            spaceBefore=8,
            spaceAfter=3,
        ),
        "body": ParagraphStyle(
            "body",
            fontName="Times-Roman",
            fontSize=11,
            leading=15,
            alignment=TA_JUSTIFY,
            spaceAfter=6,
        ),
        "cell": ParagraphStyle(
            "cell",
            fontName="Times-Roman",
            fontSize=9,
            leading=12,
            alignment=TA_LEFT,
        ),
        "cell_h": ParagraphStyle(
            "cell_h",
            fontName="Times-Bold",
            fontSize=9,
            leading=12,
            textColor=colors.white,
            alignment=TA_LEFT,
        ),
        "quote": ParagraphStyle(
            "quote",
            fontName="Times-Italic",
            fontSize=10,
            leading=13,
            textColor=colors.HexColor("#333333"),
            leftIndent=12,
            rightIndent=8,
            spaceBefore=4,
            spaceAfter=8,
        ),
        "code": ParagraphStyle(
            "code",
            fontName="Courier",
            fontSize=8,
            leading=10,
            leftIndent=6,
            rightIndent=4,
        ),
        "bullet": ParagraphStyle(
            "bullet",
            fontName="Times-Roman",
            fontSize=11,
            leading=14,
            leftIndent=12,
            bulletIndent=0,
            spaceAfter=2,
        ),
    }


def is_table_sep(cells: list[str]) -> bool:
    if not cells:
        return False
    return all(re.fullmatch(r":?-{3,}:?", c.replace(" ", "")) for c in cells)


def split_row(line: str) -> list[str]:
    parts = [p.strip() for p in line.strip().strip("|").split("|")]
    return parts


def make_table(rows: list[list[str]], st):
    header, body = rows[0], rows[1:]
    data = [[Paragraph(inline(c), st["cell_h"]) for c in header]]
    for row in body:
        while len(row) < len(header):
            row.append("")
        data.append([Paragraph(inline(c), st["cell"]) for c in row[: len(header)]])
    col_w = CONTENT_W / max(len(header), 1)
    table = Table(data, colWidths=[col_w] * len(header), repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a365d")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f7fafc")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f7fb")]),
                ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#cbd5e0")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    return table


def parse(md: str, st):
    story = []
    lines = clean(md).splitlines()
    i = 0
    first_h1 = True
    while i < len(lines):
        line = lines[i]
        if line.strip() == ":::cover":
            i += 1
            block = []
            while i < len(lines) and lines[i].strip() != ":::":
                block.append(lines[i])
                i += 1
            i += 1
            story.append(Spacer(1, 0.55 * inch))
            for raw in block:
                text = raw.strip()
                if not text:
                    story.append(Spacer(1, 8))
                    continue
                if text.startswith("# "):
                    story.append(Paragraph(inline(text[2:]), st["cover_title"]))
                elif text.startswith("## "):
                    story.append(Paragraph(inline(text[3:]), st["cover_uni"]))
                else:
                    story.append(Paragraph(inline(text), st["cover_sub"]))
            story.append(PageBreak())
            continue

        if not line.strip():
            i += 1
            continue

        if line.startswith("```"):
            i += 1
            buf = []
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            story.append(Spacer(1, 4))
            story.append(Preformatted("\n".join(buf), st["code"]))
            story.append(Spacer(1, 6))
            continue

        if line.startswith("|"):
            raw_rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = split_row(lines[i])
                if not is_table_sep(cells):
                    raw_rows.append(cells)
                i += 1
            if raw_rows:
                story.append(Spacer(1, 4))
                story.append(make_table(raw_rows, st))
                story.append(Spacer(1, 8))
            continue

        if line.startswith("# "):
            if not first_h1:
                story.append(CondPageBreak(1.4 * inch))
            first_h1 = False
            story.append(Paragraph(inline(line[2:]), st["h1"]))
            i += 1
            continue
        if line.startswith("## "):
            story.append(Paragraph(inline(line[3:]), st["h2"]))
            i += 1
            continue
        if line.startswith("### "):
            story.append(Paragraph(inline(line[4:]), st["h3"]))
            i += 1
            continue
        if line.startswith("> "):
            story.append(Paragraph(inline(line[2:]), st["quote"]))
            i += 1
            continue
        if re.match(r"^[-*] ", line):
            items = []
            while i < len(lines) and re.match(r"^[-*] ", lines[i]):
                items.append(
                    ListItem(Paragraph(inline(lines[i][2:]), st["bullet"]), leftIndent=14)
                )
                i += 1
            story.append(
                ListFlowable(
                    items,
                    bulletType="bullet",
                    start="-",
                    leftIndent=16,
                    bulletFontName="Times-Roman",
                    bulletFontSize=11,
                    spaceBefore=2,
                    spaceAfter=6,
                )
            )
            continue
        if re.match(r"^\d+\. ", line):
            items = []
            while i < len(lines) and re.match(r"^\d+\. ", lines[i]):
                text = re.sub(r"^\d+\. ", "", lines[i])
                items.append(ListItem(Paragraph(inline(text), st["bullet"]), leftIndent=16))
                i += 1
            story.append(
                ListFlowable(
                    items,
                    bulletType="1",
                    leftIndent=18,
                    bulletFontName="Times-Roman",
                    bulletFontSize=11,
                    spaceBefore=2,
                    spaceAfter=6,
                )
            )
            continue

        para = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].startswith(
            ("#", "|", "```", ">", "- ", "* ", ":::")
        ) and not re.match(r"^\d+\. ", lines[i]):
            para.append(lines[i].strip())
            i += 1
        story.append(Paragraph(inline(" ".join(para)), st["body"]))
    return story


def draw_page(canvas, doc, label):
    canvas.saveState()
    if doc.page > 1:
        canvas.setStrokeColor(colors.HexColor("#1a365d"))
        canvas.setLineWidth(1)
        canvas.line(LEFT, PAGE_H - 0.48 * inch, PAGE_W - RIGHT, PAGE_H - 0.48 * inch)
        canvas.setFont("Times-Bold", 8)
        canvas.setFillColor(colors.HexColor("#1a365d"))
        canvas.drawString(LEFT, PAGE_H - 0.40 * inch, "University of Southern Punjab")
        canvas.setFont("Times-Roman", 8)
        canvas.drawRightString(PAGE_W - RIGHT, PAGE_H - 0.40 * inch, f"ARS  |  {label}")
    canvas.setStrokeColor(colors.HexColor("#1a365d"))
    canvas.line(LEFT, 0.48 * inch, PAGE_W - RIGHT, 0.48 * inch)
    canvas.setFont("Times-Roman", 8)
    canvas.setFillColor(colors.HexColor("#333333"))
    canvas.drawString(LEFT, 0.32 * inch, "Assignment Reminder System  -  BS Computer Science")
    canvas.drawRightString(PAGE_W - RIGHT, 0.32 * inch, f"Page {doc.page}")
    canvas.restoreState()


def build_one(md_name, pdf_name, label):
    st = styles()
    md = (ROOT / md_name).read_text(encoding="utf-8")
    story = parse(md, st)
    out = ROOT / pdf_name
    doc = SimpleDocTemplate(
        str(out),
        pagesize=A4,
        leftMargin=LEFT,
        rightMargin=RIGHT,
        topMargin=0.7 * inch,
        bottomMargin=0.65 * inch,
        title=label,
        author="Assignment Reminder System",
    )
    doc.build(story, onFirstPage=lambda c, d: draw_page(c, d, label), onLaterPages=lambda c, d: draw_page(c, d, label))
    print(f"Wrote {out}")


def main():
    for md_name, pdf_name, label in DOCS:
        build_one(md_name, pdf_name, label)


if __name__ == "__main__":
    main()
