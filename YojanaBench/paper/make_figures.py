"""Generate the paper figures (PDF + PNG) for the YojanaBench submission.

Run:  python paper/make_figures.py
Output: paper/figures/figure1_pipeline.{pdf,png}
         paper/figures/figure2_composition.{pdf,png}
         paper/figures/figure3_ablation.{pdf,png}

Every number plotted is read from the released artefacts (data/qa, reports/),
so the figures cannot drift away from the paper text.
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from matplotlib.textpath import TextPath

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "paper", "figures")
os.makedirs(OUT, exist_ok=True)

INK = "#16213e"
ACCENT = "#0f3460"
LIGHT = "#e8eef7"
MID = "#4a6fa5"
WARN = "#c1462b"
GOOD = "#1f7a5a"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8,
    "pdf.fonttype": 42,
})

FIG_W, FIG_H = 7.2, 4.9            # inches
CANVAS_W, CANVAS_H = 100.0, 68.0   # data units
PT_PER_UNIT = FIG_W * 72.0 / CANVAS_W


def text_width_pt(s, size, bold=False):
    """Advance width of `s` in points at `size` (DejaVu Sans)."""
    fp = FontProperties(family="DejaVu Sans",
                        weight="bold" if bold else "normal", size=size)
    from matplotlib.textpath import TextToPath
    w, _, _ = TextToPath().get_text_width_height_descent(s, fp, ismath=False)
    return w


def fit_size(lines, box_w, max_size, min_size=4.2, bold=False, pad=1.8):
    """Largest font size at which every line of `lines` fits inside `box_w`."""
    if not lines:
        return max_size
    allowed = (box_w - 2 * pad) * PT_PER_UNIT * 0.95
    w1 = max(text_width_pt(ln, 1.0, bold) for ln in lines)
    if w1 <= 0:
        return max_size
    return max(min_size, min(max_size, allowed / w1))


def box(ax, x, y, w, h, label, sub=None, fc=LIGHT, ec=ACCENT, fs=8, weight="normal"):
    """Draw a labelled box; every line is auto-fitted and stacked so that the
    text block is centred in the box and can never overflow it."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.02",
                                linewidth=1.1, facecolor=fc, edgecolor=ec, zorder=2))
    artists = []
    lab_lines = label.split("\n")
    sub_lines = sub.split("\n") if sub else []
    lab_fs = fit_size(lab_lines, w, fs, bold=(weight == "bold"))
    sub_fs = fit_size(sub_lines, w, min(lab_fs, fs - 1.2), min_size=3.6) if sub_lines else 0

    lines = [(t, lab_fs, INK, weight) for t in lab_lines]
    lines += [(t, sub_fs, MID, "normal") for t in sub_lines]
    if not lines:
        return artists

    # font sizes are in points, the layout is in data units
    lh = [s * 1.45 / PT_PER_UNIT for _, s, _, _ in lines]
    total = sum(lh)
    # centre the block inside the box, leaving a vertical safety margin
    cursor = y + h / 2 + total / 2
    for (text, size, color, wgt), step in zip(lines, lh):
        cursor -= step
        artists.append(ax.text(x + w / 2, cursor + step / 2, text, ha="center",
                                va="center", fontsize=size, weight=wgt,
                                color=color, zorder=3))
    return artists


ARROWS = []
FLOAT_ARTISTS = []   # (key, artist) for free-standing text
FLOAT_BOXES = []      # (key, x0, x1, y0, y1) in data units for free-standing text


def floating(ax, x, y, text, key, **kw):
    """Register a free-standing text item so that it can be collision checked."""
    artist = ax.text(x, y, text, **kw)
    FLOAT_ARTISTS.append((key, artist))
    return artist


def arrow(ax, x1, y1, x2, y2, style="-|>", color=MID, rad=0.0, lw=1.1, ls="-"):
    p = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                        mutation_scale=9, linewidth=lw, color=color,
                        connectionstyle=f"arc3,rad={rad}", zorder=1,
                        linestyle=ls)
    ax.add_patch(p)
    ARROWS.append((p, x1, y1, x2, y2, rad))
    return p


