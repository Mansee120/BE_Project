"""
make_paper_pdf.py
-----------------
Renders ``paper/YojanaBench_paper.md`` to a submission-style PDF with reportlab.
No LaTeX toolchain is required, so the draft can be circulated as a PDF on any
machine that already has the project's dependencies installed.

Supports the Markdown subset used by the paper:
  * ``# / ## / ###`` headings, blockquotes, horizontal rules
  * pipe tables (rendered as real tables, with column widths fitted to the page)
  * fenced code blocks, bullet lists, numbered lists
  * ``**bold**``, ``*italic*``, `` `code` ``, ``[text](url)``
  * figures, referenced as ``**Figure N — cap** (`paper/figures/x.png`)``

Usage:
    python paper/make_paper_pdf.py
Outputs:
    paper/YojanaBench_paper.pdf
    publish research paper/YojanaBench_paper.pdf
"""
import glob
import os
import re
import shutil

import matplotlib
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    HRFlowable, Image, KeepTogether, ListFlowable, ListItem, PageBreak,
    Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(ROOT, "paper", "YojanaBench_paper.md")
OUT_PAPER = os.path.join(ROOT, "paper", "YojanaBench_paper.pdf")
PUBLISH_DIR = os.path.join(ROOT, "publish research paper")

NAVY = colors.HexColor("#0f3460")
ACCENT = colors.HexColor("#e94560")
INK = colors.HexColor("#16202f")
GREY = colors.HexColor("#6b7280")
LINE = colors.HexColor("#e6e9f2")
CODE_BG = colors.HexColor("#f4f6fa")
ZEBRA = colors.HexColor("#f7f9fc")


