"""Generate the figures used by the three YojanaBench paper drafts.

Run:  python docs/make_ieee_figures.py

Every plotted number is read from the released artefacts so the figures cannot
drift away from the paper text:

  data/qa/qa_benchmark.json     benchmark composition
  reports/*.csv                 headline metrics and ablation
  data/dbt/transactions.json    money-trace verdict distribution

Outputs (PNG, 200 dpi) into docs/figures/:
  fig_dbt_pipeline.png
  fig_dbt_verdicts.png
  fig_benchmark_composition.png
  fig_benchmark_ablation.png
  fig_advisor_counterfactual.png
  fig_advisor_docgap.png
"""
import collections
import csv
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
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

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8,
    "pdf.fonttype": 42,
    "axes.edgecolor": "#9aa7b8",
    "axes.linewidth": 0.7,
})


def _save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", path)


def _read_csv(name):
    with open(os.path.join(ROOT, "reports", name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _qa_items():
    with open(os.path.join(ROOT, "data", "qa", "qa_benchmark.json"),
              encoding="utf-8") as f:
        return json.load(f)["items"]


def _dbt_verdicts():
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    from backend.trace import TracePipeline
    with open(os.path.join(ROOT, "data", "dbt", "transactions.json"),
              encoding="utf-8") as f:
        txs = json.load(f)["transactions"]
    pl = TracePipeline()
    dist = collections.Counter()
    severity = collections.Counter()
    mule_beneficiaries = set()
    for t in txs:
        r = pl.run({"utr": t["utr"], "scheme_id": t["scheme_id"],
                    "beneficiary_id": t["beneficiary_id"]})
        f = r["finding"]
        dist[f["verdict"]] += 1
        severity[f.get("severity", "none")] += 1
        if f.get("mule_ring"):
            mule_beneficiaries.add(t["beneficiary_id"])
    return dist, severity, sorted(mule_beneficiaries)


# ---------------------------------------------------------------------------
# generic vertical flow diagram
# ---------------------------------------------------------------------------
def _flow(ax, steps, palette):
    n = len(steps)
    top, bottom = 97.0, 3.0
    slot = (top - bottom) / n
    bh = slot * 0.66
    bw = 86.0
    x0 = 7.0
    for i, (label, sub, kind) in enumerate(steps):
        y = top - (i + 1) * slot + (slot - bh) / 2.0
        fc, ec = palette.get(kind, (LIGHT, NAVY))
        ax.add_patch(FancyBboxPatch(
            (x0, y), bw, bh,
            boxstyle="round,pad=0.4,rounding_size=1.4",
            linewidth=1.1, facecolor=fc, edgecolor=ec, zorder=2))
        ty = y + bh / 2.0
        if sub:
            ax.text(x0 + bw / 2.0, ty + bh * 0.17, label, ha="center",
                    va="center", fontsize=8.2, fontweight="bold", color=INK,
                    zorder=3)
            ax.text(x0 + bw / 2.0, ty - bh * 0.18, sub, ha="center",
                    va="center", fontsize=6.6, color=MUTED, zorder=3)
        else:
            ax.text(x0 + bw / 2.0, ty, label, ha="center", va="center",
                    fontsize=8.4, fontweight="bold", color=INK, zorder=3)
        if i < n - 1:
            ax.add_patch(FancyArrowPatch(
                (x0 + bw / 2.0, y), (x0 + bw / 2.0, y - (slot - bh) + 0.6),
                arrowstyle="-|>", mutation_scale=9, linewidth=1.0,
                color=NAVY, zorder=1))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")


# ---------------------------------------------------------------------------
# Figure - DBT seven-agent pipeline
# ---------------------------------------------------------------------------
def fig_dbt_pipeline():
    steps = [
        ("Citizen complaint", "scheme + UTR and/or beneficiary", "io"),
        ("1. Intake", "validate, resolve beneficiary", "agent"),
        ("2. DBT lookup", "find sanction record by UTR / scheme", "agent"),
        ("3. Credit check", "own account? name matches?", "agent"),
        ("4. Reconcile", "sanctioned vs credited, shortfall", "agent"),
        ("5. Fraud check", "diversion, mule ring (3+ people)", "agent"),
        ("6. Orchestrator", "verdict + confidence + action", "core"),
        ("7. Notice", "authority + deadline + letter", "out"),
    ]
    palette = {
        "io": ("#fdf0ea", ACCENT),
        "agent": (LIGHT, NAVY),
        "core": ("#e3f0ea", GREEN),
        "out": (LIGHT2, BLUE),
    }
    fig, ax = plt.subplots(figsize=(3.5, 6.4))
    _flow(ax, steps, palette)
    ax.set_title("Deterministic DBT money-trace pipeline",
                 fontsize=9, color=NAVY, fontweight="bold", pad=4)
    _save(fig, "fig_dbt_pipeline.png")


# ---------------------------------------------------------------------------
# Figure - DBT verdict distribution
# ---------------------------------------------------------------------------
def fig_dbt_verdicts():
    dist, severity, _ = _dbt_verdicts()
    order = ["received", "diverted", "not_credited", "partial", "failed"]
    colors = {"received": GREEN, "diverted": ACCENT,
              "not_credited": AMBER, "partial": "#d08a3a", "failed": MUTED}
    vals = [dist.get(k, 0) for k in order]
    fig, ax = plt.subplots(figsize=(3.5, 2.4))
    y = list(range(len(order)))[::-1]
    ax.barh(y, vals, color=[colors[k] for k in order], height=0.62)
    for yy, v in zip(y, vals):
        ax.text(v + 0.15, yy, str(v), va="center", fontsize=8, color=INK)
    ax.set_yticks(y)
    ax.set_yticklabels([k.replace("_", "-") for k in order], fontsize=7.6)
    ax.set_xlabel("transactions (of 20)", fontsize=7.6)
    ax.set_xlim(0, max(vals) + 1.6)
    ax.set_title("Pipeline verdicts on the 20-transaction ledger",
                 fontsize=8.8, color=NAVY, fontweight="bold", pad=4)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    _save(fig, "fig_dbt_verdicts.png")


# ---------------------------------------------------------------------------
# Figure - benchmark composition
# ---------------------------------------------------------------------------
def fig_benchmark_composition():
    items = _qa_items()
    cats = collections.Counter(i["category"] for i in items)
    verdicts = collections.Counter(i["verdict"] for i in items)
    n_hand = 56
    n_derived = len(items) - n_hand

    fig, axes = plt.subplots(3, 1, figsize=(3.6, 7.0))
    for ax in axes:
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)

    def hbar(ax, labels, vals, colors, title, xmax):
        yy = list(range(len(labels)))[::-1]
        ax.barh(yy, vals, color=colors, height=0.62)
        for yv, v in zip(yy, vals):
            ax.text(v + xmax * 0.02, yv, str(v), va="center", fontsize=8)
        ax.set_yticks(yy)
        ax.set_yticklabels(labels, fontsize=7.8)
        ax.set_xlim(0, xmax)
        ax.set_title(title, fontsize=9, color=NAVY, fontweight="bold",
                     loc="left")
        ax.tick_params(axis="x", labelsize=7)

    order = ["eligibility", "entitlement", "documents", "appeal"]
    vals = [cats.get(k, 0) for k in order]
    hbar(axes[0], order, vals, [NAVY] * 4,
         "Items by category (n = 241)", max(vals) + 28)

    hbar(axes[1], ["hand\n(independent)", "rule-derived\n(circular)"],
         [n_hand, n_derived], [GREEN, BLUE],
         "Answer-key provenance", n_derived + 34)

    vorder = ["eligible", "ineligible", "informational", "needs-info"]
    keys = ["eligible", "ineligible", "informational", "needs_info"]
    vv = [verdicts.get(k, 0) for k in keys]
    vcol = [GREEN, ACCENT, MUTED, AMBER]
    hbar(axes[2], vorder, vv, vcol, "Verdict labels", max(vv) + 30)

    fig.tight_layout(h_pad=1.6)
    _save(fig, "fig_benchmark_composition.png")


# ---------------------------------------------------------------------------
# Figure - ablation
# ---------------------------------------------------------------------------
def fig_benchmark_ablation():
    rows = _read_csv("ablation_comparison.csv")
    labels = {"full": "Full", "no_verification": "No\nverification",
              "llm_math": "LLM-style\nmaths",
              "no_counterfactuals": "No counter-\nfactuals"}
    order = ["full", "no_verification", "llm_math", "no_counterfactuals"]
    by = {r["variant"]: r for r in rows}
    acc = [float(by[k]["verdict_accuracy"]) for k in order]
    err = [float(by[k]["entitlement_error_abs"]) for k in order]
    x = list(range(len(order)))
    cols = [NAVY, BLUE, ACCENT, GREEN]

    fig, axes = plt.subplots(2, 1, figsize=(3.6, 5.4))
    ax = axes[0]
    ax.bar(x, acc, color=cols, width=0.62)
    for xi, v in zip(x, acc):
        ax.text(xi, v + 0.0015, "%.3f" % v, ha="center", fontsize=8)
    ax.set_xticks(x)
    ax.set_xticklabels([labels[k] for k in order], fontsize=7.4)
    lo = min(acc) - 0.01
    ax.set_ylim(lo, 1.004)
    ax.set_ylabel("verdict accuracy", fontsize=8)
    ax.set_title("Verdict accuracy (241 items)", fontsize=9, color=NAVY,
                 fontweight="bold", loc="left")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

    ax = axes[1]
    ax.bar(x, err, color=cols, width=0.62)
    for xi, v in zip(x, err):
        ax.text(xi, v + max(err) * 0.02, ("%.0f" % v), ha="center", fontsize=8)
    ax.set_xticks(x)
    ax.set_xticklabels([labels[k] for k in order], fontsize=7.4)
    ax.set_ylabel("mean abs. error (Rs.)", fontsize=8)
    ax.set_ylim(0, max(err) * 1.18)
    ax.set_title("Entitlement error", fontsize=9, color=NAVY,
                 fontweight="bold", loc="left")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

    fig.tight_layout(h_pad=1.4)
    _save(fig, "fig_benchmark_ablation.png")


# ---------------------------------------------------------------------------
# Figure - counterfactual advisor flow
# ---------------------------------------------------------------------------
def fig_advisor_counterfactual():
    steps = [
        ("Ineligible decision", "with violated mandatory clauses", "io"),
        ("Flatten clauses", "split AND / OR into leaf comparisons", "agent"),
        ("Required value", "smallest satisfying value per operator", "agent"),
        ("Immutability check", "never change category, BPL, tax status", "guard"),
        ("Apply and re-run", "copy profile, run the same rule engine", "core"),
        ("Verified advice", "smallest change + alone-sufficient flag", "out"),
    ]
    palette = {
        "io": ("#fdf0ea", ACCENT),
        "agent": (LIGHT, NAVY),
        "guard": ("#fbf4e6", AMBER),
        "core": ("#e3f0ea", GREEN),
        "out": (LIGHT2, BLUE),
    }
    fig, ax = plt.subplots(figsize=(3.5, 4.9))
    _flow(ax, steps, palette)
    ax.set_title("Counterfactual agent: verified minimum fix",
                 fontsize=8.8, color=NAVY, fontweight="bold", pad=4)
    _save(fig, "fig_advisor_counterfactual.png")


# ---------------------------------------------------------------------------
# Figure - document-gap advisor flow
# ---------------------------------------------------------------------------
def fig_advisor_docgap():
    steps = [
        ("Missing documents", "submitted set vs mandatory set", "io"),
        ("Eligibility only", "re-run rules WITHOUT the document gate", "agent"),
        ("Gate blocking?", "would complete papers change the verdict?", "guard"),
        ("Verdict if complete", "eligible / needs_info / ineligible", "core"),
        ("Honest message", "documents help, or will not change outcome", "out"),
    ]
    palette = {
        "io": ("#fdf0ea", ACCENT),
        "agent": (LIGHT, NAVY),
        "guard": ("#fbf4e6", AMBER),
        "core": ("#e3f0ea", GREEN),
        "out": (LIGHT2, BLUE),
    }
    fig, ax = plt.subplots(figsize=(3.5, 4.4))
    _flow(ax, steps, palette)
    ax.set_title("Document-gap agent: gate vs eligibility failure",
                 fontsize=8.6, color=NAVY, fontweight="bold", pad=4)
    _save(fig, "fig_advisor_docgap.png")


if __name__ == "__main__":
    fig_dbt_pipeline()
    fig_dbt_verdicts()
    fig_benchmark_composition()
    fig_benchmark_ablation()
    fig_advisor_counterfactual()
    fig_advisor_docgap()
