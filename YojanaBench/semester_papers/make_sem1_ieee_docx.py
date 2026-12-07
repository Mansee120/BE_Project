"""Render the Semester 1 paper in IEEE conference format as MS Word (.docx).

Same content blocks and IEEE typesetting as make_sem1_ieee.py, emitted as a
Word document: US Letter, Times New Roman 10/12, full-width title block,
two 3.5-inch columns, IEEE section/table/figure numbering. Author names use
the updated full names.
"""
import os
import re
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

import make_sem1_ieee as ieee  # noqa: E402
import make_semester_papers as base  # noqa: E402
from paper.make_ieee_pdf import roman  # noqa: E402

OUT = os.path.join(HERE, "Sem1_LiteratureSurvey_Design_IEEE_updated.docx")

TITLE_TEXT = ieee.TITLE_TEXT
AUTHORS_TEXT = (
    "Mansi Vinay Patil, Prachi Ravishankar Landge, "
    "Shweta Laxman Nakhate, Om Gorakhnath Bhavsar"
)
AFFIL_LINES = [re.sub(r"<[^>]+>", "", x).strip()
               for x in ieee.AFFIL_TEXT.split("<br/>")]
_guide_m = re.search(r"<b>(.*?)</b>", ieee.GUIDE_TEXT)
GUIDE_NAME = _guide_m.group(1).strip() if _guide_m else ""
GUIDE_NAME = GUIDE_NAME.replace("Disha Nagpure", "Disha Anoop Nagpure")
GUIDE_PREFIX = re.sub(r"<[^>]+>", "", re.sub(r"<b>.*?</b>", "", ieee.GUIDE_TEXT)).strip()
GUIDE_TEXT = (GUIDE_PREFIX + " " + GUIDE_NAME).strip()
ABSTRACT_TEXT = ieee.ABSTRACT_TEXT
KEYWORDS = ieee.KEYWORDS

FONT = "Times New Roman"
COL_W_IN = 3.5
FIG_DIR = getattr(base, "FIG_DIR", os.path.join(HERE, "figures"))

TAG_RE = re.compile(r"(<i>|</i>)")


def add_runs(paragraph, text, size=None, bold=None, italic=None):
    """Add text runs, honouring <i>...</i> markup."""
    italic_state = bool(italic)
    parts = TAG_RE.split(text)
    for part in parts:
        if part == "<i>":
            italic_state = True
            continue
        if part == "</i>":
            italic_state = bool(italic)
            continue
        if not part:
            continue
        run = paragraph.add_run(part)
        run.font.name = FONT
        if size is not None:
            run.font.size = Pt(size)
        if bold is not None:
            run.bold = bold
        run.italic = italic_state
    return paragraph


def add_para(doc, text="", size=10, bold=None, italic=None,
             align=None, space_before=0, space_after=0, first_line=None,
             small_caps=False, font=FONT, leading=None):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = leading if leading else 1.0
    if first_line is not None:
        pf.first_line_indent = first_line
    n_runs = len(p.runs)
    add_runs(p, text, size=size, bold=bold, italic=italic)
    for run in p.runs[n_runs:]:
        run.font.name = font
        if small_caps:
            run.font.small_caps = True
    return p


def set_columns(section, num, space_in=0.2):
    sect_pr = section._sectPr
    cols = sect_pr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        sect_pr.append(cols)
    cols.set(qn("w:num"), str(num))
    cols.set(qn("w:space"), str(int(space_in * 1440)))
    cols.set(qn("w:equalWidth"), "1")


def setup_section(section):
    section.page_width = Inches(8.5)
    section.page_height = Inches(11.0)
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(0.625)
    section.right_margin = Inches(0.625)
    section.header_distance = Inches(0.5)
    section.footer_distance = Inches(0.5)


def set_table_borders(table, top=0.9, header_bottom=0.45, bottom=0.9):
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge, sz in (("top", top), ("bottom", bottom),
                     ("left", 0), ("right", 0), ("insideH", 0), ("insideV", 0)):
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "single" if sz else "nil")
        el.set(qn("w:sz"), str(int(sz * 8)))
        el.set(qn("w:color"), "000000")
        borders.append(el)
    tbl_pr.append(borders)
    if table.rows:
        for cell in table.rows[0].cells:
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_borders = OxmlElement("w:tcBorders")
            el = OxmlElement("w:bottom")
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), str(int(header_bottom * 8)))
            el.set(qn("w:color"), "000000")
            tc_borders.append(el)
            tc_pr.append(tc_borders)


def table_caption(raw):
    text = re.sub(r"<[^>]+>", "", raw)
    return re.sub(r"^Table\s+\d+\.\s*", "", text, flags=re.I).strip()


