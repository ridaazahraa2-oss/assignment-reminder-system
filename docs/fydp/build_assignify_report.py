"""FYDP-II final report for Assignment Reminder System (Assignify).

A4, one-inch margins, Times New Roman. Chapter titles 16 bold centred.
Section headings 14 bold. Body 12 justified. Captions 10 bold centred.
No header or footer on the cover. Every other page has Assignify at the
right of the header and a thin rule under it. The footer is the page number alone.
Roman numerals before Chapter 1. Arabic numerals from Chapter 1.

    .venv\\Scripts\\python.exe docs\\fydp\\build_assignify_report.py
"""

from __future__ import annotations

import shutil
from pathlib import Path

from reportlab import rl_config
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4

rl_config.paraFontSizeHeightOffset = 0
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    CondPageBreak,
    Flowable,
    Frame,
    Image,
    KeepTogether,
    ListFlowable,
    ListItem,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.lib import colors

from assignify_report_content import build_story_blocks

ROOT = Path(__file__).resolve().parent
FIG = ROOT / "figures"
FONT_DIR = Path(r"C:\Windows\Fonts")

pdfmetrics.registerFont(TTFont("TNR", str(FONT_DIR / "times.ttf")))
pdfmetrics.registerFont(TTFont("TNR-B", str(FONT_DIR / "timesbd.ttf")))
pdfmetrics.registerFont(TTFont("TNR-I", str(FONT_DIR / "timesi.ttf")))
pdfmetrics.registerFont(TTFont("TNR-BI", str(FONT_DIR / "timesbi.ttf")))
pdfmetrics.registerFontFamily(
    "TNR",
    normal="TNR",
    bold="TNR-B",
    italic="TNR-I",
    boldItalic="TNR-BI",
)

