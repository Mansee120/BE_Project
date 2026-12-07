"""
make_ieee_access_pdf.py
-----------------------
Renders the SOLAR paper in the IEEE Access-style layout used by the
ReliefAI reference PDF: 576 x 782.93 pt trim, 0.5 in side margins,
two 241.2 pt columns, running header, IEEE Access footer, and a
single wide abstract/index-terms block on page 1.

Usage:
    python paper/make_ieee_access_pdf.py
Outputs:
    paper/SOLAR_IEEE_Access.pdf
    publish research paper/SOLAR_IEEE_Access.pdf
"""
import os
import re
import shutil

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    BaseDocTemplate, Frame, KeepTogether, ListFlowable, ListItem, NextPageTemplate,
    PageTemplate, Paragraph, Spacer, Table, TableStyle, XPreformatted,
)

import make_ieee_pdf as mj

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.environ.get("SOLAR_MD", os.path.join(ROOT, "paper", "SOLAR_ieee.md"))
OUT = os.environ.get("SOLAR_OUT", os.path.join(ROOT, "paper", "SOLAR_IEEE_Access.pdf"))
PUBLISH_DIR = os.environ.get("SOLAR_PUBLISH_DIR", os.path.join(ROOT, "publish research paper"))
RESEARCH_DIR = os.environ.get("SOLAR_RESEARCH_DIR", os.path.abspath(os.path.join(ROOT, "..", "research paper")))

# ReliefAI / IEEE Access geometry
PAGE_W, PAGE_H = 576.0, 782.93
MARGIN_L = 36.2
COL_W = 241.2
COL_GAP = 19.7
TEXT_W = COL_W * 2 + COL_GAP                    # 502.1
MARGIN_R = PAGE_W - MARGIN_L - TEXT_W           # 37.7
BODY_BOTTOM = PAGE_H - 733.0                    # 49.93
FIRST_BODY_TOP = PAGE_H - 496.7                 # 286.23
NORMAL_BODY_TOP = PAGE_H - 65.5                 # 717.43
FRONT_TOP = PAGE_H - 64.4                       # 718.53
FRONT_H = FRONT_TOP - FIRST_BODY_TOP            # 432.30

# ---------------------------------------------------------------- styles
BODY = ParagraphStyle("AccessBody", fontName="Body", fontSize=10, leading=11.95,
                      alignment=TA_JUSTIFY, firstLineIndent=10, spaceAfter=0)
BODY_FIRST = ParagraphStyle("AccessBodyFirst", parent=BODY, firstLineIndent=0)
ABSTRACT = ParagraphStyle("AccessAbstract", fontName="Body", fontSize=9.5, leading=11.2,
                          alignment=TA_JUSTIFY, leftIndent=7.2, rightIndent=68.4,
                          firstLineIndent=0, spaceAfter=0)
INDEX = ParagraphStyle("AccessIndex", parent=ABSTRACT, spaceBefore=6)
TITLE = ParagraphStyle("AccessTitle", fontName="Body-Bold", fontSize=21.9, leading=25.3,
                       alignment=TA_LEFT, spaceAfter=0)
AUTHOR = ParagraphStyle("AccessAuthor", fontName="Body-Bold", fontSize=9.9, leading=10.4,
                        alignment=TA_LEFT, spaceAfter=0)
AFFIL = ParagraphStyle("AccessAffil", fontName="Body", fontSize=6.6, leading=8.0,
                       alignment=TA_LEFT, spaceAfter=0)
EMAIL = ParagraphStyle("AccessEmail", fontName="Body", fontSize=7.7, leading=9.3,
                       alignment=TA_LEFT, spaceAfter=0)
HEADER = ParagraphStyle("AccessHeader", fontName="Body", fontSize=7, leading=7.6,
                        alignment=TA_LEFT, spaceAfter=0)
DOI = ParagraphStyle("AccessDOI", fontName="Body-Italic", fontSize=6, leading=7.2,
                     alignment=TA_LEFT, spaceAfter=0)