def figure_caption(raw):
    text = re.sub(r"<[^>]+>", "", raw)
    return re.sub(r"^Fig\.\s*\d+\.\s*", "", text, flags=re.I).strip()


def figure_path(name):
    path = name if os.path.isabs(name) else os.path.join(FIG_DIR, name)
    if not os.path.exists(path):
        path = os.path.join(base.RES_FIG, name)
    if not os.path.exists(path):
        raise SystemExit("missing figure: %s" % name)
    return path


def strip_number(title, pattern):
    return re.sub(pattern, "", title.strip())


def emit_table(doc, block, tab_no, caption=""):
    header, rows = block[1], block[2]
    ncol = len(header)
    add_para(doc, "TABLE %s" % roman(tab_no), size=8, align=WD_ALIGN_PARAGRAPH.CENTER,
             space_before=6, space_after=0)
    if caption:
        add_para(doc, caption, size=7.5, align=WD_ALIGN_PARAGRAPH.CENTER,
                 space_after=2, small_caps=True)
    table = doc.add_table(rows=1 + len(rows), cols=ncol)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    for j, cell_text in enumerate(header):
        cell = table.rows[0].cells[j]
        cell.text = ""
        add_runs(cell.paragraphs[0], re.sub(r"<[^>]+>", "", str(cell_text)),
                 size=6.9, bold=True)
    for i, row in enumerate(rows, 1):
        for j in range(ncol):
            cell_text = str(row[j]) if j < len(row) else ""
            cell = table.rows[i].cells[j]
            cell.text = ""
            add_runs(cell.paragraphs[0], re.sub(r"<[^>]+>", "", cell_text), size=6.6)
    for row in table.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(1.3)
                p.paragraph_format.space_after = Pt(1.3)
    set_table_borders(table)
    doc.add_paragraph().paragraph_format.space_after = Pt(6)


