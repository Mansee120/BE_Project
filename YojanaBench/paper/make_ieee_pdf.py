"""
make_ieee_pdf.py
----------------
Renders ``paper/YojanaBench_ieee.md`` into a two-column **IEEE-format** PDF
using reportlab.  No LaTeX toolchain is required.

The output follows the IEEE conference/paper conventions:

  * US Letter (8.5 x 11 in), Times New Roman 10 pt on 12 pt leading
  * two columns, 3.5 in wide, 0.25 in gutter, 0.625 in side margins
  * full-width title block on page 1; abstract and index terms in column 1
  * sections numbered with Roman numerals (centred, uppercase),
    subsections lettered (A., B., ...) and italic
  * table captions ABOVE the table as ``TABLE I`` + uppercase caption text
  * figure captions BELOW the figure as ``Fig. 1. ...``
  * wide figures span both columns at the top of a page (IEEE ``figure*``)
  * numbered references with a hanging indent

Usage:
    python paper/make_ieee_pdf.py
Outputs:
    paper/YojanaBench_ieee.pdf
    publish research paper/YojanaBench_ieee.pdf
"""
import os
import re
import shutil

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, KeepTogether, ListFlowable, ListItem, NextPageTemplate,
    PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle, XPreformatted,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.environ.get("YJ_PAPER_MD", os.path.join(ROOT, "paper", "YojanaBench_ieee.md"))
OUT_PAPER = os.environ.get("YJ_PAPER_OUT", os.path.join(ROOT, "paper", "YojanaBench_ieee.pdf"))
PUBLISH_DIR = os.environ.get("YJ_PUBLISH_DIR", os.path.join(ROOT, "publish research paper"))

# --------------------------------------------------------------------------
# IEEE page geometry (IEEEtran conference: 8.5x11in, 0.625in side margins,
# 0.25in gutter -> 3.5in columns; 0.75in top, 1.0in bottom)
# --------------------------------------------------------------------------
PAGE_W, PAGE_H = letter
MARGIN_L = MARGIN_R = 0.625 * inch
MARGIN_TOP = 0.75 * inch
MARGIN_BOT = 1.0 * inch
TEXT_W = PAGE_W - MARGIN_L - MARGIN_R          # 7.25 in
COL_GAP = 0.25 * inch
COL_W = (TEXT_W - COL_GAP) / 2                 # 3.5 in
BODY_H = PAGE_H - MARGIN_TOP - MARGIN_BOT

SHOW_PAGE_NUMBERS = True


# --------------------------------------------------------------------- fonts
def _first_existing(*paths):
    for p in paths:
        if p and os.path.exists(p):
            return p
    return None


def _mpl_font(name):
    import matplotlib
    return os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf", name)


def register_fonts():
    """Times New Roman for the body, Cambria for maths, Courier for code."""
    times = "C:/Windows/Fonts/times.ttf"
    timesb = "C:/Windows/Fonts/timesbd.ttf"
    timesi = "C:/Windows/Fonts/timesi.ttf"
    timesbi = "C:/Windows/Fonts/timesbi.ttf"
    if not os.path.exists(times):
        times = _mpl_font("DejaVuSerif.ttf")
        timesb = _mpl_font("DejaVuSerif-Bold.ttf")
        timesi = _mpl_font("DejaVuSerif-Italic.ttf")
        timesbi = _mpl_font("DejaVuSerif-BoldItalic.ttf")
    pdfmetrics.registerFont(TTFont("Body", times))
    pdfmetrics.registerFont(TTFont("Body-Bold", timesb))
    pdfmetrics.registerFont(TTFont("Body-Italic", timesi))
    pdfmetrics.registerFont(TTFont("Body-BoldItalic", timesbi))
    pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-Bold",
                                  italic="Body-Italic", boldItalic="Body-BoldItalic")

    # Math face: Cambria covers the full math glyph set (Times does not).
    math = _first_existing("C:/Windows/Fonts/cambria.ttc", _mpl_font("DejaVuSerif.ttf"))
    if math:
        try:
            pdfmetrics.registerFont(TTFont("Math", math, subfontIndex=0))
            pdfmetrics.registerFont(TTFont("Math-Bold", _first_existing(
                "C:/Windows/Fonts/cambriab.ttf", _mpl_font("DejaVuSerif-Bold.ttf"))))
            pdfmetrics.registerFont(TTFont("Math-Italic", _first_existing(
                "C:/Windows/Fonts/cambriai.ttf", _mpl_font("DejaVuSerif-Italic.ttf"))))
            pdfmetrics.registerFontFamily("Math", normal="Math", bold="Math-Bold",
                                          italic="Math-Italic", boldItalic="Math-Bold")
        except Exception:                                   # pragma: no cover
            pdfmetrics.registerFont(TTFont("Math", _mpl_font("DejaVuSerif.ttf")))

    mono = _first_existing("C:/Windows/Fonts/cour.ttf", _mpl_font("DejaVuSansMono.ttf"))
    pdfmetrics.registerFont(TTFont("Mono", mono))
    for bold in ("C:/Windows/Fonts/courbd.ttf",):
        if os.path.exists(bold):
            pdfmetrics.registerFont(TTFont("Mono-Bold", bold))


