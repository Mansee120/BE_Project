"""Generate design-stage figures for the two syllabus-aligned semester papers.

Run:  python semester_papers/make_semester_figures.py

Outputs (PNG, 200 dpi) into semester_papers/figures/:
  fig_architecture.png   layered system architecture
  fig_dfd0.png           DFD level 0 (context diagram)
  fig_dfd1.png           DFD level 1 (process decomposition)
  fig_usecase.png        UML use-case diagram
  fig_er.png             entity-relationship diagram
  fig_timeline.png       two-semester project plan
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import (Circle, Ellipse, FancyArrowPatch, FancyBboxPatch,
                                Rectangle)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

NAVY = "#12385c"
BLUE = "#1f6fb2"
ACCENT = "#b43a45"
INK = "#1c2533"
MUTED = "#5b6577"
LIGHT = "#eef3f9"
LIGHT2 = "#dfe9f4"
GREEN = "#1f7a5a"
AMBER = "#b7791f"
PALE_RED = "#fdf0ea"
PALE_GREEN = "#e3f0ea"
PALE_AMBER = "#fbf4e6"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8,
    "pdf.fonttype": 42,
})


def _save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", path)


def _canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, label, sub=None, fc=LIGHT, ec=NAVY, fs=8.0,
        sub_fs=6.6, bold=True, rounding=1.4, lw=1.1):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.35,rounding_size=%s" % rounding,
        linewidth=lw, facecolor=fc, edgecolor=ec, zorder=2))
    cy = y + h / 2.0
    if sub:
        ax.text(x + w / 2.0, cy + h * 0.16, label, ha="center", va="center",
                fontsize=fs, fontweight="bold" if bold else "normal",
                color=INK, zorder=3)
        ax.text(x + w / 2.0, cy - h * 0.20, sub, ha="center", va="center",
                fontsize=sub_fs, color=MUTED, zorder=3)
    else:
        ax.text(x + w / 2.0, cy, label, ha="center", va="center",
                fontsize=fs, fontweight="bold" if bold else "normal",
                color=INK, zorder=3)


def arrow(ax, p1, p2, label=None, color=NAVY, style="-|>", ls="-", lw=1.0,
          fs=6.2, off=(0, 2)):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=9,
                                 linewidth=lw, color=color, linestyle=ls,
                                 shrinkA=2, shrinkB=2, zorder=1))
    if label:
        mx = (p1[0] + p2[0]) / 2.0 + off[0]
        my = (p1[1] + p2[1]) / 2.0 + off[1]
        ax.text(mx, my, label, ha="center", va="center", fontsize=fs,
                color=MUTED, zorder=4,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"))


# ---------------------------------------------------------------------------
# Layered architecture
# ---------------------------------------------------------------------------
def fig_architecture():
    fig, ax = _canvas(3.9, 4.7)
    layers = [
        ("Presentation layer", "Dashboard  |  CLI  |  REST API", LIGHT2, BLUE),
        ("Application services", "FastAPI routes  |  auth  |  case store", LIGHT, NAVY),
        ("Decision core (deterministic)",
         "Intake > Retrieval > Entitlement > Verify > Orchestrate", PALE_GREEN, GREEN),
        ("Advisory and money trace",
         "Counterfactual  |  Document-gap  |  7-agent DBT trace", PALE_AMBER, AMBER),
        ("Data layer",
         "35 schemes  |  241 QA  |  62 cases  |  20 DBT", LIGHT, NAVY),
        ("Evaluation",
         "Shared scorer  |  metrics  |  public leaderboard", LIGHT2, BLUE),
    ]
    h, gap, top = 12.0, 3.4, 96.0
    for i, (lab, sub, fc, ec) in enumerate(layers):
        y = top - (i + 1) * h - i * gap
        box(ax, 8, y, 84, h, lab, sub, fc=fc, ec=ec, fs=8.2, sub_fs=6.5)
        if i < len(layers) - 1:
            y_next = top - (i + 2) * h - (i + 1) * gap
            arrow(ax, (50, y), (50, y_next + h), lw=1.1)
    _save(fig, "fig_architecture.png")


# ---------------------------------------------------------------------------
# DFD level 0 (context)
# ---------------------------------------------------------------------------
def fig_dfd0():
    fig, ax = _canvas(4.3, 3.9)
    px, py, pw, ph = 31, 41, 38, 18
    ax.add_patch(FancyBboxPatch(
        (px, py), pw, ph, boxstyle="round,pad=0.35,rounding_size=1.4",
        linewidth=1.2, facecolor=PALE_GREEN, edgecolor=GREEN, zorder=2))
    ax.text(px + pw / 2, py + ph * 0.70, "0", ha="center", va="center",
            fontsize=8.5, fontweight="bold", color=GREEN, zorder=3)
    ax.text(px + pw / 2, py + ph * 0.45, "YojanaBench", ha="center",
            va="center", fontsize=8.2, fontweight="bold", color=INK, zorder=3)
    ax.text(px + pw / 2, py + ph * 0.18, "decision and trace system",
            ha="center", va="center", fontsize=6.2, color=MUTED, zorder=3)
    box(ax, 1, 76, 22, 10, "Applicant", "citizen", fc=PALE_RED, ec=ACCENT,
        fs=7.2, sub_fs=5.8)
    box(ax, 77, 76, 22, 10, "Administrator", "scheme data", fc=LIGHT,
        ec=NAVY, fs=6.7, sub_fs=5.8)
    box(ax, 1, 12, 22, 10, "Caseworker", "officer", fc=LIGHT, ec=NAVY,
        fs=7.2, sub_fs=5.8)
    box(ax, 77, 12, 22, 10, "Evaluator", "third party", fc=LIGHT2, ec=BLUE,
        fs=7.2, sub_fs=5.8)
    box(ax, 20, 92, 60, 6, "D1 scheme corpus  |  D2 QA benchmark",
        fc=LIGHT, ec=MUTED, fs=5.8, lw=0.9)
    box(ax, 20, 2, 60, 6, "D3 DBT ledger  |  D4 results",
        fc=LIGHT, ec=MUTED, fs=5.8, lw=0.9)
    arrow(ax, (20, 76), (38, 59), None, lw=0.9, style="<|-|>")
    ax.text(24, 68, "profile / question\nand verdict", ha="right",
            va="center", fontsize=5.4, color=MUTED)
    arrow(ax, (80, 76), (64, 59), None, lw=0.9, style="<|-|>")
    ax.text(76, 68, "scheme config\nand audit log", ha="left", va="center",
            fontsize=5.4, color=MUTED)
    arrow(ax, (20, 22), (38, 41), None, lw=0.9, style="<|-|>")
    ax.text(24, 32, "review and\ncase report", ha="right", va="center",
            fontsize=5.4, color=MUTED)
    arrow(ax, (80, 22), (64, 41), None, lw=0.9, style="<|-|>")
    ax.text(76, 32, "predictions\nand scores", ha="left", va="center",
            fontsize=5.4, color=MUTED)
    arrow(ax, (50, 92), (50, 59), None, ls="--", lw=0.8)
    ax.text(51.5, 78, "read rules", ha="left", va="center", fontsize=5.6,
            color=MUTED)
    arrow(ax, (50, 41), (50, 8), None, ls="--", lw=0.8)
    ax.text(51.5, 22, "write findings", ha="left", va="center", fontsize=5.6,
            color=MUTED)
    _save(fig, "fig_dfd0.png")


# ---------------------------------------------------------------------------
# DFD level 1
# ---------------------------------------------------------------------------
def fig_dfd1():
    fig, ax = _canvas(3.9, 4.7)
    procs = [
        ("1.0  Intake and normalise", "validate alias, resolve applicant"),
        ("2.0  Retrieve and ground", "BM25 + TF-IDF, clause IDs kept"),
        ("3.0  Evaluate eligibility", "three-valued rule engine"),
        ("4.0  Compute entitlement", "deterministic arithmetic in code"),
        ("5.0  Verify decision", "independent second path"),
        ("6.0  Advise applicant", "counterfactual + document gap"),
        ("7.0  Trace DBT payment", "seven money-trace agents"),
        ("8.0  Report, notify, score", "notice, metrics, leaderboard"),
    ]
    h = 8.4
    gap = 2.6
    top = 95.0
    for i, (lab, sub) in enumerate(procs):
        y = top - (i + 1) * h - i * gap
        fc, ec = (PALE_GREEN, GREEN) if i in (2, 4) else (LIGHT, NAVY)
        box(ax, 10, y, 80, h, lab, sub, fc=fc, ec=ec, fs=7.6, sub_fs=6.0)
        if i < len(procs) - 1:
            y_next = top - (i + 2) * h - (i + 1) * gap
            arrow(ax, (50, y), (50, y_next + h), lw=0.9)
    ax.text(50, 1.5, "Data stores: D1 schemes   D2 QA benchmark   "
            "D3 DBT ledger   D4 results", ha="center", fontsize=5.9,
            color=MUTED)
    _save(fig, "fig_dfd1.png")


# ---------------------------------------------------------------------------
# UML use-case diagram
# ---------------------------------------------------------------------------
def _stick(ax, x, y, label):
    ax.add_patch(Circle((x, y + 5.2), 2.0, fill=False, ec=INK, lw=1.0))
    ax.plot([x, x], [y + 1.2, y + 3.2], color=INK, lw=1.0)
    ax.plot([x - 2.4, x + 2.4], [y + 2.6, y + 2.6], color=INK, lw=1.0)
    ax.plot([x, x - 2.0], [y + 1.2, y - 1.6], color=INK, lw=1.0)
    ax.plot([x, x + 2.0], [y + 1.2, y - 1.6], color=INK, lw=1.0)
    ax.text(x, y - 4.4, label, ha="center", va="center", fontsize=6.6,
            color=INK, fontweight="bold")


def fig_usecase():
    fig, ax = _canvas(4.4, 4.1)
    ax.add_patch(Rectangle((21, 6), 58, 88, fill=False, ec=MUTED, lw=0.9,
                           linestyle=(0, (4, 3))))
    ax.text(50, 90.5, "YojanaBench system", ha="center", fontsize=6.8,
            color=MUTED)
    left = [
        (84, "Submit profile /\nask question", LIGHT),
        (70, "View decision\nand clause reasons", LIGHT),
        (56, "Get counterfactual\nadvice", PALE_AMBER),
        (42, "Check document\ngaps", PALE_AMBER),
        (28, "Review and\nrecord case", LIGHT),
        (16, "Trace DBT payment", LIGHT),
    ]
    right = [
        (84, "Configure /\nschemes and data", LIGHT2),
        (60, "Run benchmark\nsuite", PALE_GREEN),
        (46, "View leaderboard", PALE_GREEN),
    ]
    lx, rx, ew, eh = 34, 66, 25, 8.4
    for y, lab, fc in left:
        ax.add_patch(Ellipse((lx, y), ew, eh, facecolor=fc, edgecolor=BLUE,
                             lw=0.9, zorder=2))
        ax.text(lx, y, lab, ha="center", va="center", fontsize=5.3, color=INK,
                zorder=3, linespacing=1.15)
    for y, lab, fc in right:
        ax.add_patch(Ellipse((rx, y), ew, eh, facecolor=fc, edgecolor=BLUE,
                             lw=0.9, zorder=2))
        ax.text(rx, y, lab, ha="center", va="center", fontsize=5.3, color=INK,
                zorder=3, linespacing=1.15)
    _stick(ax, 8, 66, "Applicant")
    _stick(ax, 8, 24, "Caseworker")
    _stick(ax, 92, 76, "Administrator")
    _stick(ax, 92, 50, "Evaluator")
    for y in (84, 70, 56, 42):
        arrow(ax, (12, 70), (lx - ew / 2 + 1, y), style="-", lw=0.55,
              color=MUTED)
    for y in (28, 16):
        arrow(ax, (12, 28), (lx - ew / 2 + 1, y), style="-", lw=0.55,
              color=MUTED)
    arrow(ax, (88, 78), (rx + ew / 2 - 1, 84), style="-", lw=0.55, color=MUTED)
    for y in (60, 46):
        arrow(ax, (88, 52), (rx + ew / 2 - 1, y), style="-", lw=0.55,
              color=MUTED)
    _save(fig, "fig_usecase.png")


# ---------------------------------------------------------------------------
# ER diagram
# ---------------------------------------------------------------------------
def _entity(ax, x, y, w, h, title, attrs, fc=LIGHT, ec=NAVY):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.3,rounding_size=1.0",
                                linewidth=1.0, facecolor=fc, edgecolor=ec,
                                zorder=2))
    ax.add_patch(Rectangle((x, y + h - 5.5), w, 5.5, facecolor=ec,
                           edgecolor=ec, zorder=3))
    ax.text(x + w / 2.0, y + h - 2.8, title, ha="center", va="center",
            fontsize=6.8, color="white", fontweight="bold", zorder=4)
    ax.text(x + 1.5, y + h - 8.0, attrs, ha="left", va="top", fontsize=5.4,
            color=INK, zorder=4, linespacing=1.35)


def fig_er():
    fig, ax = _canvas(3.9, 4.5)
    w, h = 40, 20
    _entity(ax, 5, 72, w, h, "Scheme",
            "scheme_id (PK)\ncategory\nstate", fc=LIGHT2, ec=NAVY)
    _entity(ax, 55, 72, w, h, "QAItem",
            "item_id (PK)\ncategory, verdict\nscheme_id (FK)", fc=LIGHT2, ec=NAVY)
    _entity(ax, 5, 44, w, h, "Applicant",
            "profile fields\nage, income, category\nstate, family size")
    _entity(ax, 55, 44, w, h, "Result",
            "verdict, amount\nem, token_f1\nitem_id (FK)")
    _entity(ax, 5, 16, w, h, "Beneficiary",
            "beneficiary_id (PK)\nname, aadhaar_last4\naccount_last4")
    _entity(ax, 55, 16, w, h, "Transaction",
            "utr (PK)\nsanctioned, credited\nstatus, beneficiary_id (FK)")
    # relationships
    ax.plot([45, 55], [82, 82], color=INK, lw=0.9)
    ax.text(46.5, 84, "1", fontsize=6, color=INK)
    ax.text(52.5, 84, "N", fontsize=6, color=INK)
    ax.plot([75, 75], [72, 64], color=INK, lw=0.9)
    ax.text(76.5, 70, "1", fontsize=6, color=INK)
    ax.text(76.5, 66, "N", fontsize=6, color=INK)
    ax.plot([45, 55], [54, 54], color=INK, lw=0.9)
    ax.text(46.5, 56, "1", fontsize=6, color=INK)
    ax.text(52.5, 56, "N", fontsize=6, color=INK)
    ax.plot([45, 55], [26, 26], color=INK, lw=0.9)
    ax.text(46.5, 28, "1", fontsize=6, color=INK)
    ax.text(52.5, 28, "N", fontsize=6, color=INK)
    ax.text(50, 3, "Scheme 1:N QAItem, QAItem 1:N Result, "
            "Applicant 1:N Result, Beneficiary 1:N Transaction",
            ha="center", fontsize=5.2, color=MUTED)
    _save(fig, "fig_er.png")


# ---------------------------------------------------------------------------
# Project plan / Gantt
# ---------------------------------------------------------------------------
def fig_timeline():
    tasks = [
        ("Literature survey", 1, 3, "#dfe9f4"),
        ("Requirements and SRS", 2, 4, "#dfe9f4"),
        ("System and detailed design", 3, 5, "#dfe9f4"),
        ("Data encoding (schemes, QA)", 4, 6, "#e3f0ea"),
        ("Module implementation", 5, 9, "#e3f0ea"),
        ("Benchmark and evaluation", 8, 10, "#fbf4e6"),
        ("Semester-1 paper", 4, 5, "#fdf0ea"),
        ("Semester-2 paper", 9, 11, "#fdf0ea"),
        ("Report and plagiarism check", 11, 12, "#f2f2f2"),
    ]
    fig, ax = plt.subplots(figsize=(4.3, 3.1))
    ys = []
    for i, (name, s, e, col) in enumerate(tasks):
        y = len(tasks) - i - 1
        ys.append(y)
        ax.barh(y, e - s + 1, left=s - 0.5, height=0.6, color=col,
                edgecolor=MUTED, linewidth=0.5)
    ax.axvline(6.5, color=ACCENT, linestyle="--", linewidth=0.9)
    ax.text(3.5, len(tasks) - 0.2, "Semester 1", ha="center", fontsize=6.8,
            color=NAVY, fontweight="bold")
    ax.text(9.5, len(tasks) - 0.2, "Semester 2", ha="center", fontsize=6.8,
            color=NAVY, fontweight="bold")
    ax.set_xlim(0.3, 12.6)
    ax.set_ylim(-0.7, len(tasks) + 0.5)
    ax.set_yticks(ys)
    ax.set_yticklabels([t[0] for t in tasks], fontsize=6.2)
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(["M%d" % m for m in range(1, 13)], fontsize=5.8)
    ax.set_xlabel("project month", fontsize=6.6)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", left=False, length=0)
    fig.tight_layout()
    _save(fig, "fig_timeline.png")


if __name__ == "__main__":
    fig_architecture()
    fig_dfd0()
    fig_dfd1()
    fig_usecase()
    fig_er()
    fig_timeline()