# --------------------------------------------------------------------- fonts
def register_fonts():
    ttf = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
    pdfmetrics.registerFont(TTFont("Body", os.path.join(ttf, "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("Body-Bold", os.path.join(ttf, "DejaVuSans-Bold.ttf")))
    pdfmetrics.registerFont(TTFont("Body-Italic", os.path.join(ttf, "DejaVuSans-Oblique.ttf")))
    pdfmetrics.registerFont(TTFont("Body-BoldItalic", os.path.join(ttf, "DejaVuSans-BoldOblique.ttf")))
    pdfmetrics.registerFont(TTFont("Mono", os.path.join(ttf, "DejaVuSansMono.ttf")))
    pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-Bold",
                                  italic="Body-Italic", boldItalic="Body-BoldItalic")


register_fonts()
S = getSampleStyleSheet()
TITLE = ParagraphStyle("DocTitle", parent=S["BodyText"], fontName="Body-Bold",
                       fontSize=17, leading=21, textColor=NAVY, spaceAfter=8,
                       alignment=TA_LEFT)
AUTHOR = ParagraphStyle("Author", parent=S["BodyText"], fontName="Body",
                        fontSize=10, leading=14, textColor=INK, alignment=TA_LEFT,
                        spaceAfter=2)
STATUS = ParagraphStyle("Status", parent=S["BodyText"], fontName="Body-Italic",
                        fontSize=8.5, leading=12, textColor=GREY, alignment=TA_LEFT,
                        spaceBefore=2, spaceAfter=10)
H2 = ParagraphStyle("H2", parent=S["BodyText"], fontName="Body-Bold", fontSize=12.5,
                    leading=16, textColor=NAVY, spaceBefore=13, spaceAfter=5)
H3 = ParagraphStyle("H3", parent=S["BodyText"], fontName="Body-Bold", fontSize=10.5,
                    leading=14, textColor=ACCENT, spaceBefore=9, spaceAfter=4)
BODY = ParagraphStyle("Body", parent=S["BodyText"], fontName="Body", fontSize=8.6,
                      leading=12.6, textColor=INK, spaceAfter=5, alignment=TA_JUSTIFY)
CAPTION = ParagraphStyle("Caption", parent=BODY, fontName="Body-Bold", fontSize=8.2,
                         leading=11.5, textColor=NAVY, spaceBefore=4, spaceAfter=3,
                         alignment=TA_LEFT)
FIGCAP = ParagraphStyle("FigCap", parent=BODY, fontName="Body", fontSize=8.0,
                        leading=11.5, textColor=GREY, alignment=TA_LEFT,
                        spaceBefore=2, spaceAfter=8)
QUOTED = ParagraphStyle("Quoted", parent=BODY, fontName="Body-Italic", fontSize=8.4,
                        leading=12, leftIndent=8, spaceBefore=2, spaceAfter=6)
CODE = ParagraphStyle("Code", parent=BODY, fontName="Mono", fontSize=7.2, leading=10,
                      backColor=CODE_BG, leftIndent=4, rightIndent=4, spaceBefore=2,
                      spaceAfter=2, borderPadding=5, alignment=TA_LEFT)
TH = ParagraphStyle("TH", parent=BODY, fontName="Body-Bold", fontSize=7.6, leading=10,
                    textColor=NAVY, spaceAfter=0, alignment=TA_LEFT)
TD = ParagraphStyle("TD", parent=BODY, fontName="Body", fontSize=7.6, leading=10,
                    spaceAfter=0, alignment=TA_LEFT)
BULLET = ParagraphStyle("Bullet", parent=BODY, fontSize=8.6, leading=12.4,
                        spaceAfter=2)


# ------------------------------------------------------------------- helpers
def inline(text):
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"`([^`]+)`", r'<font face="Mono" size="7.6">\1</font>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<link href="\2">\1</link>', text)
    return text


def is_table_row(line):
    return line.strip().startswith("|") and line.strip().endswith("|")


def parse_table(rows):
    grid = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    header, body = grid[0], grid[2:]
    return header, body


def build_table(rows, page_width):
    header, body = parse_table(rows)
    ncol = len(header)
    data = [[Paragraph(inline(c), TH) for c in header]]
    for row in body:
        row = (row + [""] * ncol)[:ncol]
        data.append([Paragraph(inline(c), TD) for c in row])

    # width budget: fit the printable area, share columns by text length
    avail = page_width
    weights = []
    for i in range(ncol):
        longest = max([len(header[i])] + [len(r[i]) if i < len(r) else 0 for r in body])
        weights.append(max(longest, 6) ** 0.62)
    total = sum(weights)
    widths = [avail * w / total for w in weights]

    t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eef2f9")),
        ("TEXTCOLOR", (0, 0), (-1, 0), NAVY),
        ("LINEBELOW", (0, 0), (-1, 0), 0.7, NAVY),
        ("LINEBELOW", (0, -1), (-1, -1), 0.5, LINE),
        ("GRID", (0, 0), (-1, -1), 0.25, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3.5),
        ("TOPPADDING", (0, 0), (-1, -1), 2.6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.6),
    ]
    for r in range(2, len(data), 2):
        style.append(("BACKGROUND", (0, r), (-1, r), ZEBRA))
    t.setStyle(TableStyle(style))
    return t


FIGURE_RE = re.compile(r"\*\*Figure \d+[^*]*\*\*\s*\(`([^`]+)`")


def figure_path(line):
    m = FIGURE_RE.search(line)
    if not m:
        return None
    p = m.group(1).split(";")[0].strip().rstrip(".,)")
    cands = []
    if p.endswith(".pdf"):
        cands.append(p[:-4] + ".png")
    cands.append(p)
    for c in cands:
        if os.path.exists(c):
            return c
        alt = os.path.join(ROOT, c)
        if os.path.exists(alt):
            return alt
    return None