register_fonts()

S = getSampleStyleSheet()
TITLE = ParagraphStyle("Title", fontName="Body", fontSize=24, leading=28,
                        textColor=colors.black, alignment=TA_CENTER, spaceAfter=6)
AUTHOR = ParagraphStyle("Author", fontName="Body", fontSize=10.5, leading=13,
                         alignment=TA_CENTER, spaceAfter=1)
AFFIL = ParagraphStyle("Affil", fontName="Body", fontSize=9, leading=11,
                       alignment=TA_CENTER, spaceAfter=0)
EMAIL = ParagraphStyle("Email", fontName="Body-Italic", fontSize=9.5, leading=11.5,
                       alignment=TA_CENTER, spaceAfter=0)
GUIDE = ParagraphStyle("Guide", fontName="Body", fontSize=9.5, leading=11.5,
                       alignment=TA_CENTER, spaceBefore=4, spaceAfter=0)
DATE = ParagraphStyle("Date", fontName="Body", fontSize=10, leading=13,
                      alignment=TA_CENTER, spaceBefore=3, spaceAfter=0)

SECHEAD = ParagraphStyle("SecHead", fontName="Body", fontSize=10, leading=12,
                         alignment=TA_CENTER, spaceBefore=12, spaceAfter=6,
                         textColor=colors.black)
SUBHEAD = ParagraphStyle("SubHead", fontName="Body-Italic", fontSize=10, leading=12,
                         alignment=TA_LEFT, spaceBefore=8, spaceAfter=3)
BODY = ParagraphStyle("Body", fontName="Body", fontSize=10, leading=12,
                      alignment=TA_JUSTIFY, spaceAfter=0, firstLineIndent=0)
BODYI = ParagraphStyle("BodyIndent", parent=BODY, spaceBefore=2)
ABSTRACT = ParagraphStyle("Abstract", fontName="Body-BoldItalic", fontSize=9,
                           leading=11, alignment=TA_JUSTIFY, spaceAfter=3)
INDEXT = ParagraphStyle("IndexTerms", fontName="Body-Italic", fontSize=9,
                         leading=11, alignment=TA_JUSTIFY, spaceBefore=3, spaceAfter=8)
CAPTION = ParagraphStyle("Caption", fontName="Body", fontSize=8, leading=9.5,
                         alignment=TA_CENTER, spaceAfter=2)
FIGCAP = ParagraphStyle("FigCap", fontName="Body", fontSize=8, leading=9.5,
                         alignment=TA_LEFT, spaceBefore=3, spaceAfter=8)
TH = ParagraphStyle("TH", fontName="Body-Bold", fontSize=8, leading=9.6,
                     alignment=TA_LEFT, spaceAfter=0)
TD = ParagraphStyle("TD", fontName="Body", fontSize=8, leading=9.6,
                     alignment=TA_LEFT, spaceAfter=0)
BULLET = ParagraphStyle("Bullet", fontName="Body", fontSize=10, leading=12,
                         alignment=TA_JUSTIFY, spaceAfter=1)
CODE = ParagraphStyle("Code", fontName="Mono", fontSize=6, leading=7.6,
                       alignment=TA_LEFT, spaceBefore=3, spaceAfter=5,
                       leftIndent=4, rightIndent=4, backColor=colors.HexColor("#f4f4f4"),
                       borderPadding=3)
MATH = ParagraphStyle("Math", fontName="Math", fontSize=9, leading=11.5,
                       alignment=TA_LEFT, spaceBefore=3, spaceAfter=5, leftIndent=8)
REF = ParagraphStyle("Ref", fontName="Body", fontSize=7.4, leading=8.7,
                     alignment=TA_JUSTIFY, leftIndent=14, firstLineIndent=-14,
                     spaceAfter=1.0)
