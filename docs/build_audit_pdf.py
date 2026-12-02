"""Build ARS_Technical_Audit_Viva_Prep.pdf from the Markdown audit doc."""
from __future__ import annotations

import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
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
SRC = ROOT / "ARS_Technical_Audit_Viva_Prep.md"
OUT = ROOT / "ARS_Technical_Audit_Viva_Prep.pdf"

NAVY = colors.HexColor("#1b365d")
TEAL = colors.HexColor("#0f766e")
SLATE = colors.HexColor("#334155")
LIGHT = colors.HexColor("#f8fafc")
BORDER = colors.HexColor("#cbd5e1")
WARN_BG = colors.HexColor("#fff7ed")
WARN_BORDER = colors.HexColor("#fdba74")


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def inline_md(text: str) -> str:
    text = esc(text)
    text = re.sub(r"`([^`]+)`", r"<font face='Courier' size='8'>\1</font>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", text)
    return text


def parse_table(lines: list[str]) -> list[list[str]]:
    rows = []
    for line in lines:
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells and all(re.fullmatch(r":?-{3,}:?", c.replace(" ", "")) for c in cells):
            continue
        rows.append(cells)
    return rows


def make_styles():
    base = getSampleStyleSheet()
    styles = {
        "title": ParagraphStyle(
            "AuditTitle",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=18,
            textColor=NAVY,
            spaceAfter=8,
            alignment=TA_CENTER,
            leading=22,
        ),
        "h1": ParagraphStyle(
            "AuditH1",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=14,
            textColor=NAVY,
            spaceBefore=16,
            spaceAfter=8,
            leading=18,
        ),
        "h2": ParagraphStyle(
            "AuditH2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=12,
            textColor=TEAL,
            spaceBefore=12,
            spaceAfter=6,
            leading=15,
        ),
        "h3": ParagraphStyle(
            "AuditH3",
            parent=base["Heading3"],
            fontName="Helvetica-Bold",
            fontSize=10.5,
            textColor=SLATE,
            spaceBefore=8,
            spaceAfter=4,
            leading=13,
        ),
        "body": ParagraphStyle(
            "AuditBody",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9,
            textColor=SLATE,
            leading=12,
            spaceAfter=5,
            alignment=TA_JUSTIFY,
        ),
        "meta": ParagraphStyle(
            "AuditMeta",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9,
            textColor=SLATE,
            leading=12,
            spaceAfter=3,
            alignment=TA_LEFT,
        ),
        "quote": ParagraphStyle(
            "AuditQuote",
            parent=base["Normal"],
            fontName="Helvetica-Oblique",
            fontSize=8.5,
            textColor=SLATE,
            leading=11,
            leftIndent=8,
            rightIndent=4,
            spaceAfter=6,
        ),
        "bullet": ParagraphStyle(
            "AuditBullet",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9,
            textColor=SLATE,
            leading=12,
            leftIndent=4,
        ),
        "code": ParagraphStyle(
            "AuditCode",
            parent=base["Code"],
            fontName="Courier",
            fontSize=7.5,
            leading=9.5,
            textColor=colors.HexColor("#0f172a"),
            backColor=LIGHT,
        ),
        "cell": ParagraphStyle(
            "AuditCell",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7.5,
            leading=9.5,
            textColor=SLATE,
        ),
        "cell_header": ParagraphStyle(
            "AuditCellHeader",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=7.5,
            leading=9.5,
            textColor=colors.white,
        ),
        "footer": ParagraphStyle(
            "AuditFooter",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8,
            textColor=colors.HexColor("#64748b"),
            alignment=TA_CENTER,
        ),
    }
    return styles


def table_flowable(rows: list[list[str]], styles) -> Table:
    if not rows:
        return Spacer(1, 1)
    max_cols = max(len(r) for r in rows)
    normalized = [r + [""] * (max_cols - len(r)) for r in rows]
    page_w = A4[0] - 36 * mm
    col_w = page_w / max_cols
    data = []
    for i, row in enumerate(normalized):
        style = styles["cell_header"] if i == 0 else styles["cell"]
        data.append([Paragraph(inline_md(cell), style) for cell in row])
    tbl = Table(data, colWidths=[col_w] * max_cols, repeatRows=1)
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, 1), (-1, -1), LIGHT),
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    tbl.setStyle(TableStyle(style_cmds))
    return tbl


