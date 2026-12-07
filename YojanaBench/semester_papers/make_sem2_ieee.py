"""Render the Semester 2 paper in IEEE conference format.

This reuses the Semester 2 content blocks from make_semester_papers.py and
typesets them on US Letter, Times New Roman 10/12, with a full-width title
block and two 3.5-inch columns. Section, table and figure numbering is
regenerated in IEEE order.

Run:  python semester_papers/make_sem2_ieee.py
Output: semester_papers/Sem2_Methods_Results_Analysis_IEEE.pdf
"""
import os
import re
import sys

from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm, inch
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (
    Image, KeepTogether, ListFlowable, ListItem, NextPageTemplate,
    Paragraph, Spacer, Table, TableStyle, XPreformatted,
)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

from paper.make_ieee_pdf import (                 # noqa: E402
    ABSTRACT, AFFIL, AUTHOR, BODY, BULLET, CAPTION, CODE, COL_W, FIGCAP,
    GUIDE, IEEEPaper, INDEXT, REF, REFTITLE, SECHEAD, SUBHEAD, TD, TEXT_W,
    TH, TITLE, roman, small_caps,
)
import make_semester_papers as base             # noqa: E402

OUT = os.path.join(HERE, "Sem2_Methods_Results_Analysis_IEEE.pdf")

TITLE_TEXT = (
    "YojanaBench: Methods, Implementation and Empirical Evaluation of an "
    "Auditable Welfare-Decision System")
AUTHORS_TEXT = "Mansi Patil, Prachi Landge, Shweta Nakhate, Om Bhavsar"
AFFIL_TEXT = (
    "Department of Artificial Intelligence and Machine Learning<br/>"
    "Alard College of Engineering and Management, Pune, India")
GUIDE_TEXT = "Project Guide: <b>Prof. Disha Nagpure</b>"
ABSTRACT_TEXT = (
    "This paper reports the methods, implementation and empirical "
    "evaluation of YojanaBench, an offline decision-support system for "
    "Indian welfare schemes. The system separates the decision from "
    "language generation, evaluates eligibility clauses in three-valued "
    "logic, computes entitlements in code, verifies each decision on an "
    "independent path, and returns verified counterfactual and "
    "document-gap advice. On a 241-item benchmark over 35 schemes it "
    "reaches 0.9939 verdict accuracy with zero absolute entitlement error, "
    "a document F1 of 1.0 and an edge-case accuracy of 0.9655. Ablations "
    "show that independent verification is worth 1.83 accuracy points and "
    "that replacing coded arithmetic with a naive estimator leaves the "
    "verdict intact but raises the amount error to 1262.35. A seven-agent "
    "Direct Benefit Transfer trace classifies all 20 transactions and "
    "flags one shared mule account across four diverted payments. We "
    "report the independent hand-authored and derived blocks separately to "
    "avoid a circular evaluation claim.")
KEYWORDS = (
    "welfare schemes; tri-state logic; deterministic entitlement; "
    "verification; ablation; direct benefit transfer; money mule; "
    "reproducible benchmark")

SEC_KEEP = ParagraphStyle("IEEESecKeep", parent=SECHEAD, keepWithNext=1)
SUB_KEEP = ParagraphStyle("IEEESubKeep", parent=SUBHEAD, keepWithNext=1,
                          spaceBefore=0, spaceAfter=2)
BODY_FIRST = ParagraphStyle("IEEEBodyFirst", parent=BODY, firstLineIndent=0)
BODY_IND = ParagraphStyle("IEEEBodyIndent", parent=BODY, firstLineIndent=10)
TAB_HEAD = ParagraphStyle("IEEETableHead", parent=TH, fontSize=6.9,
                          leading=8.0)
TAB_BODY = ParagraphStyle("IEEETableBody", parent=TD, fontSize=6.6,
                          leading=8.0)
TAB_HEAD_DENSE = ParagraphStyle("IEEETableHeadDense", parent=TH, fontSize=6.1,
                                leading=7.2)
TAB_BODY_DENSE = ParagraphStyle("IEEETableBodyDense", parent=TD, fontSize=5.9,
                                leading=7.2)
TAB_CAPTION = ParagraphStyle("IEEETableCaption", parent=CAPTION,
                             fontSize=7.5, leading=9.0)