ACK = ParagraphStyle("Ack", fontName="Body-Italic", fontSize=8, leading=9.6,
                      alignment=TA_JUSTIFY, spaceAfter=2)
REFTITLE = ParagraphStyle("RefTitle", parent=SECHEAD, spaceBefore=10, spaceAfter=5)


# --------------------------------------------------------------- LaTeX maths
GREEK = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε",
    "zeta": "ζ", "eta": "η", "theta": "θ", "iota": "ι", "kappa": "κ",
    "lambda": "λ", "mu": "μ", "nu": "ν", "xi": "ξ", "pi": "π", "rho": "ρ",
    "sigma": "σ", "tau": "τ", "phi": "φ", "chi": "χ", "psi": "ψ", "omega": "ω",
    "Gamma": "Γ", "Delta": "Δ", "Theta": "Θ", "Lambda": "Λ", "Xi": "Ξ",
    "Pi": "Π", "Sigma": "Σ", "Phi": "Φ", "Psi": "Ψ", "Omega": "Ω",
}
SYMBOLS = {
    "notin": "∉", "subseteq": "⊆", "supseteq": "⊇", "neq": "≠", "approx": "≈",
    "equiv": "≡", "propto": "∝", "rightarrow": "→", "leftarrow": "←",
    "Rightarrow": "⇒", "Leftarrow": "⇐", "Leftrightarrow": "⇔", "iff": "⇔",
    "implies": "⇒", "models": "⊨", "land": "∧", "wedge": "∧", "lor": "∨",
    "vee": "∨", "lnot": "¬", "neg": "¬", "exists": "∃", "forall": "∀",
    "emptyset": "∅", "varnothing": "∅", "infty": "∞", "partial": "∂",
    "nabla": "∇", "perp": "⊥", "angle": "∠", "circ": "∘", "cdot": "·",
    "bullet": "·", "ldots": "…", "cdots": "…", "dots": "…", "prime": "′",
    "in": "∈", "subset": "⊂", "supset": "⊃", "cup": "∪", "cap": "∩",
    "times": "×", "div": "÷", "pm": "±", "mp": "∓", "leq": "≤", "le": "≤",
    "geq": "≥", "ge": "≥", "ne": "≠", "sim": "∼", "ll": "≪", "gg": "≫",
    "to": "→", "bot": "⊥", "top": "⊤", "star": "⋆", "oplus": "⊕",
}
BB = {"1": "1", "E": "E", "F": "F", "N": "N", "P": "P", "R": "R"}


def _brace_arg(s, i):
    """Return (content, index-after-closing-brace) for a {...} group at s[i]."""
    if i >= len(s) or s[i] != "{":
        return None, i
    depth = 0
    for j in range(i, len(s)):
        if s[j] == "{":
            depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
    return s[i + 1:], len(s)


def latex_to_markup(s):
    """Transliterate a LaTeX fragment into reportlab inline markup."""
    s = s.replace("\\\\", "\n")                       # line breaks handled earlier
    s = _escape(s)                                   # < > & are XML
    s = s.replace("&amp;", "\x02")                    # alignment tab sentinel
    s = re.sub(r"\\begin\{[a-z*]+\}|\\end\{[a-z*]+\}", "", s)
    s = re.sub(r"\\(left|right)(?![a-zA-Z])", "", s)
    s = s.replace("\\,", "&nbsp;").replace("\\;", "&nbsp;&nbsp;")
    s = s.replace("\\:", "&nbsp;").replace("\\!", "")
    s = s.replace("\\quad", "&nbsp;&nbsp;&nbsp;&nbsp;")
    s = s.replace("\\qquad", "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;")

    # \text{...} -> body font, other font commands -> inner content
    out = []
    i = 0
    while i < len(s):
        m = re.match(r"\\(text|mathrm|mathbf|mathit|operatorname|mathbb)\s*", s[i:])
        if m:
            cmd = m.group(1)
            content, i = _brace_arg(s, i + m.end())
            content = content or ""
            if cmd == "text":
                out.append('<font face="Body">%s</font>' % _escape(content))
            elif cmd == "mathbb":
                out.append("".join(BB.get(c, c) for c in content))
            else:
                out.append(content)
            continue
        out.append(s[i])
        i += 1
    s = "".join(out)

    # Greek + symbols (longest macro names first)
    s = re.sub(r"\\([a-zA-Z]+)",
               lambda m: GREEK.get(m.group(1)) or SYMBOLS.get(m.group(1)) or m.group(0), s)

    # sub/superscripts
    s = re.sub(r"\^\{([^{}]*)\}", r"<super>\1</super>", s)
    s = re.sub(r"_\{([^{}]*)\}", r"<sub>\1</sub>", s)
    s = re.sub(r"\^([A-Za-z0-9])", r"<super>\1</super>", s)
    s = re.sub(r"_([A-Za-z0-9])", r"<sub>\1</sub>", s)

    # escaped characters and remaining braces
    s = (s.replace("\\{", "{").replace("\\}", "}")
          .replace("\\%", "%").replace("\\&", "&").replace("\\_", "_")
          .replace("\\#", "#").replace("\\$", "$").replace("\\ ", " "))
    s = s.replace("{", "").replace("}", "")
    s = s.replace("\x02", "&nbsp;&nbsp;")
    return s