def build():
    blocks = base.paper_sem1(build=False)

    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(10)
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.line_spacing = 1.0

    first = doc.sections[0]
    setup_section(first)
    set_columns(first, 1)

    # ---- full-width title block ----
    add_para(doc, TITLE_TEXT, size=24, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12, leading=1.15)
    add_para(doc, AUTHORS_TEXT, size=10.5, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    for line in AFFIL_LINES:
        add_para(doc, line, size=9, align=WD_ALIGN_PARAGRAPH.CENTER)
    guide_p = doc.add_paragraph()
    guide_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    guide_p.paragraph_format.space_after = Pt(10)
    guide_p.paragraph_format.line_spacing = 1.0
    r = guide_p.add_run(GUIDE_PREFIX + " " if GUIDE_PREFIX else "")
    r.font.name = FONT
    r.font.size = Pt(10)
    r = guide_p.add_run(GUIDE_NAME)
    r.font.name = FONT
    r.font.size = Pt(10)
    r.bold = True

    # ---- two-column body ----
    body = doc.add_section(WD_SECTION.CONTINUOUS)
    setup_section(body)
    set_columns(body, 2, space_in=0.25)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run("Abstract")
    r.bold = True
    r.italic = True
    r.font.name = FONT
    r.font.size = Pt(9)
    r2 = p.add_run("—" + ABSTRACT_TEXT)
    r2.italic = True
    r2.font.name = FONT
    r2.font.size = Pt(9)
    p.paragraph_format.line_spacing = 1.0

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run("Index Terms")
    r.bold = True
    r.italic = True
    r.font.name = FONT
    r.font.size = Pt(9)
    r2 = p.add_run("—" + KEYWORDS)
    r2.italic = True
    r2.font.name = FONT
    r2.font.size = Pt(9)
    p.paragraph_format.line_spacing = 1.0

    sec_no = 0
    sub_no = 0
    tab_no = 0
    fig_no = 0
    indent_next = False
    idx = 0
    n = len(blocks)

    def content_flow(i, tab_no, fig_no):
        block = blocks[i]
        kind = block[0]
        if kind == "table":
            tab_no += 1
            caption = ""
            next_idx = i + 1
            nxt = blocks[next_idx] if next_idx < n else None
            if (nxt and nxt[0] == "p" and len(nxt) >= 3
                    and nxt[2] is base.SMALL):
                caption = table_caption(nxt[1])
                next_idx += 1
            emit_table(doc, block, tab_no, caption)
            return next_idx, tab_no, fig_no
        if kind == "figure":
            fig_no += 1
            path = figure_path(block[1])
            width_cm = block[3] if len(block) > 3 else 8.0
            if block[1] == "fig_dfd0.png":
                width_cm = min(width_cm, 6.0)
            if block[1] == "fig_dfd1.png":
                width_cm = min(width_cm, 7.0)
            width_in = min(width_cm / 2.54, COL_W_IN - 0.1)
            pic_p = doc.add_paragraph()
            pic_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pic_p.paragraph_format.space_before = Pt(6)
            pic_p.add_run().add_picture(path, width=Inches(width_in))
            cap = doc.add_paragraph()
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cap.paragraph_format.space_after = Pt(8)
            add_runs(cap, "", size=8)
            rb = cap.add_run("Fig. %d. " % fig_no)
            rb.bold = True
            rb.font.name = FONT
            rb.font.size = Pt(8)
            add_runs(cap, figure_caption(block[2]), size=8)
            return i + 1, tab_no, fig_no
        if kind == "algo":
            add_para(doc, block[1], size=8.6, bold=True, space_before=6, space_after=2)
            code_p = doc.add_paragraph()
            code_p.paragraph_format.space_after = Pt(8)
            run = code_p.add_run("\n".join(block[2]))
            run.font.name = "Courier New"
            run.font.size = Pt(6.5)
            return i + 1, tab_no, fig_no
        return i + 1, tab_no, fig_no

    while idx < n:
        block = blocks[idx]
        kind = block[0]

        if kind in ("h1", "h2"):
            j = idx + 1
            if kind == "h1":
                sec_no += 1
                sub_no = 0
                title = strip_number(block[1], r"^\d+\.\s*")
                add_para(doc, "%s. %s" % (roman(sec_no), title), size=10,
                         bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
                         space_before=10, space_after=4, small_caps=True)
            else:
                sub_no += 1
                letter = chr(ord("A") + sub_no - 1)
                title = strip_number(block[1], r"^\d+\.\d+\.?\s*")
                add_para(doc, "%s. %s" % (letter, title), size=10, italic=True,
                         space_before=6, space_after=3)
            while j < n and blocks[j][0] == "h2":
                sub_no += 1
                letter = chr(ord("A") + sub_no - 1)
                title = strip_number(blocks[j][1], r"^\d+\.\d+\.?\s*")
                add_para(doc, "%s. %s" % (letter, title), size=10, italic=True,
                         space_before=6, space_after=3)
                j += 1
            if j < n and blocks[j][0] in ("table", "figure", "algo"):
                j, tab_no, fig_no = content_flow(j, tab_no, fig_no)
            idx = j
            indent_next = False
            continue

        if kind == "p":
            add_para(doc, block[1], size=10, space_after=4,
                     first_line=Inches(0.13) if indent_next else Inches(0),
                     leading=1.0)
            indent_next = True
            idx += 1
            continue

        if kind == "b":
            for item in block[1]:
                p = doc.add_paragraph(style=None)
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.left_indent = Inches(0.15)
                p.paragraph_format.first_line_indent = Inches(-0.15)
                p.paragraph_format.line_spacing = 1.0
                r = p.add_run("•  ")
                r.font.name = FONT
                r.font.size = Pt(6)
                add_runs(p, item, size=10)
            indent_next = False
            idx += 1
            continue

        if kind == "n":
            for num, item in enumerate(block[1], 1):
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.left_indent = Inches(0.18)
                p.paragraph_format.first_line_indent = Inches(-0.18)
                p.paragraph_format.line_spacing = 1.0
                r = p.add_run("%d)  " % num)
                r.font.name = FONT
                r.font.size = Pt(8)
                add_runs(p, item, size=10)
            indent_next = False
            idx += 1
            continue

        if kind in ("table", "figure", "algo"):
            idx, tab_no, fig_no = content_flow(idx, tab_no, fig_no)
            indent_next = False
            continue

        if kind == "refs":
            add_para(doc, "References", size=10, bold=True,
                     align=WD_ALIGN_PARAGRAPH.CENTER,
                     space_before=10, space_after=5, small_caps=True)
            for i, ref in enumerate(block[1], 1):
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(0.8)
                p.paragraph_format.left_indent = Inches(0.15)
                p.paragraph_format.first_line_indent = Inches(-0.15)
                p.paragraph_format.line_spacing = 1.0
                r = p.add_run("[%d] " % i)
                r.font.name = FONT
                r.font.size = Pt(7.4)
                add_runs(p, re.sub(r"<[^>]+>", "", ref), size=7.4)
            indent_next = False
            idx += 1
            continue

        if kind == "spacer":
            idx += 1
            continue

        idx += 1

    doc.save(OUT)
    print("wrote", OUT, os.path.getsize(OUT) // 1024, "KB")
    return OUT


if __name__ == "__main__":
    build()