PAGE_W, PAGE_H = A4
LEFT = 72
RIGHT = 72
TOP = 80
BOTTOM = 72
CONTENT_RIGHT = 526.1
SHORT_TITLE = "Assignify"


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def roman(n: int) -> str:
    vals = [
        (1000, "m"), (900, "cm"), (500, "d"), (400, "cd"),
        (100, "c"), (90, "xc"), (50, "l"), (40, "xl"),
        (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i"),
    ]
    out = []
    for value, glyph in vals:
        while n >= value:
            out.append(glyph)
            n -= value
    return "".join(out) or "i"


STYLES = {
    "front_h": ParagraphStyle(
        "front_h", fontName="TNR-B", fontSize=16, leading=20,
        alignment=TA_CENTER, textColor=colors.black,
        spaceBefore=0, spaceAfter=14, keepWithNext=True,
    ),
    "h1": ParagraphStyle(
        "h1", fontName="TNR-B", fontSize=16, leading=20,
        alignment=TA_CENTER, textColor=colors.black,
        spaceBefore=0, spaceAfter=12, keepWithNext=True,
    ),
    "h2": ParagraphStyle(
        "h2", fontName="TNR-B", fontSize=14, leading=18,
        alignment=TA_LEFT, textColor=colors.black,
        spaceBefore=12, spaceAfter=6, keepWithNext=True,
    ),
    "body": ParagraphStyle(
        "body", fontName="TNR", fontSize=12, leading=18,
        alignment=TA_JUSTIFY, spaceBefore=0, spaceAfter=8,
        firstLineIndent=0,
    ),
    "left": ParagraphStyle(
        "left", fontName="TNR", fontSize=12, leading=16,
        alignment=TA_LEFT, spaceBefore=0, spaceAfter=3,
    ),
    "center": ParagraphStyle(
        "center", fontName="TNR", fontSize=12, leading=16,
        alignment=TA_CENTER, spaceBefore=0, spaceAfter=3,
    ),
    "bullet": ParagraphStyle(
        "bullet", fontName="TNR", fontSize=12, leading=18,
        alignment=TA_LEFT, leftIndent=18, bulletIndent=0,
        spaceBefore=1, spaceAfter=3,
    ),
    "caption": ParagraphStyle(
        "caption", fontName="TNR-B", fontSize=10, leading=13,
        alignment=TA_CENTER, spaceBefore=8, spaceAfter=10, textColor=colors.black,
    ),
    "toc_title": ParagraphStyle(
        "toc_title", fontName="TNR-B", fontSize=16, leading=20,
        alignment=TA_CENTER, spaceBefore=0, spaceAfter=12,
    ),
    "list_title": ParagraphStyle(
        "list_title", fontName="TNR-B", fontSize=14, leading=18,
        alignment=TA_CENTER, spaceBefore=0, spaceAfter=10,
    ),
    "cell": ParagraphStyle(
        "cell", fontName="TNR", fontSize=10, leading=13, alignment=TA_LEFT,
    ),
    "cell_h": ParagraphStyle(
        "cell_h", fontName="TNR-B", fontSize=10, leading=13,
        alignment=TA_LEFT, textColor=colors.black,
    ),
}


class Marker(Flowable):
    def __init__(self, kind: str):
        super().__init__()
        self.kind = kind

    def wrap(self, aw, ah):
        return (0, 0)

    def draw(self):
        return


class TocParagraph(Paragraph):
    def __init__(self, text, style, level, plain):
        super().__init__(text, style)
        self.toc_level = level
        self.toc_text = plain


class RunningMark(Flowable):
    """Records the section title shown in the header of this page and the next ones."""

    def __init__(self, text: str):
        super().__init__()
        self.text = text

    def wrap(self, aw, ah):
        return (0, 0)

    def draw(self):
        return


class LeaderLine(Flowable):
    """One contents line. A long title wraps, and the page number stays in its own column."""

    def __init__(self, text, page, level):
        super().__init__()
        self.text = text
        self.page = str(page)
        self.level = level
        self._lines = [text]
        self._height = 16.5
        self._indent = 0
        self._page_w = 0

    def wrap(self, aw, ah):
        self.aw = aw
        self._indent = 0 if self.level <= 1 else 12
        self._page_w = pdfmetrics.stringWidth(self.page, "TNR", 12)
        max_w = aw - self._indent - self._page_w - 18
        words = self.text.split()
        lines = []
        current = ""
        for word in words:
            trial = word if not current else f"{current} {word}"
            if pdfmetrics.stringWidth(trial, "TNR", 12) <= max_w:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        self._lines = lines or [""]
        self._height = 15 * len(self._lines) + 2
        return aw, self._height

    def draw(self):
        canvas = self.canv
        canvas.setFillColor(colors.black)
        canvas.setFont("TNR", 12)
        top = self._height - 12
        for index, line in enumerate(self._lines):
            canvas.drawString(self._indent, top - index * 15, line)
        canvas.drawRightString(self.aw, top, self.page)
        last = self._lines[-1]
        last_w = canvas.stringWidth(last, "TNR", 12)
        x = self._indent + last_w + 8
        end = self.aw - self._page_w - 8
        dot_w = canvas.stringWidth(".", "TNR", 12)
        step = max(dot_w + 1.6, 4.5)
        baseline = top - (len(self._lines) - 1) * 15
        while x + dot_w < end:
            canvas.drawString(x, baseline, ".")
            x += step


def _baseline(top, size):
    return PAGE_H - top - size * 0.75


def _centered(canvas, text, top, size, font):
    canvas.setFillColor(colors.black)
    canvas.setFont(font, size)
    canvas.drawCentredString(PAGE_W / 2.0, _baseline(top, size), text)


def _draw_cover(canvas):
    canvas.saveState()
    _centered(canvas, "ASSIGNMENT REMINDER SYSTEM", 78.9, 20, "TNR-B")
    _centered(canvas, "Assignify", 187.9, 12, "TNR")
    _centered(canvas, "Final Year Project Report", 214.7, 12, "TNR")
    _centered(canvas, "Submitted by", 451.7, 12, "TNR-B")
    _centered(canvas, "Aqsa Malik    BSCS-023R22P-32", 478.4, 12, "TNR")
    _centered(canvas, "Rida Zahra    BSCS-023A22-2", 505.1, 12, "TNR")
    _centered(canvas, "Supervisor", 585.2, 12, "TNR-B")
    _centered(canvas, "Sir Qasim Niaz", 612.0, 12, "TNR")
    _centered(
        canvas,
        "Faculty of Computer Science and Information Technology",
        665.4,
        12,
        "TNR-B",
    )
    _centered(canvas, "University of Southern Punjab, Multan", 692.0, 12, "TNR-B")
    _centered(canvas, "October 2026", 718.8, 12, "TNR")
    canvas.restoreState()


def _draw_title_page(canvas):
    canvas.saveState()
    _centered(canvas, "ASSIGNMENT REMINDER SYSTEM (ASSIGNIFY)", 72.7, 16, "TNR-B")
    canvas.setFillColor(colors.black)
    canvas.setFont("TNR-I", 12)
    canvas.drawCentredString(
        PAGE_W / 2.0,
        _baseline(160.3, 12),
        "A Final Year Project Report submitted in partial fulfillment of the requirements for the",
    )
    canvas.drawCentredString(
        PAGE_W / 2.0,
        _baseline(181.1, 12),
        "degree of Bachelor of Science in Computer Science",
    )
    _centered(canvas, "Submitted by", 234.5, 12, "TNR-B")
    _centered(canvas, "Aqsa Malik    BSCS-023R22P-32", 261.2, 12, "TNR")
    _centered(canvas, "Rida Zahra    BSCS-023A22-2", 287.9, 12, "TNR")
    canvas.setFont("TNR", 12)
    canvas.drawString(
        LEFT,
        _baseline(421.4, 12),
        "Supervisor Signature: Sir Qasim Niaz ____________________",
    )
    canvas.drawString(
        LEFT,
        _baseline(501.5, 12),
        "External Examiner Signature: ____________________",
    )
    _centered(
        canvas,
        "DEPARTMENT OF COMPUTER SCIENCE AND INFORMATION TECHNOLOGY",
        688.4,
        12,
        "TNR-B",
    )
    _centered(canvas, "UNIVERSITY OF SOUTHERN PUNJAB, MULTAN", 715.2, 12, "TNR-B")
    _centered(canvas, "2022-2026", 741.8, 12, "TNR-B")
    canvas.restoreState()


def format_running_chapter(plain: str) -> str:
    """Header text is the section title itself, without a Chapter prefix."""
    return plain


def _running_head(canvas, chapter: str):
    """Assignify at the right, with a thin rule. The section title is not repeated here."""
    canvas.saveState()
    canvas.setFillColor(colors.black)
    text_y = PAGE_H - 36
    canvas.setFont("TNR-I", 9)
    canvas.drawRightString(CONTENT_RIGHT, text_y, SHORT_TITLE)
    canvas.setStrokeColor(colors.black)
    canvas.setLineWidth(0.6)
    canvas.line(LEFT, text_y - 5, CONTENT_RIGHT, text_y - 5)
    canvas.restoreState()


class ReportDoc(BaseDocTemplate):
    def __init__(self, path, toc_entries, fig_entries, table_entries, chapter_marks):
        super().__init__(
            str(path),
            pagesize=A4,
            leftMargin=LEFT,
            rightMargin=RIGHT,
            topMargin=TOP,
            bottomMargin=BOTTOM,
            title="Assignment Reminder System (Assignify) — FYDP-II Final Report",
            author="Aqsa Malik and Rida Zahra",
        )
        self.mode = "cover"
        self.body_origin = None
        self.entries = []
        self.figures = []
        self.tables = []
        self.chapter_marks = []
        self._prev_chapters = list(chapter_marks)
        self._toc_entries = toc_entries
        self._fig_entries = fig_entries
        self._table_entries = table_entries
        frame = Frame(
            LEFT,
            BOTTOM,
            CONTENT_RIGHT - LEFT,
            PAGE_H - TOP - BOTTOM,
            id="normal",
            leftPadding=0,
            rightPadding=0,
            topPadding=0,
            bottomPadding=0,
        )
        self.addPageTemplates([
            PageTemplate(id="cover", frames=[frame], onPage=self._cover),
            PageTemplate(id="title", frames=[frame], onPage=self._title),
            PageTemplate(id="front", frames=[frame], onPage=self._front),
            PageTemplate(id="body", frames=[frame], onPage=self._body),
        ])

    def afterFlowable(self, flowable):
        if isinstance(flowable, Marker):
            if flowable.kind == "body" and self.body_origin is None:
                self.body_origin = self.page
            self.mode = flowable.kind
        if isinstance(flowable, RunningMark):
            frame = self.frame
            used = getattr(frame, "_y2", 0) - getattr(frame, "_y", 0)
            self.chapter_marks.append((self.page, flowable.text, used < 110))
        if isinstance(flowable, TocParagraph) and self.mode == "body":
            origin = self.body_origin or self.page
            number = self.page - origin + 1
            self.entries.append((flowable.toc_level, flowable.toc_text, number))
            if flowable.toc_level == 1:
                frame = self.frame
                # _y2 is the top of the frame; _y falls as flowables are drawn.
                used = getattr(frame, "_y2", 0) - getattr(frame, "_y", 0)
                self.chapter_marks.append(
                    (self.page, format_running_chapter(flowable.toc_text), used < 110)
                )
        kind = getattr(flowable, "list_kind", None)
        if kind and self.mode == "body":
            origin = self.body_origin or self.page
            number = self.page - origin + 1
            bucket = self.figures if kind == "fig" else self.tables
            bucket.append((flowable.list_label, number))

    def _chapter_for(self, page: int) -> str:
        """Chapter in force at the top of the page, not one that begins lower down."""
        name = ""
        for start, title, at_top in self._prev_chapters:
            if start < page:
                name = title
            elif start == page and at_top:
                name = title
                break
            else:
                break
        return name

    def _page_number(self, canvas, label):
        canvas.saveState()
        canvas.setFillColor(colors.black)
        canvas.setFont("TNR", 12)
        canvas.drawCentredString(PAGE_W / 2.0, 36, label)
        canvas.restoreState()

    def _cover(self, canvas, doc):
        _draw_cover(canvas)

    def _title(self, canvas, doc):
        _draw_title_page(canvas)
        _running_head(canvas, "")
        self._page_number(canvas, roman(doc.page - 1))

    def _front(self, canvas, doc):
        _running_head(canvas, self._chapter_for(doc.page))
        self._page_number(canvas, roman(doc.page - 1))

    def _body(self, canvas, doc):
        if self.body_origin is None:
            self.body_origin = doc.page
        _running_head(canvas, self._chapter_for(doc.page))
        self._page_number(canvas, str(doc.page - self.body_origin + 1))


def chapter_title(text):
    head, sep, rest = text.partition(". ")
    if sep and head.isdigit():
        return f"{head} {rest}"
    return text


def heading(text, level):
    plain = chapter_title(text) if level == 1 else text
    style = STYLES["h1"] if level == 1 else STYLES["h2"]
    return TocParagraph(esc(plain), style, level, plain)


def body(text):
    return Paragraph(esc(text), STYLES["body"])


def center(text):
    return Paragraph(esc(text), STYLES["center"])


def bullet(text):
    return Paragraph("•  " + esc(text), STYLES["bullet"])


def caption(text):
    para = Paragraph(esc(text), STYLES["caption"])
    return para


def tagged_caption(text, kind, label):
    para = Paragraph(esc(text), STYLES["caption"])
    para.list_kind = kind
    para.list_label = label
    return para


def make_table(headers, rows):
    usable = CONTENT_RIGHT - LEFT
    head = [Paragraph(esc(h), STYLES["cell_h"]) for h in headers]
    data = [head]
    for row in rows:
        data.append([Paragraph(esc(str(c)), STYLES["cell"]) for c in row])
    col_w = usable / len(headers)
    table = Table(data, colWidths=[col_w] * len(headers), repeatRows=1)
    style_cmds = [
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.black),
        ("FONTNAME", (0, 0), (-1, 0), "TNR-B"),
        ("FONTNAME", (0, 1), (-1, -1), "TNR"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.6, colors.black),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("BACKGROUND", (0, 0), (-1, -1), colors.white),
    ]
    table.setStyle(TableStyle(style_cmds))
    return table