def _escape(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def small_caps(text, base=10.0, ratio=0.8):
    """Emulate IEEE small caps: lowercase letters become smaller capitals."""
    out = []
    for ch in text:
        if ch.islower():
            out.append('<font size="%.2f">%s</font>' % (base * ratio, ch.upper()))
        else:
            out.append(ch)
    return "".join(out)


# --------------------------------------------------------------- inline text
def inline(text):
    """Markdown inline -> reportlab markup (code, bold, italic, maths, links)."""
    tokens = []
    text = text.replace("\\$", "\x03")          # literal dollar, not maths

    def stash(markup):
        tokens.append(markup)
        return "\x01%d\x01" % (len(tokens) - 1)

    # maths first: its transliterator owns its own escaping
    text = re.sub(r"\$([^$]+)\$",
                  lambda m: stash('<font face="Math">%s</font>' % latex_to_markup(m.group(1))),
                  text)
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

    text = re.sub(r"\x01(\d+)\x01", restore, text)
    return text.replace("\x03", "$")


# ------------------------------------------------------------------ markdown
FRONT_RE = re.compile(r"^---\s*$")
FIG_RE = re.compile(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$")
TABCAP_RE = re.compile(r"^\*\*(TABLE\s+[IVXLC0-9]+)\*\*\s*$")
ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X",
         "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX"]


def parse_front_matter(lines):
    """Read a leading '---' YAML-ish block; return (meta, remaining lines)."""
    meta = {}
    if not lines or not FRONT_RE.match(lines[0].strip()):
        return meta, lines
    i = 1
    while i < len(lines):
        if FRONT_RE.match(lines[i].strip()):
            i += 1
            break
        ln = lines[i]
        if ":" in ln:
            k, v = ln.split(":", 1)
            meta[k.strip()] = v.strip().strip('"')
        i += 1
    return meta, lines[i:]


def roman(n):
    return ROMAN[n] if n < len(ROMAN) else str(n)


def is_table_row(line):
    s = line.strip()
    return s.startswith("|") and s.endswith("|") and len(s) > 1


def split_row(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _cell_words(cell):
    """Yield (word, is_math) pairs for width measurement."""
    for m in re.finditer(r"\$([^$]+)\$", cell):
        yield re.sub(r"\\[a-zA-Z]+", "x", m.group(1)), True
    plain = re.sub(r"\$[^$]+\$", " ", cell)
    plain = re.sub(r"[*`]", "", plain)
    for w in plain.split():
        yield w, False


def col_min_widths(header, body, ncol):
    """Minimum width of every column: its longest unbreakable word."""
    widths = []
    for i in range(ncol):
        cells = [header[i]] + [(r[i] if i < len(r) else "") for r in body]
        w = 1.0
        for c in cells:
            for word, is_math in _cell_words(c):
                if is_math:
                    w = max(w, pdfmetrics.stringWidth(word, "Math", 8))
                else:
                    w = max(w,
                            pdfmetrics.stringWidth(word, "Body-Bold", 8),
                            pdfmetrics.stringWidth(word, "Body", 8))
        widths.append(w + 7)
    return widths


def build_table(rows, avail, minw=None):
    grid = [split_row(r) for r in rows]
    header, body = grid[0], grid[2:]
    ncol = len(header)
    data = [[Paragraph(inline(c), TH) for c in header]]
    for r in body:
        r = (r + [""] * ncol)[:ncol]
        data.append([Paragraph(inline(c), TD) for c in r])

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
        ("LINEABOVE", (0, 0), (-1, 0), 0.9, colors.black),
        ("LINEBELOW", (0, 0), (-1, 0), 0.4, colors.black),
        ("LINEBELOW", (0, -1), (-1, -1), 0.9, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 2.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2),
    ]))
    return t