REF_IEEE = ParagraphStyle("IEEERef", parent=REF, fontSize=7.2, leading=8.4,
                          spaceAfter=0.8)
ALG_HEAD = ParagraphStyle("IEEEAlgoHead", parent=SUBHEAD,
                          fontName="Body-Bold", fontSize=8.6, leading=10.4,
                          keepWithNext=1)

FIG_MAX_H = {
    "fig_advisor_counterfactual.png": 3.6 * inch,
}


def strip_number(title, pattern):
    return re.sub(pattern, "", title.strip())


def plain(text):
    return re.sub(r"<[^>]+>", "", text)


def table_caption(raw):
    text = plain(raw)
    return re.sub(r"^Table\s+\d+\.\s*", "", text, flags=re.I).strip()


def figure_caption(raw):
    text = plain(raw)
    return re.sub(r"^Fig\.\s*\d+\.\s*", "", text, flags=re.I).strip()


def ieee_table(header, rows, widths, target_w):
    ncol = len(header)
    head_s = TAB_HEAD_DENSE if ncol >= 6 else TAB_HEAD
    body_s = TAB_BODY_DENSE if ncol >= 6 else TAB_BODY
    scale = target_w / float(sum(widths))
    data = [[Paragraph(str(c), head_s) for c in header]]
    for row in rows:
        row = list(row) + [""] * (ncol - len(row))
        data.append([Paragraph(str(c), body_s) for c in row[:ncol]])
    table = Table(data, colWidths=[float(w) * scale for w in widths],
                  repeatRows=1, hAlign="CENTER")
    table.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 0.9, "black"),
        ("LINEBELOW", (0, 0), (-1, 0), 0.45, "black"),
        ("LINEBELOW", (0, -1), (-1, -1), 0.9, "black"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 2.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2.5),
        ("TOPPADDING", (0, 0), (-1, -1), 1.3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.3),
    ]))
    return table


def figure_for(path, width_cm, max_h=None):
    iw, ih = ImageReader(path).getSize()
    w = min(float(width_cm) * cm, COL_W)
    h = ih * w / iw
    max_h = max_h or 4.2 * inch
    if h > max_h:
        h = max_h
        w = iw * h / ih
    img = Image(path)
    img.drawWidth, img.drawHeight = w, h
    img.hAlign = "CENTER"
    return img


def figure_path(name):
    path = name if os.path.isabs(name) else os.path.join(base.FIG_DIR, name)
    if not os.path.exists(path):
        path = os.path.join(base.RES_FIG, name)
    if not os.path.exists(path):
        raise SystemExit("missing figure: %s" % name)
    return path