def make_image(path: Path):
    usable = CONTENT_RIGHT - LEFT
    img = Image(str(path))
    iw, ih = float(img.imageWidth), float(img.imageHeight)
    ratio = ih / iw if iw else 1
    # Narrow handbook drawings are given a page of their own so the labels stay readable.
    own_page = {
        "srs_ars_uc.png",
        "srs_ars_act.png",
        "srs_ars_dfd0.png",
        "srs_ars_dfd1.png",
        "srs_ars_arch.png",
        "srs_ars_erd.png",
        "srs_ars_eerd.png",
        "srs_canvas_act.png",
        "srs_moodle_dfd0.png",
    }
    if path.name in own_page:
        max_h = 460
    elif "srs_" in path.name:
        max_h = 250 if ratio > 1.2 else 220
    else:
        max_h = 230
    scale = min(usable / iw, max_h / ih)
    img.drawWidth = iw * scale
    img.drawHeight = ih * scale
    img.hAlign = "CENTER"
    return img


def toc_flowables(entries):
    flow = [Paragraph("Table of Contents", STYLES["toc_title"])]
    if not entries:
        flow.append(body("Contents are placed on the following pages."))
        return flow
    for level, text, number in entries:
        flow.append(LeaderLine(text, number, level))
    return flow


def list_flowables(title, items, empty):
    flow = [Paragraph(title, STYLES["list_title"])]
    if not items:
        flow.append(body(empty))
        return flow
    for label, number in items:
        flow.append(LeaderLine(label, number, 1))
    return flow