# -------------------------------------------------------------------- parser
def parse(md):
    flow = []
    lines = md.split("\n")
    i = 0
    after_title = 0

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # fenced code
        if stripped.startswith("```"):
            i += 1
            block = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            flow.append(Preformatted("\n".join(block), CODE))
            flow.append(Spacer(1, 6))
            continue

        # figure: paragraph carrying an image path
        if FIGURE_RE.search(stripped) and not stripped.startswith("|"):
            path = figure_path(stripped)
            text = FIGURE_RE.sub("", stripped).strip()
            text = re.sub(r"\s+", " ", text).strip().strip("()")
            text = re.sub(r"^,\s*", "", text)
            group = [Spacer(1, 4)]
            if path:
                img = Image(path)
                max_w = 17.0 * cm
                max_h = 9.6 * cm
                scale = min(max_w / img.imageWidth, max_h / img.imageHeight)
                img.drawWidth = img.imageWidth * scale
                img.drawHeight = img.imageHeight * scale
                img.hAlign = "CENTER"
                group.append(img)
            group.append(Paragraph(inline(text), FIGCAP))
            flow.append(KeepTogether(group))
            i += 1
            continue

        # pipe table
        if is_table_row(line):
            rows = []
            while i < len(lines) and is_table_row(lines[i]):
                rows.append(lines[i])
                i += 1
            if len(rows) >= 2:
                # caption line above the table, if the previous line was one
                flow.append(build_table(rows, 17.0 * cm))
                flow.append(Spacer(1, 7))
            continue

        if stripped.startswith("```"):
            i += 1
            continue

        if stripped == "---":
            flow.append(Spacer(1, 3))
            flow.append(HRFlowable(width="100%", color=LINE))
            flow.append(Spacer(1, 4))
            i += 1
            continue

        if stripped.startswith("# "):
            flow.append(Paragraph(inline(stripped[2:]), TITLE))
            after_title = 1
            i += 1
            continue

        if stripped.startswith("## "):
            flow.append(Paragraph(inline(stripped[3:]), H2))
            after_title = 0
            i += 1
            continue

        if stripped.startswith("### "):
            flow.append(Paragraph(inline(stripped[4:]), H3))
            after_title = 0
            i += 1
            continue

        if stripped.startswith("**Table ") and ("caption" in stripped or True):
            flow.append(Paragraph(inline(stripped), CAPTION))
            i += 1
            continue

        if stripped.startswith("> "):
            flow.append(Paragraph(inline(stripped[2:]), QUOTED))
            i += 1
            continue

        if re.match(r"^\s*[-*] ", line):
            items = []
            while i < len(lines) and re.match(r"^\s*[-*] ", lines[i]):
                items.append(ListItem(Paragraph(inline(re.sub(r"^\s*[-*] ", "", lines[i])), BULLET)))
                i += 1
            flow.append(ListFlowable(items, bulletType="bullet", leftIndent=12,
                                     bulletFontSize=6, spaceBefore=2, spaceAfter=5))
            continue

        if re.match(r"^\s*\d+\. ", line):
            items = []
            while i < len(lines) and re.match(r"^\s*\d+\. ", lines[i]):
                content = re.sub(r"^\s*\d+\. ", "", lines[i])
                items.append(ListItem(Paragraph(inline(content), BULLET)))
                i += 1
            flow.append(ListFlowable(items, bulletType="1", leftIndent=14,
                                     spaceBefore=2, spaceAfter=5))
            continue

        if stripped == "":
            flow.append(Spacer(1, 3))
            i += 1
            continue

        style = AUTHOR if after_title else BODY
        flow.append(Paragraph(inline(stripped), style))
        i += 1
    return flow


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Body", 7)
    canvas.setFillColor(colors.HexColor("#9aa4b8"))
    canvas.drawString(2 * cm, 1.05 * cm, "YojanaBench — submission draft")
    canvas.drawRightString(A4[0] - 2 * cm, 1.05 * cm, "Page %d" % doc.page)
    canvas.restoreState()


def build():
    md = open(MD, encoding="utf-8").read()
    doc = SimpleDocTemplate(
        OUT_PAPER, pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=1.7 * cm, bottomMargin=1.7 * cm,
        title="YojanaBench",
        author="YojanaBench authors",
        subject="Welfare-scheme decision reasoning benchmark",
    )
    doc.build(parse(md), onFirstPage=footer, onLaterPages=footer)
    print("wrote", OUT_PAPER, os.path.getsize(OUT_PAPER) // 1024, "KB")

    os.makedirs(PUBLISH_DIR, exist_ok=True)
    dest = os.path.join(PUBLISH_DIR, "YojanaBench_paper.pdf")
    shutil.copy2(OUT_PAPER, dest)
    print("wrote", dest, os.path.getsize(dest) // 1024, "KB")


if __name__ == "__main__":
    build()