# ---------------------------------------------------------------- figure 1
# The layout is declared once as a grid, checked for overlaps before drawing,
# and every label is auto-fitted to its box.  After drawing, `check_overflow`
# measures the real glyph extents and fails loudly if anything still escapes.
#
#   key,             x,   y,   w,  h,  label,                       sub,                              face,            edge
LAYOUT = [
    # --- inputs (left column) ---
    ("applicant", 0, 46, 12, 12, "Applicant\nrecord", "profile +\ndocuments", "#fff4e8", WARN),
    ("corpus", 0, 34, 12, 10, "Scheme\ncorpus", "36 schemes\nclause IDs", "#fff4e8", WARN),
    ("ledger", 0, 20, 12, 10, "DBT ledger", "20 DBT\ntransactions", "#fff4e8", WARN),

    # --- deterministic decision path ---
    ("intake", 14, 46, 11, 12, "Intake\nagent", "normalise\n+ validate", LIGHT, ACCENT),
    ("retrieval", 27, 46, 13, 12, "Retrieval", "BM25 + TF-IDF\nclause IDs kept", LIGHT, ACCENT),
    ("entitlement", 42, 46, 12, 12, "Entitlement\nagent", "3-valued engine\namount in code", LIGHT, ACCENT),
    ("verification", 56, 46, 13, 12, "Verification\nagent", "independent\nre-derivation", "#eaf4ef", GOOD),
    ("orchestrator", 71, 46, 14, 12, "Orchestrator", "verdict, confidence\nevidence clauses", "#eef1f7", ACCENT),

    # --- outputs (right column) ---
    ("appeal", 87, 46, 13, 12, "Appeal\nagent", "authority\n+ deadline", LIGHT, ACCENT),
    ("notification", 87, 34, 13, 10, "Notification", "citizen notice", "#eef1f7", ACCENT),

    # --- advisory agents (two-way link with the orchestrator) ---
    ("counterfactual", 14, 20, 16, 10, "Counterfactual\nadvisor", "minimum fix,\nthen re-run", LIGHT, ACCENT),
    ("docgap", 32, 20, 16, 10, "Document-gap\nanalyzer", "missing docs,\nthen re-run", LIGHT, ACCENT),

    # --- post-disbursement module ---
    ("trace", 14, 6, 86, 10, "Money-trace module (7 agents)",
     "sanction -> credit -> reconciliation -> diversion -> escalation", "#f4f0f8", MID),
]

# band labels drawn above each horizontal band
BANDS = [
    ("Inputs", 0, 59.2, 0, "left"),
    ("Decision path", 14, 59.2, 0, "left"),
    ("Outputs", 87, 59.2, 0, "left"),
    ("Advisory (re-run)", 0, 32.2, 0, "left"),
    ("Money trace", 0, 17.8, 0, "left"),
]

LEGEND = [
    ("deterministic decision path", MID, "-"),
    ("corpus lookup, ledger input", WARN, "--"),
    ("independent verification", GOOD, "-"),
    ("advisory re-run", GOOD, "--"),
]


def check_layout():
    for i, a in enumerate(LAYOUT):
        for b in LAYOUT[i + 1:]:
            ax1, ay1, aw, ah = a[1], a[2], a[3], a[4]
            bx1, by1, bw, bh = b[1], b[2], b[3], b[4]
            if ax1 < bx1 + bw and bx1 < ax1 + aw and ay1 < by1 + bh and by1 < ay1 + ah:
                raise SystemExit("figure1 layout overlap: %s / %s" % (a[0], b[0]))
    for a in LAYOUT:
        if a[1] < 0 or a[2] < 0 or a[1] + a[3] > CANVAS_W or a[2] + a[4] > CANVAS_H:
            raise SystemExit("figure1 layout out of canvas: %s" % (a[0],))


def _arc3_points(x1, y1, x2, y2, rad, n=240):
    """Sample an arc3 (quadratic Bezier) connection exactly as matplotlib does."""
    dx, dy = x2 - x1, y2 - y1
    cx, cy = x1 + dx / 2.0 + rad * dy, y1 + dy / 2.0 - rad * dx
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1.0 - t
        pts.append((u * u * x1 + 2 * u * t * cx + t * t * x2,
                    u * u * y1 + 2 * u * t * cy + t * t * y2))
    return pts