def story_from_blocks(blocks, toc_entries, fig_entries, table_entries):
    story = []
    fig_no = 0
    table_no = 0
    in_body = False
    fresh_page = True
    for block in blocks:
        kind = block[0]
        if kind == "cover_page":
            story.append(Spacer(1, 1))
            story.append(NextPageTemplate("title"))
            story.append(PageBreak())
            story.append(Spacer(1, 1))
            story.append(Marker("title"))
            story.append(NextPageTemplate("front"))
            story.append(PageBreak())
            story.append(Marker("front"))
            fresh_page = True
        elif kind in ("toc", "lof", "lot"):
            if not fresh_page:
                story.append(PageBreak())
            fresh_page = False
            if kind == "toc":
                story.append(RunningMark("Table of Contents"))
                story.extend(toc_flowables(toc_entries))
            elif kind == "lof":
                story.append(RunningMark("List of Figures"))
                story.extend(list_flowables(
                    "List of Figures",
                    fig_entries,
                    "Figures are numbered in the body.",
                ))
            else:
                story.append(RunningMark("List of Tables"))
                story.extend(list_flowables(
                    "List of Tables",
                    table_entries,
                    "Tables are numbered in the body.",
                ))
        elif kind == "h1":
            text = block[1]
            major = True
            if in_body:
                head = text.split(".", 1)[0].strip()
                major = head.isdigit() or text == "References" or text.startswith("Appendix ")
            if major and not fresh_page:
                story.append(PageBreak())
                fresh_page = False
            elif in_body and not fresh_page:
                story.append(CondPageBreak(140))
                story.append(Spacer(1, 8))
                fresh_page = False
            else:
                fresh_page = False
            if in_body:
                story.append(heading(block[1], 1))
            else:
                story.append(RunningMark(block[1]))
                story.append(Paragraph(esc(block[1]), STYLES["front_h"]))
        elif kind == "h2":
            story.append(heading(block[1], 2))
        elif kind == "p":
            story.append(body(block[1]))
        elif kind == "rich":
            story.append(Paragraph(block[1], STYLES["left"]))
        elif kind == "c":
            story.append(center(block[1]))
        elif kind == "b":
            story.append(bullet(block[1]))
        elif kind == "t":
            if in_body:
                table_no += 1
                caption_text = f"Table {table_no}. {block[1]}"
                cap = tagged_caption(caption_text, "table", caption_text)
            else:
                cap = caption(block[1])
            story.append(Spacer(1, 6))
            story.append(cap)
            story.append(make_table(block[2], block[3]))
            story.append(Spacer(1, 8))
        elif kind == "img":
            fig_no += 1
            path = FIG / block[1]
            caption_text = f"Figure {fig_no}. {block[2]}"
            cap = tagged_caption(caption_text, "fig", caption_text)
            if path.exists():
                story.append(KeepTogether([Spacer(1, 6), make_image(path), cap]))
            else:
                story.append(body(f"[Screenshot missing: {block[1]}]"))
                story.append(cap)
        elif kind == "break":
            story.append(PageBreak())
            fresh_page = True
        elif kind == "body":
            story.append(NextPageTemplate("body"))
            story.append(PageBreak())
            story.append(Marker("body"))
            in_body = True
            fresh_page = True
        else:
            raise ValueError(kind)
    return story