def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#64748b"))
    canvas.drawCentredString(
        A4[0] / 2,
        12 * mm,
        f"ARS Technical Audit & Viva Prep — page {doc.page}",
    )
    canvas.restoreState()


def build():
    text = SRC.read_text(encoding="utf-8")
    lines = text.splitlines()
    styles = make_styles()
    story = []

    story.append(Paragraph("Technical Audit &amp; FYP Viva Preparation", styles["title"]))
    story.append(
        Paragraph(
            "Assignment Reminder System (ARS) — University of Southern Punjab",
            styles["meta"],
        )
    )
    story.append(Spacer(1, 4))
    story.append(
        HRFlowable(width="100%", thickness=1, color=NAVY, spaceAfter=10)
    )

    i = 0
    # Skip the first H1 if it matches the title we already printed
    if lines and lines[0].startswith("# "):
        i = 1

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped == "---":
            story.append(
                HRFlowable(width="100%", thickness=0.5, color=BORDER, spaceBefore=6, spaceAfter=8)
            )
            i += 1
            continue

        if stripped.startswith("```"):
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # closing fence
            code = "\n".join(code_lines)
            story.append(Preformatted(code, styles["code"]))
            story.append(Spacer(1, 6))
            continue

        if stripped.startswith("|"):
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i])
                i += 1
            rows = parse_table(table_lines)
            story.append(KeepTogether([table_flowable(rows, styles), Spacer(1, 8)]))
            continue

        if stripped.startswith("> "):
            quote_parts = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote_parts.append(lines[i].strip()[1:].strip())
                i += 1
            box = Table(
                [[Paragraph(inline_md(" ".join(quote_parts)), styles["quote"])]],
                colWidths=[A4[0] - 36 * mm],
            )
            box.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, -1), WARN_BG),
                        ("BOX", (0, 0), (-1, -1), 0.8, WARN_BORDER),
                        ("LEFTPADDING", (0, 0), (-1, -1), 8),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                        ("TOPPADDING", (0, 0), (-1, -1), 6),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                    ]
                )
            )
            story.append(box)
            story.append(Spacer(1, 6))
            continue

        if re.match(r"^#{1,3} ", stripped):
            level = len(stripped.split(" ", 1)[0])
            content = stripped[level + 1 :].strip()
            key = {1: "h1", 2: "h2", 3: "h3"}[level]
            # Soft page break before major numbered sections after the first
            if level == 1 and story and content[:1].isdigit():
                story.append(Spacer(1, 4))
            story.append(Paragraph(inline_md(content), styles[key]))
            i += 1
            continue

        if stripped.startswith("- ") or re.match(r"^\d+\. ", stripped):
            items = []
            while i < len(lines):
                s = lines[i].strip()
                if s.startswith("- "):
                    items.append(ListItem(Paragraph(inline_md(s[2:]), styles["bullet"]), leftIndent=12))
                    i += 1
                elif re.match(r"^\d+\. ", s):
                    items.append(
                        ListItem(
                            Paragraph(inline_md(re.sub(r"^\d+\.\s*", "", s)), styles["bullet"]),
                            leftIndent=12,
                        )
                    )
                    i += 1
                else:
                    break
            story.append(
                ListFlowable(
                    items,
                    bulletType="bullet",
                    start="•",
                    leftIndent=15,
                    spaceBefore=2,
                    spaceAfter=6,
                )
            )
            continue

        # Paragraph — gather continuation lines until blank / special
        para = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith("#")
                or nxt.startswith("|")
                or nxt.startswith(">")
                or nxt.startswith("```")
                or nxt.startswith("- ")
                or nxt == "---"
                or re.match(r"^\d+\. ", nxt)
            ):
                break
            para.append(nxt)
            i += 1
        story.append(Paragraph(inline_md(" ".join(para)), styles["body"]))

    story.append(Spacer(1, 12))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER, spaceAfter=6))
    story.append(
        Paragraph(
            "Generated from ARS_Technical_Audit_Viva_Prep.md — source inspection only; no secrets included.",
            styles["footer"],
        )
    )

    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=18 * mm,
        title="ARS Technical Audit & FYP Viva Preparation",
        author="ARS Project Audit",
    )
    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    build()