def resolve_figure(rel):
    """Locate a figure referenced from the markdown (paper/ relative)."""
    for cand in (os.path.join(ROOT, "paper", rel),
                 os.path.join(ROOT, rel),
                 os.path.join(ROOT, "paper", rel.replace(".pdf", ".png")),
                 os.path.join(ROOT, rel.replace(".pdf", ".png"))):
        if os.path.exists(cand):
            return cand
    return None


def image_size(path, max_w, max_h):
    from reportlab.lib.utils import ImageReader
    reader = ImageReader(path)
    iw, ih = reader.getSize()
    scale = min(max_w / iw, max_h / ih)
    return iw * scale, ih * scale, scale


def parse(md):
    """Return (front-matter, blocks) where a block is a tagged tuple."""
    lines = md.split("\n")
    meta, lines = parse_front_matter(lines)
    blocks = []
    i = 0
    n = len(lines)
    while i < n:
        raw = lines[i]
        s = raw.strip()

        if s.startswith("```"):
            i += 1
            buf = []
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            blocks.append(("code", "\n".join(buf)))
            continue

        if s == "---":
            i += 1
            continue

        m = FIG_RE.match(s)
        if m:
            blocks.append(("figure", m.group(1).strip(), m.group(2).strip()))
            i += 1
            continue

        m = TABCAP_RE.match(s)
        if m:
            cap = ""
            j = i + 1
            while j < n and not lines[j].strip():
                j += 1
            if j < n:
                cap = lines[j].strip()
                i = j
            blocks.append(("table", m.group(1), cap))
            i += 1
            continue

        if is_table_row(raw):
            rows = []
            while i < n and is_table_row(lines[i]):
                rows.append(lines[i])
                i += 1
            blocks.append(("tabledata", rows))
            continue

        if s.startswith("## "):
            blocks.append(("section", s[3:].strip()))
            i += 1
            continue

        if s.startswith("### "):
            blocks.append(("subsection", s[4:].strip()))
            i += 1
            continue

        if s.startswith("$$") and s.endswith("$$") and len(s) > 4:
            blocks.append(("math", s[2:-2].strip()))
            i += 1
            continue

        if s == "$$":
            buf = []
            i += 1
            while i < n and not lines[i].strip().startswith("$$"):
                buf.append(lines[i].strip())
                i += 1
            i += 1
            blocks.append(("math", "\n".join(buf)))
            continue

        if s.startswith("> "):
            blocks.append(("quote", s[2:].strip()))
            i += 1
            continue

        if re.match(r"^\s*[-*] ", raw):
            items = []
            while i < n and re.match(r"^\s*[-*] ", lines[i]):
                items.append(re.sub(r"^\s*[-*] ", "", lines[i]).strip())
                i += 1
            blocks.append(("bullets", items))
            continue

        if re.match(r"^\s*\d+\. ", raw):
            items = []
            while i < n and re.match(r"^\s*\d+\. ", lines[i]):
                items.append(re.sub(r"^\s*\d+\. ", "", lines[i]).strip())
                i += 1
            blocks.append(("numbers", items))
            continue

        if not s:
            i += 1
            continue

        blocks.append(("para", s))
        i += 1
    return meta, blocks