def build_pdf(path: Path):
    toc, figs, tables, chapters = [], [], [], []
    # The third pass uses chapter start pages from a pass whose contents list is already stable.
    for _ in range(3):
        doc = ReportDoc(path, toc, figs, tables, chapters)
        blocks = build_story_blocks()
        story = story_from_blocks(blocks, toc, figs, tables)
        doc.build(story)
        toc, figs, tables, chapters = (
            doc.entries,
            doc.figures,
            doc.tables,
            doc.chapter_marks,
        )
    return path


def apply_original_cover(pdf_path: Path):
    """Keep the submitted cover page exactly as it was drawn."""
    import pymupdf

    cover_path = ROOT / "original_cover.pdf"
    if not cover_path.exists():
        print("cover source missing", cover_path)
        return
    doc = pymupdf.open(pdf_path)
    cover = pymupdf.open(cover_path)
    doc.delete_page(0)
    doc.insert_pdf(cover, from_page=0, to_page=0, start_at=0)
    tmp = pdf_path.with_suffix(".tmp.pdf")
    doc.save(tmp, garbage=4, deflate=True)
    doc.close()
    cover.close()
    tmp.replace(pdf_path)


def main():
    out_dir = ROOT
    primary = out_dir / "FYDP-II_Final_Report.pdf"
    build_pdf(primary)
    apply_original_cover(primary)
    targets = [
        Path(r"c:\Users\ridaa\Downloads\Assignment Reminder System FYDP-II Final Report")
        / "Assignment Reminder System FYDP-II Final Report.pdf",
        Path(r"c:\Users\ridaa\Downloads\Final fyp files\ARS\docs\fydp\FYDP-II_Final_Report.pdf"),
        Path(r"c:\Users\ridaa\Downloads\Assignment Reminder System FYDP-II Final Report.pdf"),
        Path(r"c:\Users\ridaa\Downloads\Assignment_Reminder_System_FYDP-II_Final_Report.pdf"),
        ROOT.parent.parent / "submission" / "04_FYDP-II_Final_Report.pdf",
    ]
    for target in targets:
        if target.parent.exists():
            shutil.copyfile(primary, target)
            print("copied", target)
        else:
            print("skip missing folder", target.parent)
    import pymupdf
    print("pages", pymupdf.open(primary).page_count)
    print("wrote", primary)


if __name__ == "__main__":
    main()