def build(blocks=None, out=None):
    blocks = blocks if blocks is not None else base.paper_sem2(build=False)
    out = out or OUT
    doc = IEEEPaper(
        out,
        title=TITLE_TEXT,
        author=AUTHORS_TEXT,
        subject="Methods, implementation and empirical evaluation",
    )

    title_flow = [
        Paragraph(TITLE_TEXT, TITLE),
        Paragraph("<b>%s</b>" % AUTHORS_TEXT, AUTHOR),
        Paragraph(AFFIL_TEXT, AFFIL),
        Paragraph(GUIDE_TEXT, GUIDE),
        Spacer(1, 10),
    ]
    title_h = sum(f.wrap(TEXT_W, 2000)[1] for f in title_flow) + 8
    doc.add_first_template(title_h)
    doc.add_body_template()

    story = list(title_flow)
    story.append(NextPageTemplate("body"))
    story.append(Paragraph("<b><i>Abstract</i></b>&mdash;" + ABSTRACT_TEXT,
                           ABSTRACT))
    story.append(Paragraph("<b><i>Index Terms</i></b>&mdash;" + KEYWORDS,
                           INDEXT))

    sec_no = 0
    sub_no = 0
    tab_no = 0
    fig_no = 0
    indent_next = False

    def content_flow(idx):
        """Return (flowables, next_index) for a table, figure or algorithm."""
        nonlocal tab_no, fig_no
        block = blocks[idx]
        kind = block[0]

        if kind == "table":
            tab_no += 1
            caption = ""
            next_idx = idx + 1
            nxt = blocks[next_idx] if next_idx < len(blocks) else None
            if (nxt and nxt[0] == "p" and len(nxt) >= 3
                    and nxt[2] is base.SMALL):
                caption = table_caption(nxt[1])
                next_idx += 1
            widths = block[3] if len(block) > 3 else [1.0] * len(block[1])
            return ([
                Paragraph("TABLE %s" % roman(tab_no), TAB_CAPTION),
                Paragraph(small_caps(caption, 7.5, 0.8), TAB_CAPTION),
                Spacer(1, 2),
                ieee_table(block[1], block[2], widths, COL_W),
                Spacer(1, 6),
            ], next_idx)

        if kind == "figure":
            fig_no += 1
            path = figure_path(block[1])
            width_cm = block[3] if len(block) > 3 else 8.0
            if block[1] == "fig_dfd0.png":
                width_cm = min(width_cm, 6.0)
            if block[1] == "fig_dfd1.png":
                width_cm = min(width_cm, 7.0)
            caption = figure_caption(block[2])
            return ([
                figure_for(path, width_cm, FIG_MAX_H.get(block[1])),
                Paragraph("<b>Fig. %d.</b> %s" % (fig_no, caption), FIGCAP),
                Spacer(1, 2),
            ], idx + 1)

        if kind == "algo":
            return ([
                Paragraph(block[1], ALG_HEAD),
                XPreformatted("\n".join(block[2]), CODE),
                Spacer(1, 8),
            ], idx + 1)

        return [], idx + 1

    idx = 0
    while idx < len(blocks):
        block = blocks[idx]
        kind = block[0]

        if kind in ("h1", "h2"):
            heads = []
            if kind == "h1":
                sec_no += 1
                sub_no = 0
                title = strip_number(block[1], r"^\d+\.\s*")
                heads.append(Paragraph(
                    "%s. %s" % (roman(sec_no), small_caps(title, 10, 0.8)),
                    SEC_KEEP))
                j = idx + 1
            else:
                sub_no += 1
                letter = chr(ord("A") + sub_no - 1)
                title = strip_number(block[1], r"^\d+\.\d+\.?\s*")
                heads.append(Paragraph(
                    '<font face="Body">%s.</font> %s' % (letter, title),
                    SUB_KEEP))
                j = idx + 1

            while j < len(blocks) and blocks[j][0] == "h2":
                sub_no += 1
                letter = chr(ord("A") + sub_no - 1)
                title = strip_number(blocks[j][1], r"^\d+\.\d+\.?\s*")
                heads.append(Paragraph(
                    '<font face="Body">%s.</font> %s' % (letter, title),
                    SUB_KEEP))
                j += 1

            if j < len(blocks) and blocks[j][0] in ("table", "figure", "algo"):
                tail, idx = content_flow(j)
                story.append(KeepTogether(heads + tail))
            else:
                story.extend(heads)
                idx = j
            indent_next = False
            continue

        if kind == "p":
            style = BODY_IND if indent_next else BODY_FIRST
            story.append(Paragraph(block[1], style))
            indent_next = True
            idx += 1
            continue

        if kind == "b":
            items = [ListItem(Paragraph(x, BULLET)) for x in block[1]]
            story.append(ListFlowable(items, bulletType="bullet",
                                      leftIndent=12, bulletFontSize=6,
                                      spaceBefore=2, spaceAfter=4))
            indent_next = False
            idx += 1
            continue

        if kind == "n":
            items = [ListItem(Paragraph(x, BULLET)) for x in block[1]]
            story.append(ListFlowable(items, bulletType="1", leftIndent=14,
                                      bulletFontSize=8,
                                      spaceBefore=2, spaceAfter=4))
            indent_next = False
            idx += 1
            continue

        if kind in ("table", "figure", "algo"):
            flow, idx = content_flow(idx)
            story.append(KeepTogether(flow))
            indent_next = False
            continue

        if kind == "refs":
            story.append(Paragraph("References", REFTITLE))
            for i, ref in enumerate(block[1], 1):
                story.append(Paragraph("[%d] %s" % (i, ref), REF_IEEE))
            indent_next = False
            idx += 1
            continue

        if kind == "spacer":
            story.append(Spacer(1, block[1]))
            idx += 1
            continue

        idx += 1

    doc.build(story)
    print("wrote", out, os.path.getsize(out) // 1024, "KB")
    return out


if __name__ == "__main__":
    build()