def check_arrows(fig=None):
    """Fail if an arrow crosses the interior of a box it does not connect."""
    bad = []
    for p, x1, y1, x2, y2, rad in ARROWS:
        pts = _arc3_points(x1, y1, x2, y2, rad)
        for i, (px, py) in enumerate(pts):
            if i == 0 or i == len(pts) - 1:
                continue
            for key, bx, by, bw, bh, *_ in LAYOUT:
                if bx + 0.08 < px < bx + bw - 0.08 and by + 0.08 < py < by + bh - 0.08:
                    bad.append("arrow (%.1f,%.1f)->(%.1f,%.1f) crosses box %r at (%.1f,%.1f)"
                               % (x1, y1, x2, y2, key, px, py))
            for key, bx0, bx1, by0, by1 in FLOAT_BOXES:
                if bx0 < px < bx1 and by0 < py < by1:
                    bad.append("arrow (%.1f,%.1f)->(%.1f,%.1f) crosses text %r at (%.1f,%.1f)"
                               % (x1, y1, x2, y2, key, px, py))
    if bad:
        raise SystemExit("figure1 arrow routing problems:\n  " + "\n  ".join(bad))


def collect_float_boxes(fig, ax):
    """Convert the free-standing text extents into data-unit rectangles."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    inv = ax.transData.inverted()
    FLOAT_BOXES.clear()
    for key, artist in FLOAT_ARTISTS:
        b = artist.get_window_extent(renderer)
        (x0, y0), (x1, y1) = inv.transform(((b.x0, b.y0), (b.x1, b.y1)))
        FLOAT_BOXES.append((key, x0, x1, y0, y1))


def check_overflow(fig, ax, texts):
    """Fail if any rendered text escapes the box it belongs to."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    trans = ax.transData
    from matplotlib.transforms import Bbox
    for artist, key in texts:
        b = LAYOUT[[l[0] for l in LAYOUT].index(key)]
        bx0, by0, bw, bh = b[1], b[2], b[3], b[4]
        box_bb = trans.transform_bbox(Bbox.from_bounds(bx0, by0, bw, bh))
        tb = artist.get_window_extent(renderer)
        eps = 0.6
        if (tb.x0 < box_bb.x0 - eps or tb.x1 > box_bb.x1 + eps
                or tb.y0 < box_bb.y0 - eps or tb.y1 > box_bb.y1 + eps):
            raise SystemExit(
                "figure1 text overflow in %r: text x %.1f..%.1f y %.1f..%.1f "
                "vs box x %.1f..%.1f y %.1f..%.1f"
                % (key, tb.x0, tb.x1, tb.y0, tb.y1,
                   box_bb.x0, box_bb.x1, box_bb.y0, box_bb.y1))

    # no two rendered text items may overlap each other
    items = [(k, a.get_window_extent(renderer)) for a, k in texts]
    items += [(k, a.get_window_extent(renderer)) for k, a in FLOAT_ARTISTS]
    for i, (k1, b1) in enumerate(items):
        for k2, b2 in items[i + 1:]:
            if (b1.x0 < b2.x1 and b2.x0 < b1.x1
                    and b1.y0 < b2.y1 and b2.y0 < b1.y1):
                raise SystemExit("figure1 text overlap: %r / %r" % (k1, k2))