SECTION = ParagraphStyle("AccessSection", fontName="Body-Bold", fontSize=9, leading=10.8,
                         alignment=TA_LEFT, spaceBefore=14, spaceAfter=2.5)
SUBSECTION = ParagraphStyle("AccessSubsection", fontName="Body-BoldItalic", fontSize=9,
                            leading=10.8, alignment=TA_LEFT, spaceBefore=10, spaceAfter=2.5)
REFHEAD = ParagraphStyle("AccessRefHead", parent=SECTION, spaceBefore=14, spaceAfter=4)
CAPTION = ParagraphStyle("AccessCaption", fontName="Body", fontSize=7, leading=8.4,
                         alignment=TA_LEFT, spaceBefore=8, spaceAfter=3)
FIGCAP = ParagraphStyle("AccessFigCap", fontName="Body", fontSize=7, leading=8.4,
                        alignment=TA_LEFT, spaceBefore=3, spaceAfter=8)
REF = ParagraphStyle("AccessRef", fontName="Body", fontSize=7.6, leading=9.0,
                     alignment=TA_JUSTIFY, leftIndent=13.8, firstLineIndent=-13.8,
                     spaceAfter=1.0)
BULLET = ParagraphStyle("AccessBullet", fontName="Body", fontSize=10, leading=11.95,
                        alignment=TA_JUSTIFY, spaceAfter=0)
CODE = ParagraphStyle("AccessCode", fontName="Mono", fontSize=6.5, leading=7.8,
                      alignment=TA_LEFT, spaceBefore=3, spaceAfter=5,
                      leftIndent=4, rightIndent=4, backColor=colors.HexColor("#f4f4f4"),
                      borderPadding=3)