# ------------------------------------------------------------------- builder
class IEEEPaper(BaseDocTemplate):
    """Two-column IEEE layout with an optional full-width title block."""

    def __init__(self, filename, title="YojanaBench",
                 author="Mansi Patil, Prachi Landge, Shweta Nakhate, Om Bhavsar",
                 subject="Welfare-scheme decision reasoning benchmark", **kw):
        BaseDocTemplate.__init__(self, filename, pagesize=letter,
                                 leftMargin=MARGIN_L, rightMargin=MARGIN_R,
                                 topMargin=MARGIN_TOP, bottomMargin=MARGIN_BOT,
                                 title=title,
                                 author=author,
                                 subject=subject,
                                 **kw)
        self._span = 0

    def add_span_template(self, height):
        """Full-width frame at the top of a page + two columns below it."""
        self._span += 1
        name = "span%d" % self._span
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
        self.addPageTemplates([PageTemplate(id=name, frames=frames, onPage=self._page)])
        return name

    def add_first_template(self, title_h):
        top = PAGE_H - MARGIN_TOP
        col_h = top - title_h - MARGIN_BOT
        frames = [
            Frame(MARGIN_L, top - title_h, TEXT_W, title_h, id="title",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
            Frame(MARGIN_L, MARGIN_BOT, COL_W, col_h, id="lc",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
            Frame(MARGIN_L + COL_W + COL_GAP, MARGIN_BOT, COL_W, col_h, id="rc",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
        ]
        self.addPageTemplates([PageTemplate(id="first", frames=frames, onPage=self._page)])

    def add_body_template(self):
        frames = [
            Frame(MARGIN_L, MARGIN_BOT, COL_W, BODY_H, id="lc",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
            Frame(MARGIN_L + COL_W + COL_GAP, MARGIN_BOT, COL_W, BODY_H, id="rc",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
        ]
        self.addPageTemplates([PageTemplate(id="body", frames=frames, onPage=self._page)])

    def _page(self, canvas, doc):
        canvas.saveState()
        if SHOW_PAGE_NUMBERS:
            canvas.setFont("Body", 8)
            canvas.setFillColor(colors.black)
            canvas.drawCentredString(PAGE_W / 2.0, 0.5 * inch, str(doc.page))
        canvas.restoreState()


def merge_tables(blocks):
    """Fold a 'table' caption block and its 'tabledata' block into one item."""
    merged = []
    i = 0
    while i < len(blocks):
        b = blocks[i]
        if b[0] == "table":
            rows = []
            if i + 1 < len(blocks) and blocks[i + 1][0] == "tabledata":
                rows = blocks[i + 1][1]
                i += 1
            merged.append(("tablefull", b[1], b[2], rows))
            i += 1
            continue
        merged.append(b)
        i += 1
    return merged


def affil_lines(meta):
    return [meta[key].strip() for key in ("affiliation", "institution", "location")
            if meta.get(key, "").strip()]


def guide_flow(meta):
    if not meta.get("guide"):
        return []
    lines = ["Project Guide: <b>%s</b>" % inline(meta["guide"])]
    lines.extend(inline(v) for v in affil_lines(meta))
    return [Paragraph("<br/>".join(lines), GUIDE)]


def author_flow(meta):
    """Render author blocks matching the reference: name, dept, college, city, e-mail."""
    raw = meta.get("authors", "")
    entries = [e.strip() for e in raw.split(";") if e.strip()]
    if not entries:
        return guide_flow(meta)
    if len(entries) == 1:
        out = [Paragraph(inline(raw), AUTHOR)]
        out.extend(Paragraph(inline(v), AFFIL) for v in affil_lines(meta))
        if meta.get("email"):
            out.append(Paragraph(inline(meta["email"]), EMAIL))
        return out + guide_flow(meta)

    cells = []
    for entry in entries:
        name, email = (entry.split("|", 1) + [""])[:2]
        cell = [Paragraph("<b>%s</b>" % inline(name.strip()), AUTHOR)]
        cell.extend(Paragraph(inline(v), AFFIL) for v in affil_lines(meta))
        if email.strip():
            cell.append(Paragraph(inline(email.strip()), EMAIL))
        cells.append(cell)

    rows = []
    for i in range(0, len(cells), 2):
        row = cells[i:i + 2]
        if len(row) == 1:
            row.append("")
        rows.append(row)
    grid = Table(rows, colWidths=[TEXT_W / 2.0] * 2, hAlign="CENTER")
    grid.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    return [grid] + guide_flow(meta)


def build():
    md = open(MD, encoding="utf-8").read()
    meta, blocks = parse(md)
    blocks = merge_tables(blocks)

    meta_authors = "; ".join(
        e.split("|", 1)[0].strip()
        for e in meta.get("authors", "").split(";") if e.strip()
    )
    doc = IEEEPaper(
        OUT_PAPER,
        title=meta.get("title", "YojanaBench"),
        author=meta_authors or "Mansi Patil, Prachi Landge, Shweta Nakhate, Om Bhavsar",
        subject=meta.get("subject", "Welfare-scheme decision reasoning benchmark"),
    )

    # ---- title block -----------------------------------------------------
    title_flow = [Paragraph(inline(meta.get("title", "")), TITLE)]
    title_flow.extend(author_flow(meta))
    if meta.get("date"):
        title_flow.append(Paragraph(inline(meta["date"]), DATE))
    title_flow.append(Spacer(1, 10))

    title_h = 0
    for f in title_flow:
        _, h = f.wrap(TEXT_W, 2000)
        title_h += h
    title_h += 4

    # ---- measure the spanning items (wide figures and wide tables) --------
    # NOTE: reportlab reports PNG sizes in *pixels*, while COL_W is in points.
    # A sibling PDF carries the true point size, so prefer it for the test.
    def natural_size(path):
        if path.lower().endswith(".png") and os.path.exists(path[:-4] + ".pdf"):
            with open(path[:-4] + ".pdf", "rb") as fh:
                data = fh.read(1 << 20)
            m = re.search(rb"/MediaBox\s*\[\s*([\d.\-]+)\s+([\d.\-]+)\s+"
                          rb"([\d.\-]+)\s+([\d.\-]+)\s*\]", data)
            if m:
                x0, y0, x1, y1 = (float(g) for g in m.groups())
                return (x1 - x0, y1 - y0)
        from reportlab.lib.utils import ImageReader
        return ImageReader(path).getSize()

    spans = {}          # id(block) -> dict(kind, height, payload)
    for b in blocks:
        if b[0] == "figure":
            path = resolve_figure(b[2])
            if not path:
                raise SystemExit("missing figure: %s" % b[2])
            nat_w, nat_h = natural_size(path)
            w, h, _ = image_size(path, TEXT_W, 4.6 * inch)
            cap = Paragraph(inline(b[1]), FIGCAP)
            _, ch = cap.wrap(TEXT_W, 200)
            if nat_w > COL_W:                    # too wide for a single column
                spans[id(b)] = {"kind": "figure", "path": path, "w": w, "h": h,
                                "caption": b[1], "cap_h": ch}
        elif b[0] == "tablefull" and b[3]:
            grid = [split_row(r) for r in b[3]]
            header, body = grid[0], grid[2:]
            minw = col_min_widths(header, body, len(header))
            if sum(minw) > COL_W:              # cannot fit in one column
                t = build_table(b[3], TEXT_W, minw)
                _, th = t.wrap(TEXT_W, 10000)
                cap = Paragraph(small_caps(b[2], 8, 0.8), CAPTION)
                _, ch = cap.wrap(TEXT_W, 200)
                # a spanning table taller than one page cannot use a span
                # template (it would leave a negative-height column frame),
                # so fall back to a column table that flows across columns.
                if th + ch + 10 <= PAGE_H - MARGIN_TOP - MARGIN_BOT:
                    spans[id(b)] = {"kind": "table", "table": t, "h": th,
                                    "caption": b[2], "cap_h": ch}

    # Template order matters: pageTemplates[0] is used for page 1, so the
    # title template must be registered first.
    doc.add_first_template(title_h)
    doc.add_body_template()
    span_templates = {}
    for key, s in spans.items():
        span_templates[key] = doc.add_span_template(s["h"] + s["cap_h"] + 10)

    # ---- build the story -------------------------------------------------
    story = list(title_flow)
    story.append(NextPageTemplate("body"))

    sec_no = 0
    sub_no = 0
    tab_no = 0
    in_refs = False
    in_ack = False
    UNNUMBERED = {"references", "acknowledgment", "acknowledgement"}

    for b in blocks:
        kind = b[0]

        if kind == "section":
            title = b[1]
            m = re.match(r"^Appendix\s+([A-Z])\s*:\s*(.*)$", title)
            if m:
                sub_no = 0
                story.append(Spacer(1, 6))
                story.append(Paragraph("Appendix %s: %s"
                                       % (m.group(1), small_caps(m.group(2), 10, 0.8)),
                                       SECHEAD))
                continue
            if title.strip().lower() in UNNUMBERED:
                in_refs = title.strip().lower() == "references"
                in_ack = not in_refs
                sub_no = 0
                story.append(Spacer(1, 8))
                story.append(Paragraph(small_caps(title.strip(), 10, 0.8), REFTITLE))
                continue
            sec_no += 1
            sub_no = 0
            in_refs = False
            in_ack = False
            story.append(Spacer(1, 8))
            story.append(Paragraph("%s. %s" % (roman(sec_no), small_caps(title, 10, 0.8)),
                                   SECHEAD))
            continue

        if kind == "subsection":
            sub_no += 1
            letter = chr(ord("A") + (sub_no - 1))
            story.append(Paragraph('<font face="Body">%s.</font> %s' % (letter, inline(b[1])),
                                   SUBHEAD))
            continue

        if kind == "para":
            text = b[1]
            if text.startswith("**Abstract—**"):
                rest = text[len("**Abstract—**"):].strip()
                story.append(Paragraph("<b>Abstract—</b>%s" % inline(rest), ABSTRACT))
                continue
            if text.startswith("**Index Terms—**"):
                rest = text[len("**Index Terms—**"):].strip()
                story.append(Paragraph("<b>Index Terms—</b>%s" % inline(rest), INDEXT))
                continue
            if in_refs:
                text = re.sub(r"^(\[\d+\])\s*@[A-Za-z0-9_]+:\s*", r"\1 ", text)
                story.append(Paragraph(inline(text), REF))
                continue
            if in_ack:
                story.append(Paragraph(inline(text), ACK))
                continue
            story.append(Paragraph(inline(text), BODY))
            continue

        if kind == "quote":
            story.append(Paragraph(inline(b[1]), BODYI))
            continue

        if kind == "bullets":
            items = [ListItem(Paragraph(inline(t), BULLET)) for t in b[1]]
            story.append(ListFlowable(items, bulletType="bullet", leftIndent=12,
                                      bulletFontSize=6, spaceBefore=2, spaceAfter=4))
            continue

        if kind == "numbers":
            items = [ListItem(Paragraph(inline(t), BULLET)) for t in b[1]]
            story.append(ListFlowable(items, bulletType="1", leftIndent=14,
                                      bulletFontSize=8, spaceBefore=2, spaceAfter=4))
            continue

        if kind == "code":
            story.append(XPreformatted(b[1], CODE))
            continue

        if kind == "math":
            story.extend(math_flowables(b[1]))
            continue

        if kind == "tablefull":
            label, cap, rows = b[1], b[2], b[3]
            tab_no += 1
            label = "TABLE %s" % roman(tab_no)     # numbered in order of appearance
            if id(b) in spans:
                s = spans[id(b)]
                story.append(NextPageTemplate(span_templates[id(b)]))
                story.append(PageBreak())
                story.append(Paragraph(inline(label), CAPTION))
                story.append(Paragraph(small_caps(cap, 8, 0.8), CAPTION))
                story.append(Spacer(1, 3))
                story.append(s["table"])
                story.append(NextPageTemplate("body"))
            else:
                head = []
                if cap:
                    head.append(Paragraph(inline(label), CAPTION))
                    head.append(Paragraph(small_caps(cap, 8, 0.8), CAPTION))
                    head.append(Spacer(1, 3))
                head.append(build_table(rows, COL_W))
                head.append(Spacer(1, 8))
                story.append(KeepTogether(head))
            continue

        if kind == "figure":
            path = resolve_figure(b[2])
            if not path:
                raise SystemExit("missing figure: %s" % b[2])
            caption = Paragraph(inline(b[1]), FIGCAP)
            if id(b) in spans:
                s = spans[id(b)]
                from reportlab.platypus import Image as RLImage
                img = RLImage(path)
                img.drawWidth, img.drawHeight = s["w"], s["h"]
                img.hAlign = "CENTER"
                story.append(NextPageTemplate(span_templates[id(b)]))
                story.append(PageBreak())
                story.append(img)
                story.append(caption)
                story.append(NextPageTemplate("body"))
            else:
                w, h, _ = image_size(path, COL_W, 4.0 * inch)
                from reportlab.platypus import Image as RLImage
                img = RLImage(path)
                img.drawWidth, img.drawHeight = w, h
                img.hAlign = "CENTER"
                story.append(KeepTogether([img, caption]))
            continue

    doc.build(story)
    print("wrote", OUT_PAPER, os.path.getsize(OUT_PAPER) // 1024, "KB")

    os.makedirs(PUBLISH_DIR, exist_ok=True)
    dest = os.path.join(PUBLISH_DIR, os.path.basename(OUT_PAPER))
    shutil.copy2(OUT_PAPER, dest)
    print("wrote", dest, os.path.getsize(dest) // 1024, "KB")


def math_flowables(src):
    """Render a LaTeX display-math block as reportlab flowables."""
    src = src.strip()
    lines = src.split("\\\\")
    if len(lines) == 1:
        lines = src.split("\n")
    out = []
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        ln = re.sub(r"\\begin\{[a-z*]+\}|\\end\{[a-z*]+\}", "", ln).strip()
        if not ln:
            continue
        out.append(Paragraph('<font face="Math">%s</font>' % latex_to_markup(ln), MATH))
    return out


if __name__ == "__main__":
    build()