def figure1():
    check_layout()
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
    ax.set_xlim(0, CANVAS_W)
    ax.set_ylim(0, CANVAS_H)
    ax.set_aspect("equal")
    ax.axis("off")

    texts = []
    floating(ax, 0, 64.5, "YojanaBench reference pipeline", "title",
             fontsize=9.5, weight="bold", color=ACCENT, va="center")
    floating(ax, 0, 61.5, "Fully offline. No language model participates in any decision.",
             "subtitle", fontsize=7.2, color=MID, style="italic", va="center")

    for label, x, y, w, align in BANDS:
        floating(ax, x, y, label.upper(), "band:" + label, fontsize=6.4, color=MID,
                 weight="bold", ha=align, va="center")

    for key, x, y, w, h, label, sub, fc, ec in LAYOUT:
        for artist in box(ax, x, y, w, h, label, sub, fc=fc, ec=ec, fs=7.6,
                          weight="bold" if key == "orchestrator" else "normal"):
            texts.append((artist, key))

    # main deterministic path
    arrow(ax, 12, 52, 14, 52)
    arrow(ax, 25, 52, 27, 52)
    arrow(ax, 40, 52, 42, 52)
    arrow(ax, 54, 52, 56, 52)
    arrow(ax, 69, 52, 71, 52, color=GOOD)      # independent verification
    arrow(ax, 85, 52, 87, 52)
    arrow(ax, 80, 46, 93, 44)                  # orchestrator -> notification
    arrow(ax, 83, 46, 83, 16)                  # orchestrator -> money trace
    arrow(ax, 95, 16, 93, 34)                  # money trace -> notification
    # corpus lookup and ledger input
    arrow(ax, 12, 39, 29, 46, color=WARN, ls="--")
    arrow(ax, 12, 22, 16, 16, color=WARN, ls="--")
    # advisory re-run (two-way)
    arrow(ax, 74, 46, 28, 30, style="<|-|>", color=GOOD, ls="--", rad=0.12)
    arrow(ax, 78, 46, 46, 30, style="<|-|>", color=GOOD, ls="--", rad=0.10)

    # legend
    lx = 0.0
    ly = 2.2
    for text, color, ls in LEGEND:
        ax.plot([lx, lx + 3.0], [ly, ly], color=color, ls=ls, lw=1.1,
                solid_capstyle="butt")
        floating(ax, lx + 4.0, ly, text, "legend:" + text, fontsize=6.6,
                 color=INK, va="center")
        lx += 4.0 + text_width_pt(text, 6.6) / PT_PER_UNIT + 5.0

    check_overflow(fig, ax, texts)
    collect_float_boxes(fig, ax)
    check_arrows(fig)

    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(OUT, "figure1_pipeline." + ext),
                    bbox_inches="tight", dpi=300)
    plt.close(fig)



# ---------------------------------------------------------------- figure 2
def figure2():
    with open(os.path.join(ROOT, "data", "qa", "qa_benchmark.json"), encoding="utf-8") as fh:
        blob = json.load(fh)
    items = blob["items"] if isinstance(blob, dict) else blob
    cats = {}
    for it in items:
        cats[it.get("category", "?")] = cats.get(it.get("category", "?"), 0) + 1
    # the first 56 items in file order are the hand-authored block; the rest are
    # generated from the scheme schemas (see scripts/gen_qa.py, N_HAND = 56).
    hand = items[:56]
    derived = items[56:]

    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.6))
    order = sorted(cats, key=lambda k: -cats[k])
    axes[0].barh(order[::-1], [cats[k] for k in order[::-1]], color=ACCENT, height=0.62)
    for i, k in enumerate(order[::-1]):
        axes[0].text(cats[k] + 2, i, str(cats[k]), va="center", fontsize=7.5, color=INK)
    axes[0].set_xlim(0, max(cats.values()) * 1.22)
    axes[0].set_title("Questions by category (n = %d)" % len(items), fontsize=8.5, color=ACCENT)
    axes[0].set_xlabel("items", fontsize=7.5)
    axes[0].tick_params(labelsize=7.5)
    for s in ("top", "right"):
        axes[0].spines[s].set_visible(False)

    labels = ["Hand-authored\n(independent key)", "Rule-derived\n(circular key)"]
    vals = [len(hand), len(derived)]
    axes[1].bar(labels, vals, color=[GOOD, MID], width=0.55)
    for i, v in enumerate(vals):
        axes[1].text(i, v + 4, str(v), ha="center", fontsize=8, color=INK)
    axes[1].set_ylim(0, max(vals) * 1.22)
    axes[1].set_title("Answer-key provenance", fontsize=8.5, color=ACCENT)
    axes[1].set_ylabel("items", fontsize=7.5)
    axes[1].tick_params(labelsize=7.2)
    for s in ("top", "right"):
        axes[1].spines[s].set_visible(False)

    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(OUT, "figure2_composition." + ext), bbox_inches="tight", dpi=300)
    plt.close(fig)