class AccessPaper(BaseDocTemplate):
    def __init__(self, filename, title, author, subject):
        BaseDocTemplate.__init__(
            self, filename, pagesize=(PAGE_W, PAGE_H),
            leftMargin=MARGIN_L, rightMargin=MARGIN_R,
            topMargin=64.4, bottomMargin=BODY_BOTTOM,
            title=title, author=author, subject=subject,
        )

    def add_templates(self, front_h):
        first_body_top = FRONT_TOP - front_h
        first_body_h = first_body_top - BODY_BOTTOM
        first = PageTemplate(
            id="first",
            frames=[
                Frame(MARGIN_L, first_body_top, TEXT_W, front_h, id="front",
                      leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
                Frame(MARGIN_L, BODY_BOTTOM, COL_W, first_body_h, id="lc",
                      leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
                Frame(MARGIN_L + COL_W + COL_GAP, BODY_BOTTOM, COL_W, first_body_h, id="rc",
                      leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
            ],
            onPage=self._page,
        )
        body = PageTemplate(
            id="body",
            frames=[
                Frame(MARGIN_L, BODY_BOTTOM, COL_W, NORMAL_BODY_TOP - BODY_BOTTOM, id="lc",
                      leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
                Frame(MARGIN_L + COL_W + COL_GAP, BODY_BOTTOM, COL_W,
                      NORMAL_BODY_TOP - BODY_BOTTOM, id="rc",
                      leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
            ],
            onPage=self._page,
        )
        self.addPageTemplates([first, body])

    def _page(self, canvas, doc):
        canvas.saveState()
        if doc.page == 1:
            canvas.setFont("Body", 7)
            canvas.drawString(MARGIN_L, 33.5, "1")
            canvas.setFont("Body", 6)
            canvas.drawCentredString(
                PAGE_W / 2.0, 33.9,
                "Original content © 2025 The Authors. This adaptation is provided under CC BY 4.0.",
            )
            canvas.drawRightString(PAGE_W - MARGIN_R, 33.5, "CC BY 4.0")
            canvas.setFont("Body", 6)
            canvas.drawString(
                MARGIN_L, 18.0,
                "Text-only adaptation: figures omitted. Original DOI: 10.1145/3746252.3761057 (CC BY 4.0).",
            )
        else:
            canvas.setFont("Body", 7)
            canvas.drawString(
                MARGIN_L, PAGE_H - 31.0,
                "A. Sadowski, J. A. Chudziak: On Verifiable Legal Reasoning",
            )
            canvas.setFont("Body", 6)
            canvas.drawString(MARGIN_L, 33.5, "CC BY 4.0")
            canvas.setFont("Body", 7)
            canvas.drawRightString(PAGE_W - MARGIN_R, 33.5, str(doc.page))
        canvas.restoreState()


def author_block(name, email, affiliation, location):
    out = [Paragraph(mj.inline(name.upper()), AUTHOR)]
    out.append(Paragraph(mj.inline(affiliation + (", " + location if location else "")), AFFIL))
    if email:
        out.append(Spacer(1, 3.5))
        out.append(Paragraph("e-mail: " + mj.inline(email), EMAIL))
    return out


def front_matter(meta, abstract_text, index_text):
    header = Paragraph(
        "Text-only IEEE Access-style adaptation of the CC BY 4.0 preprint arXiv:2509.00710.",
        HEADER,
    )
    header2 = Paragraph(
        "Original paper: ACM CIKM 2025, DOI 10.1145/3746252.3761057.",
        HEADER,
    )
    doi = Paragraph("Original Digital Object Identifier 10.1145/3746252.3761057", DOI)

    flow = [header, header2, Spacer(1, 5.5), doi, Spacer(1, 51)]
    flow.append(Paragraph(mj.inline(meta.get("title", "")), TITLE))
    flow.append(Spacer(1, 20.5))

    entries = []
    for entry in meta.get("authors", "").split(";"):
        entry = entry.strip()
        if not entry:
            continue
        name, email = (entry.split("|", 1) + [""])[:2]
        entries.append((name.strip(), email.strip()))

    if len(entries) >= 2:
        left = author_block(entries[0][0], entries[0][1],
                            meta.get("affiliation", ""), meta.get("location", ""))
        right = author_block(entries[1][0], entries[1][1],
                             meta.get("affiliation", ""), meta.get("location", ""))
        grid = Table([[left, "", right]], colWidths=[COL_W, COL_GAP, COL_W], hAlign="LEFT")
        grid.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))
        flow.append(grid)
    elif entries:
        flow.extend(author_block(entries[0][0], entries[0][1],
                                 meta.get("affiliation", ""), meta.get("location", "")))

    flow.append(Spacer(1, 34))
    flow.append(Paragraph("<b>ABSTRACT</b>&nbsp;&nbsp;" + mj.inline(abstract_text), ABSTRACT))
    flow.append(Paragraph("<b>INDEX TERMS</b>&nbsp;&nbsp;" + mj.inline(index_text), INDEX))
    flow.append(Spacer(1, 16))
    return flow


def measure(flowables):
    h = 0
    for f in flowables:
        h += f.wrap(TEXT_W, 2000)[1]
    return h


def figure_caption(text):
    m = re.match(r"^\*([^*]+)\*\s*(.*)$", text)
    if m and m.group(1).lower().startswith("figure"):
        return Paragraph("<b>%s</b> %s" % (mj.inline(m.group(1)), mj.inline(m.group(2))), FIGCAP)
    return None


def build():
    md = open(MD, encoding="utf-8").read()
    meta, blocks = mj.parse(md)
    blocks = mj.merge_tables(blocks)

    abstract_text = ""
    index_text = ""
    body_blocks = []
    for b in blocks:
        if b[0] == "para" and b[1].startswith("**Abstract—**"):
            abstract_text = b[1][len("**Abstract—**"):].strip()
            continue
        if b[0] == "para" and b[1].startswith("**Index Terms—**"):
            index_text = b[1][len("**Index Terms—**"):].strip()
            continue
        body_blocks.append(b)

    front = front_matter(meta, abstract_text, index_text)
    front_h = max(FRONT_H, measure(front) + 6)

    doc = AccessPaper(
        OUT,
        title=meta.get("title", "SOLAR"),
        author="; ".join(e.split("|", 1)[0].strip()
                         for e in meta.get("authors", "").split(";") if e.strip()),
        subject=meta.get("subject", "Text-only IEEE Access-style adaptation"),
    )
    doc.add_templates(front_h)

    story = list(front)
    story.append(NextPageTemplate("body"))

    sec_no = 0
    sub_no = 0
    tab_no = 0
    in_refs = False
    need_indent = False

    for b in body_blocks:
        kind = b[0]

        if kind == "section":
            title = b[1].strip()
            if title.lower() in ("references", "acknowledgment", "acknowledgement"):
                in_refs = title.lower() == "references"
                story.append(Paragraph(title.upper(), REFHEAD))
                need_indent = False
                sub_no = 0
                continue
            sec_no += 1
            sub_no = 0
            in_refs = False
            story.append(Paragraph("%s. %s" % (mj.roman(sec_no), title.upper()), SECTION))
            need_indent = False
            continue

        if kind == "subsection":
            sub_no += 1
            letter = chr(ord("A") + sub_no - 1)
            story.append(Paragraph("%s. %s" % (letter, b[1].upper()), SUBSECTION))
            need_indent = False
            continue

        if kind == "para":
            text = b[1]
            if in_refs:
                story.append(Paragraph(mj.inline(text), REF))
                continue
            fc = figure_caption(text)
            if fc is not None:
                story.append(fc)
                need_indent = True
                continue
            story.append(Paragraph(mj.inline(text), BODY if need_indent else BODY_FIRST))
            need_indent = True
            continue

        if kind == "bullets":
            items = [ListItem(Paragraph(mj.inline(t), BULLET)) for t in b[1]]
            story.append(ListFlowable(
                items, bulletType="bullet", leftIndent=19.7, bulletIndent=9.9,
                bulletFontName="Body", bulletFontSize=7.6, spaceBefore=2, spaceAfter=2,
            ))
            need_indent = True
            continue

        if kind == "numbers":
            items = [ListItem(Paragraph(mj.inline(t), BULLET)) for t in b[1]]
            story.append(ListFlowable(
                items, bulletType="1", leftIndent=22, bulletIndent=9.9,
                bulletFontName="Body", bulletFontSize=8, spaceBefore=2, spaceAfter=2,
            ))
            need_indent = True
            continue

        if kind == "code":
            story.append(XPreformatted(b[1], CODE))
            need_indent = True
            continue

        if kind == "math":
            story.extend(mj.math_flowables(b[1]))
            need_indent = True
            continue

        if kind == "tablefull":
            label, cap, rows = b[1], b[2], b[3]
            tab_no += 1
            cap_flow = [
                Paragraph("<b>TABLE %s.</b> %s" % (mj.roman(tab_no), mj.inline(cap)), CAPTION),
                Spacer(1, 3),
            ]
            table = mj.build_table(rows, COL_W)
            _, th = table.wrap(COL_W, 10000)
            if th < 640:
                story.append(KeepTogether(cap_flow + [table]))
            else:
                story.extend(cap_flow)
                story.append(table)
            story.append(Spacer(1, 8))
            need_indent = True
            continue

        if kind == "quote":
            story.append(Paragraph(mj.inline(b[1]), BODY))
            need_indent = True
            continue

    doc.build(story)
    print("wrote", OUT, os.path.getsize(OUT) // 1024, "KB")

    for target in (PUBLISH_DIR, RESEARCH_DIR):
        os.makedirs(target, exist_ok=True)
        dest = os.path.join(target, os.path.basename(OUT))
        shutil.copy2(OUT, dest)
        print("wrote", dest, os.path.getsize(dest) // 1024, "KB")


if __name__ == "__main__":
    build()
