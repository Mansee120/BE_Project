"""
make_ieee_tex.py
----------------
Converts ``paper/YojanaBench_ieee.md`` into an **IEEEtran** LaTeX source file
(``paper/YojanaBench_ieee.tex``) that can be compiled with

    pdflatex -interaction=nonstopmode YojanaBench_ieee.tex
    pdflatex -interaction=nonstopmode YojanaBench_ieee.tex

The markdown file is the single source of truth; ``make_ieee_pdf.py`` renders
the same content with reportlab so a PDF is available even on machines with
no LaTeX toolchain installed.

Usage:
    python paper/make_ieee_tex.py
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(ROOT, "paper", "YojanaBench_ieee.md")
OUT_TEX = os.path.join(ROOT, "paper", "YojanaBench_ieee.tex")

DOCCLASS = "journal"            # "conference" or "journal" (venue: IEEE T-TS)
TABLE_FONT_SIZE = 8               # \\footnotesize
COL_W_PT = 252.0                  # 3.5 in column of IEEEtran
TEXT_W_PT = 516.0                 # 7.25 in text block

# ---------------------------------------------------------------------------
# LaTeX escaping
# ---------------------------------------------------------------------------
SPECIALS = [
    ("\\", r"\textbackslash{}"),
    ("&", r"\&"),
    ("%", r"\%"),
    ("$", r"\$"),
    ("#", r"\#"),
    ("_", r"\_"),
    ("{", r"\{"),
    ("}", r"\}"),
    ("~", r"\textasciitilde{}"),
    ("^", r"\textasciicircum{}"),
]

UNICODE = {
    "\u2013": "--", "\u2014": "---", "\u2018": "`", "\u2019": "'",
    "\u201c": "``", "\u201d": "''", "\u2026": r"\ldots{}",
    "\u2265": r"$\geq$", "\u2264": r"$\leq$", "\u2260": r"$\neq$",
    "\u0394": r"$\Delta$", "\u2212": r"$-$", "\u00d7": r"$\times$",
    "\u00b1": r"$\pm$", "\u221a": r"$\sqrt{}$", "\u2192": r"$\rightarrow$",
    "\u20b9": "Rs.\\,", "\u20ac": r"\euro{}", "\u00a3": r"\pounds{}",
    "\u00b0": r"$^{\circ}$", "\u2022": r"$\bullet$",
    "\u27e8": r"$\langle$", "\u27e9": r"$\rangle$",
    "\u2261": r"$\equiv$", "\u2208": r"$\in$", "\u2209": r"$\notin$",
    "\u2205": r"$\emptyset$", "\u221e": r"$\infty$",
    "\u00ac": r"\textasciiacute{}", "\u00b7": r"$\cdot$",
}


def tex_escape(text):
    """Escape a plain-text run for LaTeX."""
    for ch, rep in UNICODE.items():
        text = text.replace(ch, rep)
    for ch, rep in SPECIALS:
        text = text.replace(ch, rep)
    text = text.replace("<", r"\textless{}").replace(">", r"\textgreater{}")
    return text


# ---------------------------------------------------------------------------
# Markdown -> LaTeX inline conversion
# ---------------------------------------------------------------------------
class Inline:
    """Convert markdown inline markup into LaTeX, protecting maths and code."""

    def __init__(self, cite_map=None):
        self.cite_map = cite_map or {}
        self.buf = []

    def convert(self, text):
        self.buf = []
        text = re.sub(r"\$([^$]+)\$", self._stash_math, text)
        text = re.sub(r"`([^`]+)`", self._stash_code, text)
        text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", self._stash_link, text)
        text = re.sub(r"\*\*([^*]+)\*\*", self._stash_bold, text)
        text = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", self._stash_italic, text)
        text = tex_escape(text)
        text = re.sub(r"\[(\d+)\]", self._cite, text)
        return self._restore(text)

    # -- individual handlers ------------------------------------------------
    def _stash_math(self, m):
        return self._stash("$%s$" % m.group(1))

    def _stash_code(self, m):
        return self._stash(r"\texttt{%s}" % tex_escape(m.group(1)))

    def _stash_link(self, m):
        return self._stash(r"\href{%s}{%s}" % (m.group(2), tex_escape(m.group(1))))

    def _stash_bold(self, m):
        return self._stash(r"\textbf{%s}" % tex_escape(m.group(1)))

    def _stash_italic(self, m):
        return self._stash(r"\emph{%s}" % tex_escape(m.group(1)))

    def _cite(self, m):
        n = int(m.group(1))
        key = self.cite_map.get(n)
        return r"\cite{%s}" % key if key else "[%d]" % n

    # -- stash plumbing ----------------------------------------------------
    def _stash(self, markup):
        self.buf.append(markup)
        return "\x01%d\x01" % (len(self.buf) - 1)

    def _restore(self, text):
        def repl(m):
            return self.buf[int(m.group(1))]
        return re.sub(r"\x01(\d+)\x01", repl, text)


# ---------------------------------------------------------------------------
# Markdown block parsing (mirrors make_ieee_pdf.py)
# ---------------------------------------------------------------------------
FRONT_RE = re.compile(r"^---\s*$")
FIG_RE = re.compile(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$")
TABCAP_RE = re.compile(r"^\*\*(TABLE\s+[IVXLC0-9]+)\*\*\s*$")


def parse_front_matter(lines):
    meta = {}
    if not lines or not FRONT_RE.match(lines[0].strip()):
        return meta, lines
    i = 1
    while i < len(lines):
        if FRONT_RE.match(lines[i].strip()):
            i += 1
            break
        if ":" in lines[i]:
            k, v = lines[i].split(":", 1)
            meta[k.strip()] = v.strip().strip('"')
        i += 1
    return meta, lines[i:]


def is_table_row(line):
    s = line.strip()
    return s.startswith("|") and s.endswith("|") and len(s) > 1


def split_row(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def parse(md):
    lines = md.split("\n")
    meta, lines = parse_front_matter(lines)
    blocks = []
    i, n = 0, len(lines)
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
                buf.append(lines[i].rstrip())
                i += 1
            i += 1
            blocks.append(("math", "\n".join(buf)))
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

    # fold table captions with their data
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
    return meta, merged


# ---------------------------------------------------------------------------
# Font metrics (Times New Roman) so table span decisions match the PDF
# ---------------------------------------------------------------------------
def _times_metrics():
    """Return {char: advance width} for Times New Roman regular and bold."""
    try:
        from fontTools.ttLib import TTFont
    except ImportError:
        return None
    out = {}
    for key, path in (("Body", r"C:\Windows\Fonts\times.ttf"),
                      ("Body-Bold", r"C:\Windows\Fonts\timesbd.ttf")):
        if not os.path.exists(path):
            return None
        font = TTFont(path)
        upm = font["head"].unitsPerEm
        hmtx = font["hmtx"]
        cmap = font.getBestCmap()
        widths = {}
        for cp, name in cmap.items():
            try:
                widths[chr(cp)] = hmtx[name][0] / upm
            except KeyError:
                pass
        out[key] = widths
    return out


METRICS = _times_metrics()


def text_width(s, size, bold=False):
    """Width of `s` in points at `size`, or None if metrics are unavailable."""
    if METRICS is None:
        return size * 0.5 * len(s)
    table = METRICS["Body-Bold" if bold else "Body"]
    return size * sum(table.get(ch, 0.5) for ch in s)


def longest_word(cell):
    plain = re.sub(r"\$[^$]*\$", " ", cell)
    plain = re.sub(r"[*`]", "", plain)
    return max(plain.split(), key=len) if plain.split() else ""


def image_dims(path):
    """Point size of a figure: the PDF MediaBox when a PDF exists, else PNG pixels."""
    if path.lower().endswith(".png"):
        pdf = path[:-4] + ".pdf"
        if os.path.exists(pdf):
            with open(pdf, "rb") as fh:
                data = fh.read(1 << 20)
            m = re.search(rb"/MediaBox\s*\[\s*([\d.\-]+)\s+([\d.\-]+)\s+"
                          rb"([\d.\-]+)\s+([\d.\-]+)\s*\]", data)
            if m:
                x0, y0, x1, y1 = (float(g) for g in m.groups())
                return (x1 - x0, y1 - y0)
        with open(path, "rb") as fh:
            head = fh.read(24)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            return (int.from_bytes(head[16:20], "big"),
                    int.from_bytes(head[20:24], "big"))
    with open(path, "rb") as fh:
        data = fh.read(1 << 20)
    m = re.search(rb"/MediaBox\s*\[\s*([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s*\]", data)
    if m:
        x0, y0, x1, y1 = (float(g) for g in m.groups())
        return (x1 - x0, y1 - y0)
    return (1000.0, 500.0)


def table_min_widths(rows, size=TABLE_FONT_SIZE):
    grid = [split_row(r) for r in rows]
    header, body = grid[0], grid[2:]
    ncol = len(header)
    widths = []
    for i in range(ncol):
        cells = [header[i]] + [(r[i] if i < len(r) else "") for r in body]
        w = 1.0
        for c in cells:
            word = longest_word(c)
            if not word:
                continue
            w = max(w, text_width(word, size, bold=True), text_width(word, size))
        widths.append(w + 7.0)
    return widths


# ---------------------------------------------------------------------------
# LaTeX emission helpers
# ---------------------------------------------------------------------------
def col_spec(header, body, ncol):
    """Choose 'l'/'c'/'r' per column from the cell content."""
    spec = []
    for i in range(ncol):
        cells = [header[i]] + [(r[i] if i < len(r) else "") for r in body]
        numeric = 0
        for c in cells:
            s = re.sub(r"\$[^$]*\$", "", c).strip()
            if s and re.match(r"^[0-9.\-+–—~<>=%()/ ]+$", s):
                numeric += 1
        if numeric >= max(1, len(cells) - 1):
            spec.append("r")
        else:
            spec.append("l")
    return "".join(spec)


def emit_table(rows, conv, label, caption):
    grid = [split_row(r) for r in rows]
    header, body = grid[0], grid[2:]
    ncol = len(header)
    minw = table_min_widths(rows)
    # A table* floats and cannot break across pages in IEEEtran, so a tall
    # wide table would overflow: keep it in a column where it can split.
    wide = sum(minw) > COL_W_PT and len(body) <= 24
    env = "table*" if wide else "table"

    out = ["\\begin{%s}[t]" % env]
    out.append("  \\caption{%s}" % conv.convert(caption))
    out.append("  \\label{tab:%s}" % label)
    out.append("  \\centering")
    out.append("  \\footnotesize")
    out.append("  \\begin{tabular}{%s}" % col_spec(header, body, ncol))
    out.append("    \\toprule")
    out.append("    " + " & ".join(conv.convert(c) for c in header) + " \\\\")
    out.append("    \\midrule")
    for r in body:
        r = (r + [""] * ncol)[:ncol]
        out.append("    " + " & ".join(conv.convert(c) for c in r) + " \\\\")
    out.append("    \\bottomrule")
    out.append("  \\end{tabular}")
    out.append("\\end{%s}" % env)
    return "\n".join(out)


def emit_figure(caption, path, label, wide, conv):
    cap = re.sub(r"^Fig\.\s*\d+\.\s*", "", caption)
    env = "figure*" if wide else "figure"
    if path.lower().endswith(".png"):
        path = path[:-4] + ".pdf"
    out = ["\\begin{%s}[t]" % env]
    out.append("  \\centering")
    out.append("  \\includegraphics[width=%s]{%s}"
               % ("\\textwidth" if wide else "\\columnwidth", path))
    out.append("  \\caption{%s}" % conv.convert(cap))
    out.append("  \\label{fig:%s}" % label)
    out.append("\\end{%s}" % env)
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Main conversion
# ---------------------------------------------------------------------------
def build():
    md = open(MD, encoding="utf-8").read()
    meta, blocks = parse(md)

    # ---- reference list: number -> bibtex key ----------------------------
    cite_map = {}
    refs = []
    in_refs = False
    for b in blocks:
        if b[0] == "section":
            in_refs = b[1].strip().lower() == "references"
            continue
        if in_refs and b[0] == "para":
            m = re.match(r"^\[(\d+)\]\s*@([A-Za-z0-9_]+):\s*(.*)$", b[1])
            if m:
                cite_map[int(m.group(1))] = m.group(2)
                refs.append((m.group(2), m.group(3)))

    conv = Inline(cite_map)

    # ---- figure span decisions (same rule as the PDF renderer) ------------
    fig_wide = {}
    for b in blocks:
        if b[0] != "figure":
            continue
        path = None
        for cand in (os.path.join(ROOT, "paper", b[2]),
                     os.path.join(ROOT, b[2]),
                     os.path.join(ROOT, "paper", b[2].replace(".pdf", ".png"))):
            if os.path.exists(cand):
                path = cand
                break
        if path is None:
            raise SystemExit("missing figure: %s" % b[2])
        iw, ih = image_dims(path)
        fig_wide[id(b)] = iw > COL_W_PT      # same rule as the PDF renderer

    L = []
    L.append("%" + "=" * 74)
    L.append("% YojanaBench -- IEEE submission source (generated file).")
    L.append("% Generated by paper/make_ieee_tex.py from paper/YojanaBench_ieee.md")
    L.append("% Do not edit by hand: edit the markdown and regenerate.")
    L.append("%" + "=" * 74)
    L.append("\\documentclass[%s,letterpaper]{IEEEtran}" % DOCCLASS)
    L.append("\\usepackage{amsmath}")
    L.append("\\usepackage{amssymb}")
    L.append("\\usepackage{booktabs}")
    L.append("\\usepackage{graphicx}")
    L.append("\\usepackage{array}")
    L.append("\\usepackage[hidelinks]{hyperref}")
    L.append("\\usepackage{balance}")
    L.append("")
    L.append("\\title{%s}" % conv.convert(meta.get("title", "")))
    raw_authors = meta.get("authors", "")
    authors = conv.convert(raw_authors).strip()
    affil_details = [conv.convert(meta.get(key, "")).strip()
                     for key in ("affiliation", "institution", "location")]
    affil_details = [v for v in affil_details if v]
    affil = " \\\\ ".join(affil_details)
    email = conv.convert(meta.get("email", "")).strip()
    entries = [e.strip() for e in raw_authors.split(";") if e.strip()]
    guide = conv.convert(meta.get("guide", "")).strip()
    guide_block = ""
    if guide:
        guide_block = ("\\IEEEauthorblockN{Project Guide: \\textbf{%s}}" % guide)
        if affil:
            guide_block += "\n\\IEEEauthorblockA{%s}" % affil
    if len(entries) > 1:
        author_blocks = []
        for entry in entries:
            name, mail = (entry.split("|", 1) + [""])[:2]
            block = ["\\IEEEauthorblockN{%s}" % conv.convert(name.strip())]
            details = list(affil_details)
            if mail.strip():
                details.append("\\texttt{%s}" % conv.convert(mail.strip()))
            if details:
                block.append("\\IEEEauthorblockA{%s}" % " \\\\ ".join(details))
            author_blocks.append("\n".join(block))
        if guide_block:
            author_blocks.append(guide_block)
        L.append("\\author{%s}" % "\n\\and\n".join(author_blocks))
    elif authors or affil or email or guide:
        L.append("\\author{")
        if authors:
            L.append("\\IEEEauthorblockN{%s}" % authors)
        if affil:
            L.append("\\IEEEauthorblockA{%s}" % affil)
        if email:
            L.append("\\IEEEauthorblockA{\\texttt{%s}}" % email)
        if guide_block:
            L.append("\\and")
            L.append(guide_block)
        L.append("}")
    else:
        L.append("\\author{}")
    if meta.get("date"):
        L.append("\\date{%s}" % conv.convert(meta["date"]))
    L.append("")
    L.append("\\begin{document}")
    L.append("\\maketitle")
    L.append("")

    sec_no = 0
    sub_no = 0
    in_refs = False
    in_ack = False
    appendix_started = False
    tab_no = 0
    fig_no = 0
    abstract_done = False

    for b in blocks:
        kind = b[0]

        if kind == "section":
            title = b[1]
            low = title.strip().lower()
            m = re.match(r"^Appendix\s+([A-Z])\s*:\s*(.*)$", title)
            if m:
                if not appendix_started:
                    L.append("\\appendices")
                    appendix_started = True
                L.append("\\section{%s}" % m.group(2))
                continue
            if low == "references":
                in_refs = True
                continue
            if low in ("acknowledgment", "acknowledgement"):
                in_ack = True
                L.append("\\section*{Acknowledgment}")
                continue
            sec_no += 1
            L.append("\\section{%s}" % title)
            continue

        if kind == "subsection":
            L.append("\\subsection{%s}" % conv.convert(b[1]))
            continue

        if kind == "para":
            text = b[1]
            if text.startswith("**Abstract—**"):
                L.append("\\begin{abstract}")
                L.append(conv.convert(text[len("**Abstract—**"):].strip()))
                L.append("\\end{abstract}")
                abstract_done = True
                continue
            if text.startswith("**Index Terms—**"):
                L.append("\\begin{IEEEkeywords}")
                L.append(conv.convert(text[len("**Index Terms—**"):].strip()))
                L.append("\\end{IEEEkeywords}")
                continue
            if in_refs or in_ack:
                continue
            L.append(conv.convert(text))
            L.append("")
            continue

        if kind == "bullets":
            L.append("\\begin{itemize}")
            for t in b[1]:
                L.append("  \\item %s" % conv.convert(t))
            L.append("\\end{itemize}")
            continue

        if kind == "numbers":
            L.append("\\begin{enumerate}")
            for t in b[1]:
                L.append("  \\item %s" % conv.convert(t))
            L.append("\\end{enumerate}")
            continue

        if kind == "code":
            body = b[1]
            body = body.replace("\\end{verbatim}", "\\end{verbatimi}")
            L.append("\\begin{verbatim}")
            L.append(body)
            L.append("\\end{verbatim}")
            continue

        if kind == "math":
            L.append("\\[")
            L.append(b[1].strip())
            L.append("\\]")
            continue

        if kind == "tablefull":
            tab_no += 1
            L.append(emit_table(b[3], conv, str(tab_no), b[2]))
            L.append("")
            continue

        if kind == "figure":
            fig_no += 1
            L.append(emit_figure(b[1], b[2], str(fig_no), fig_wide[id(b)], conv))
            L.append("")
            continue

    # ---- bibliography ----------------------------------------------------
    L.append("\\begin{thebibliography}{99}")
    for key, text in refs:
        L.append("\\bibitem{%s} %s" % (key, conv.convert(text)))
    L.append("\\end{thebibliography}")
    L.append("")
    L.append("\\balance")
    L.append("\\end{document}")

    src = "\n".join(L) + "\n"
    with open(OUT_TEX, "w", encoding="utf-8") as fh:
        fh.write(src)
    print("wrote", OUT_TEX, os.path.getsize(OUT_TEX) // 1024, "KB",
          "(%d refs, %d tables, %d figures)" % (len(refs), tab_no, fig_no))

    publish_dir = os.path.join(ROOT, "publish research paper")
    if os.path.isdir(publish_dir):
        dest = os.path.join(publish_dir, "YojanaBench_ieee.tex")
        with open(dest, "w", encoding="utf-8") as fh:
            fh.write(src)
        print("wrote", dest)


if __name__ == "__main__":
    build()