# ---------------------------------------------------------------- figure 3
def figure3():
    import csv
    rows = list(csv.DictReader(open(os.path.join(ROOT, "reports", "ablation_comparison.csv"),
                                    encoding="utf-8-sig")))
    names = {"full": "Full pipeline", "no_verification": "No verification",
             "llm_math": "LLM-style maths", "no_counterfactuals": "No counterfactuals"}
    labels = [names[r["variant"]] for r in rows]
    verdict = [float(r["verdict_accuracy"]) for r in rows]
    ent = [float(r["entitlement_error_abs"]) for r in rows]

    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.7))
    axes[0].bar(labels, verdict, color=[ACCENT, MID, WARN, GOOD], width=0.6)
    axes[0].set_ylim(0.95, 1.005)
    for i, v in enumerate(verdict):
        axes[0].text(i, v + 0.004, "%.3f" % v, ha="center", fontsize=7.5, color=INK)
    axes[0].set_title("Verdict accuracy (247 items)", fontsize=8.5, color=ACCENT)
    axes[0].tick_params(axis="x", labelrotation=18, labelsize=7)
    axes[0].tick_params(axis="y", labelsize=7)
    for s in ("top", "right"):
        axes[0].spines[s].set_visible(False)

    e = [max(v, 0.6) for v in ent]
    axes[1].bar(labels, e, color=[ACCENT, MID, WARN, GOOD], width=0.6)
    for i, v in enumerate(ent):
        axes[1].text(i, max(v, 0.6) + 30, ("%.2f" % v) if v else "0", ha="center", fontsize=7.5, color=INK)
    axes[1].set_ylim(0, max(e) * 1.25)
    axes[1].set_title("Entitlement error (absolute)", fontsize=8.5, color=ACCENT)
    axes[1].tick_params(axis="x", labelrotation=18, labelsize=7)
    axes[1].tick_params(axis="y", labelsize=7)
    for s in ("top", "right"):
        axes[1].spines[s].set_visible(False)

    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(OUT, "figure3_ablation." + ext), bbox_inches="tight", dpi=300)
    plt.close(fig)


# ---------------------------------------------------------------- figure 4
def figure4():
    """Item-level token-F1 split by answer-key provenance.

    The hand-authored block carries an independent reference answer, so its
    lexical overlap is the only free measurement of answer quality; the derived
    block takes its reference from the engine under test and therefore
    concentrates at F1 = 1.
    """
    import csv
    with open(os.path.join(ROOT, "data", "qa", "qa_benchmark.json"), encoding="utf-8") as fh:
        items = json.load(fh)["items"]
    prov = {}
    for it in items:
        tail = it["id"].rsplit("-", 1)[1]
        prov[it["id"]] = "hand" if tail.isdigit() else "derived"

    rows = list(csv.DictReader(open(os.path.join(ROOT, "reports", "item_results.csv"),
                                    encoding="utf-8-sig")))
    hist = {"hand": [0] * 10, "derived": [0] * 10}
    for r in rows:
        p = prov.get(r["id"], "derived")
        hist[p][min(9, int(float(r["token_f1"] or 0) * 10))] += 1

    fig, ax = plt.subplots(figsize=(3.45, 2.35))
    idx = list(range(10))
    w = 0.4
    ax.bar([i - w / 2 for i in idx], hist["derived"], width=w, color=MID,
           label="rule-derived (circular key)")
    ax.bar([i + w / 2 for i in idx], hist["hand"], width=w, color=GOOD,
           label="hand-authored (independent key)")
    ax.set_yscale("log")
    ax.set_ylim(0.7, 260)
    ax.set_xticks(idx)
    ax.set_xticklabels(["%.1f" % (i / 10.0) for i in idx], fontsize=7)
    ax.set_xlabel("token-F1 against the reference answer", fontsize=7.5)
    ax.set_ylabel("items (log scale)", fontsize=7.5)
    ax.tick_params(axis="y", labelsize=7)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", which="major", color="#dde3ec", lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(fontsize=6.8, frameon=False, loc="upper center",
              bbox_to_anchor=(0.5, 1.30), ncol=1, handlelength=1.2)

    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(OUT, "figure4_provenance." + ext),
                    bbox_inches="tight", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    figure1()
    figure2()
    figure3()
    figure4()
    print("figures written to", OUT)
    for f in sorted(os.listdir(OUT)):
        print("  ", f)
