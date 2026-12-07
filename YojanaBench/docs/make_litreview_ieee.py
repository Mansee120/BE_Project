"""
make_litreview_ieee.py
----------------------
Renders docs/Literature_Review.md as an IEEE two-column PDF (8.5x11in,
0.625in side margins, 3.5in columns, Times New Roman), reusing the page
geometry, fonts and table builder of paper/make_ieee_pdf.py.

Usage:
    python docs/make_litreview_ieee.py
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, KeepTogether, ListFlowable, ListItem,
    NextPageTemplate, PageBreak, PageTemplate, Paragraph, Spacer,
)

from paper.make_ieee_pdf import (          # noqa: E402  (shared IEEE machinery)
    COL_GAP, COL_W, MARGIN_BOT, MARGIN_L, MARGIN_R, MARGIN_TOP,
    PAGE_H, PAGE_H as _PH, PAGE_W, TEXT_W, build_table, inline,
    is_table_row, roman, small_caps, split_row,
)

# Times New Roman lacks these glyphs; route them through fonts that have them.
# NOTE: the font is named "SymFont", not "Symbol" — reportlab resolves the
# built-in name "Symbol" to Adobe Symbol and ignores a TTFont registered under it.
_SYM_FONT = "C:/Windows/Fonts/seguisym.ttf"
if os.path.exists(_SYM_FONT):
    try:
        pdfmetrics.registerFont(TTFont("SymFont", _SYM_FONT))
    except Exception:
        pass
_MATH_HAS = {"\u2260", "\u2192", "\u21d2", "\u21d4", "\u2264", "\u2265",
             "\u20b9", "\u03c3", "\u03a3"}


def wrap_symbols(markup):
    """Wrap glyphs missing from Times in a font that has them."""
    if "SymFont" in pdfmetrics.getRegisteredFontNames():
        markup = markup.replace("\u2713", '<font face="SymFont">\u2713</font>')
        markup = markup.replace("\u2714", '<font face="SymFont">\u2714</font>')
        markup = markup.replace("\u2717", '<font face="SymFont">\u2717</font>')
    for ch in _MATH_HAS:
        markup = markup.replace(ch, '<font face="Math">%s</font>' % ch)
    return markup


def fmt(text):
    return wrap_symbols(inline_fixed(text))


def inline_fixed(text):
    """inline() with a multi-pass restore so nested placeholders resolve.

    The shared inline() restores \\x01N\\x01 tokens in a single re.sub pass;
    a token substituted inside another token's replacement is never re-scanned,
    so bold-inside-italic left bare indices behind. Loop until stable.
    """
    from paper.make_ieee_pdf import _escape, latex_to_markup

    tokens = []

    def stash(markup):
        tokens.append(markup)
        return "\x01%d\x01" % (len(tokens) - 1)

    text = re.sub(r"\$([^$]+)\$",
                  lambda m: stash('<font face="Math">%s</font>'
                                  % latex_to_markup(m.group(1))), text)
    text = re.sub(r"`([^`]+)`",
                  lambda m: stash('<font face="Mono" size="7.4">%s</font>'
                                  % _escape(m.group(1))), text)
    text = _escape(text)
    text = re.sub(r"\*\*([^*]+)\*\*",
                  lambda m: stash("<b>%s</b>" % m.group(1)), text)
    text = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)",
                  lambda m: stash("<i>%s</i>" % m.group(1)), text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)",
                  lambda m: stash('<link href="%s" color="black">%s</link>'
                                  % (m.group(2), m.group(1))), text)

    def restore(m):
        return tokens[int(m.group(1))]

    prev = None
    while prev != text:
        prev = text
        text = re.sub(r"\x01(\d+)\x01", restore, text)
    return text


def build_table_sym(rows, avail, minw=None):
    """build_table with symbol-aware cell text (checkmarks, neq, arrows)."""
    from reportlab.lib import colors as _c
    from reportlab.platypus import Table, TableStyle
    from paper.make_ieee_pdf import TH, TD, col_min_widths

    grid = [split_row(r) for r in rows]
    header, body = grid[0], grid[2:]
    ncol = len(header)
    data = [[Paragraph(fmt(c), TH) for c in header]]
    for r in body:
        r = (r + [""] * ncol)[:ncol]
        data.append([Paragraph(fmt(c), TD) for c in r])

    if minw is None:
        minw = col_min_widths(header, body, ncol)
    longest = []
    for i in range(ncol):
        cells = [header[i]] + [(r[i] if i < len(r) else "") for r in body]
        longest.append(max(len(c) for c in cells))

    minw = [min(m, avail * 0.42) for m in minw]
    if sum(minw) > avail:
        k = avail / sum(minw)
        minw = [m * k for m in minw]
    spare = avail - sum(minw)
    weights = [max(l, 5) ** 0.55 for l in longest]
    total = sum(weights)
    widths = [minw[i] + spare * weights[i] / total for i in range(ncol)]

    t = Table(data, colWidths=widths, repeatRows=1, hAlign="CENTER")
    t.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 0.9, _c.black),
        ("LINEBELOW", (0, 0), (-1, 0), 0.4, _c.black),
        ("LINEBELOW", (0, -1), (-1, -1), 0.9, _c.black),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 2.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2),
    ]))
    return t

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MD = os.path.join(HERE, "Literature_Review.md")
OUT = os.path.join(HERE, "Literature_Review_IEEE.pdf")

BODY_H = PAGE_H - MARGIN_TOP - MARGIN_BOT

# Captions keyed by order of appearance in Literature_Review.md
TABLE_CAPTIONS = {
    1: "Survey themes and the papers covered under each",
    2: "Comparative summary of related work and of this project",
    3: "Research gaps identified in the surveyed literature",
    4: "How this project addresses each identified gap",
    5: "Closest prior art versus this project",
}

# ------------------------------------------------------------------- styles
TITLE = ParagraphStyle("LitTitle", fontName="Body", fontSize=22, leading=26,
                       alignment=TA_CENTER, spaceAfter=6)
SUBTITLE = ParagraphStyle("LitSubtitle", fontName="Body-Italic", fontSize=11,
                          leading=14, alignment=TA_CENTER, spaceAfter=8)
ABSTRACT = ParagraphStyle("LitAbstract", fontName="Body", fontSize=9,
                          leading=11, alignment=TA_JUSTIFY, spaceAfter=3,
                          leftIndent=36, rightIndent=36)
INDEXT = ParagraphStyle("LitIndex", fontName="Body-Italic", fontSize=9,
                        leading=11, alignment=TA_JUSTIFY, spaceBefore=3,
                        spaceAfter=8, leftIndent=36, rightIndent=36)
SECHEAD = ParagraphStyle("LitSecHead", fontName="Body", fontSize=10, leading=12,
                         alignment=TA_CENTER, spaceBefore=10, spaceAfter=5)
SUBHEAD = ParagraphStyle("LitSubHead", fontName="Body-Italic", fontSize=10,
                         leading=12, alignment=TA_LEFT, spaceBefore=7,
                         spaceAfter=2)
BODY = ParagraphStyle("LitBody", fontName="Body", fontSize=10, leading=12,
                      alignment=TA_JUSTIFY, spaceAfter=0)
LEADIN = ParagraphStyle("LitLeadIn", parent=BODY, spaceBefore=2, spaceAfter=3,
                        fontName="Body-Bold")
CAPTION = ParagraphStyle("LitCaption", fontName="Body", fontSize=8, leading=9.5,
                         alignment=TA_CENTER, spaceAfter=2)
REF = ParagraphStyle("LitRef", fontName="Body", fontSize=8, leading=9.6,
                     alignment=TA_JUSTIFY, leftIndent=14, firstLineIndent=-14,
                     spaceAfter=2)
REFTITLE = ParagraphStyle("LitRefTitle", parent=SECHEAD, spaceBefore=10,
                          spaceAfter=5)
BULLET = ParagraphStyle("LitBullet", fontName="Body", fontSize=10, leading=12,
                        alignment=TA_JUSTIFY, spaceAfter=1)


# ------------------------------------------------------------------- layout
class IEEEDoc(BaseDocTemplate):
    """Full-width title frame on page 1, two columns after that."""

    def __init__(self, filename):
        BaseDocTemplate.__init__(
            self, filename, pagesize=(PAGE_W, PAGE_H),
            leftMargin=MARGIN_L, rightMargin=MARGIN_R,
            topMargin=MARGIN_TOP, bottomMargin=MARGIN_BOT,
            title="YojanaBench Literature Review",
            author="YojanaBench authors",
            subject="Literature review: welfare-scheme decision reasoning")
        self._span_count = 0

    def build_templates(self, title_h):
        top = PAGE_H - MARGIN_TOP
        col_h = top - title_h - MARGIN_BOT
        first = [
            Frame(MARGIN_L, top - title_h, TEXT_W, title_h, id="title",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
            Frame(MARGIN_L, MARGIN_BOT, COL_W, col_h, id="lc",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
            Frame(MARGIN_L + COL_W + COL_GAP, MARGIN_BOT, COL_W, col_h, id="rc",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
        ]
        body = [
            Frame(MARGIN_L, MARGIN_BOT, COL_W, BODY_H, id="lc",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
            Frame(MARGIN_L + COL_W + COL_GAP, MARGIN_BOT, COL_W, BODY_H, id="rc",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
        ]
        self.addPageTemplates([
            PageTemplate(id="first", frames=first, onPage=self._page),
            PageTemplate(id="body", frames=body, onPage=self._page),
        ])

    def add_span_template(self, height):
        """Full-width frame of `height` at the top of a page + two columns below."""
        name = "span%d" % self._span_count
        self._span_count += 1
        top = PAGE_H - MARGIN_TOP
        col_h = top - height - MARGIN_BOT
        frames = [
            Frame(MARGIN_L, top - height, TEXT_W, height, id="wide",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
            Frame(MARGIN_L, MARGIN_BOT, COL_W, col_h, id="lc",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
            Frame(MARGIN_L + COL_W + COL_GAP, MARGIN_BOT, COL_W, col_h, id="rc",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
        ]
        self.addPageTemplates(
            [PageTemplate(id=name, frames=frames, onPage=self._page)])
        return name

    @staticmethod
    def _page(canvas, doc):
        canvas.saveState()
        canvas.setFont("Body", 8)
        canvas.setFillColor(colors.black)
        canvas.drawCentredString(PAGE_W / 2.0, 0.5 * inch_pt(), str(doc.page))
        canvas.restoreState()


def inch_pt():
    return 72.0


# ------------------------------------------------------------------ parsing
def strip_md(text):
    """Remove markdown emphasis for section/heading titles."""
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"`(.+?)`", r"\1", text)
    return text.strip()


def parse_review(md):
    """Split the review into (kind, payload) blocks."""
    lines = md.split("\n")
    blocks = []
    i = 0
    n = len(lines)

    def flush_paras(buf):
        if buf:
            blocks.append(("para", " ".join(x.strip() for x in buf).strip()))
            del buf[:]

    paras = []
    while i < n:
        line = lines[i]
        s = line.strip()

        if not s:
            flush_paras(paras)
            i += 1
            continue

        if s == "---":
            flush_paras(paras)
            i += 1
            continue

        if s.startswith("# "):
            flush_paras(paras)
            blocks.append(("title", strip_md(s[2:])))
            i += 1
            continue

        if s.startswith("## "):
            flush_paras(paras)
            blocks.append(("section", strip_md(s[3:])))
            i += 1
            continue

        if s.startswith("### "):
            flush_paras(paras)
            blocks.append(("subsection", strip_md(s[4:])))
            i += 1
            continue

        if s.startswith("|"):
            flush_paras(paras)
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                raw = lines[i].strip()
                cells = split_row(raw)
                if not all(re.fullmatch(r":?-{2,}:?", c.strip()) for c in cells):
                    rows.append(raw)
                i += 1
            if rows:
                blocks.append(("table", rows))
            continue

        if re.match(r"^\s*[-*] ", line):
            flush_paras(paras)
            items = []
            while i < n and re.match(r"^\s*[-*] ", lines[i]):
                items.append(strip_md(re.sub(r"^\s*[-*] ", "", lines[i])))
                i += 1
            blocks.append(("bullets", items))
            continue

        paras.append(s)
        i += 1

    flush_paras(paras)
    return blocks


# ------------------------------------------------------------------ builders
def build():
    md = open(MD, encoding="utf-8").read()
    blocks = parse_review(md)

    # ---- pull the front-matter abstract out of the opening paragraphs ----
    abstract_paras = []
    body_start = 0
    for idx, (kind, payload) in enumerate(blocks):
        if kind in ("section", "title"):
            continue
        if kind == "para" and not abstract_paras and payload.startswith("**Project:**"):
            body_start = idx + 1
            continue
        if kind == "para" and not abstract_paras:
            abstract_paras.append(payload)
            body_start = idx + 1
            continue
        if kind == "para":
            abstract_paras.append(payload)
            body_start = idx + 1
            continue
        break

    abstract_text = " ".join(abstract_paras).strip()
    abstract_text = re.sub(r"\*\*(.+?)\*\*", r"\1", abstract_text)
    abstract_text = re.sub(r"`(.+?)`", r"\1", abstract_text)

    doc = IEEEDoc(OUT)

    title_flow = [
        Paragraph(fmt("YojanaBench: A Literature Review of Open Benchmarks "
                         "for Welfare-Scheme Decision Reasoning"), TITLE),
        Paragraph(fmt("Related Work, Research Gaps, and the Position of "
                         "YojanaBench"), SUBTITLE),
    ]
    title_h = 0
    for f in title_flow:
        _, h = f.wrap(TEXT_W, 2000)
        title_h += h
    title_h += 6

    doc.build_templates(title_h)

    story = [
        NextPageTemplate("first"),
        *title_flow,
        Paragraph("<b>Abstract\u2014</b>%s" % fmt(abstract_text), ABSTRACT),
        Paragraph("<b>Index Terms\u2014</b>large language models, "
                  "retrieval-augmented generation, multi-agent systems, "
                  "neuro-symbolic reasoning, welfare schemes, Direct Benefit "
                  "Transfer, legal reasoning, benchmarks, India.", INDEXT),
    ]

    sec_no = 0
    sub_no = 0
    tab_no = 0
    in_refs = False
    started = False          # first real section forces the two-column body

    for kind, payload in blocks:
        if kind == "title":
            continue

        if kind == "section":
            title = re.sub(r"^\d+\.\s*", "", payload).strip()
            if title.strip().lower() == "references" or payload.strip().lower() == "10. references":
                in_refs = True
                sub_no = 0
                story.append(Spacer(1, 8))
                story.append(Paragraph(
                    small_caps("References", 10, 0.8), REFTITLE))
                continue
            if not started:
                started = True
            sec_no += 1
            sub_no = 0
            in_refs = False
            story.append(Spacer(1, 6))
            story.append(Paragraph(
                "%s. %s" % (roman(sec_no), small_caps(title, 10, 0.8)),
                SECHEAD))
            continue

        if kind == "subsection":
            sub_no += 1
            letter = chr(ord("A") + sub_no - 1)
            story.append(Paragraph(
                '<font face="Body">%s.</font> %s' % (letter, fmt(payload)),
                SUBHEAD))
            continue

        if kind == "para":
            text = payload
            if in_refs or re.match(r"^\[\d+\]", text):
                story.append(Paragraph(fmt(text), REF))
                continue
            # the survey-method bullet list and gap tables use lead-ins
            if text.startswith("**") and text.count("**") >= 2:
                lead_end = text.find("**", 2) + 2
                lead, rest = text[:lead_end], text[lead_end:]
                story.append(Paragraph(fmt(lead) + fmt(rest), BODY))
            else:
                story.append(Paragraph(fmt(text), BODY))
            continue

        if kind == "bullets":
            items = [ListItem(Paragraph(fmt(t), BULLET)) for t in payload]
            story.append(ListFlowable(items, bulletType="bullet",
                                      leftIndent=12, bulletFontSize=6,
                                      spaceBefore=2, spaceAfter=4))
            continue

        if kind == "table":
            rows = payload
            tab_no += 1
            label = "TABLE %s" % roman(tab_no)
            caption = TABLE_CAPTIONS.get(tab_no, "SUMMARY")
            col_table = build_table_sym(rows, COL_W)
            col_h = 0
            if col_table is not None:
                _, col_h = col_table.wrap(COL_W, 10000)
            if col_table is not None and col_h <= 400:
                # short table: flow inside the current column
                head = [Paragraph(fmt(label), CAPTION),
                        Paragraph(small_caps(caption, 8, 0.8), CAPTION),
                        Spacer(1, 3), col_table, Spacer(1, 6)]
                story.append(KeepTogether(head))
                continue
            # tall or wide table: full-width span at the top of a fresh page
            table = build_table_sym(rows, TEXT_W - 8)
            if table is None:
                continue
            _, h = table.wrap(TEXT_W - 8, 10000)
            span_h = min(h + 34, BODY_H - 40)
            span_name = doc.add_span_template(span_h)
            table.hAlign = "LEFT"
            story.append(NextPageTemplate(span_name))
            story.append(PageBreak())
            story.append(Paragraph(fmt(label), CAPTION))
            story.append(Paragraph(small_caps(caption, 8, 0.8), CAPTION))
            story.append(Spacer(1, 3))
            story.append(table)
            story.append(NextPageTemplate("body"))
            continue

    if not started:
        story.append(NextPageTemplate("body"))

    doc.build(story)
    size = os.path.getsize(OUT) // 1024
    print("wrote %s (%d KB)" % (OUT, size))


if __name__ == "__main__":
    build()
