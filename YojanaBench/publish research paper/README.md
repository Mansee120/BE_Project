# Publish / research-paper output

This folder holds the **PDF of the submission draft**, kept outside `paper/` so it can
be found and sent without opening the source tree.

| File | What it is |
|---|---|
| `YojanaBench_ieee.pdf` | The **IEEE-format submission draft** (9 pages, two-column, Times New Roman): title/author block → abstract → sections I–IX → 20 references, with 4 tables and 1 figure. |
| `YojanaBench_ieee_full.pdf` | The earlier 16-page full IEEE draft with appendices A–F, kept for reference. |
| `YojanaBench_paper.pdf` | The earlier 19-page single-column ACL-format draft, kept for comparison. |

**How it was produced.** `python paper/make_ieee_pdf.py` renders
`paper/YojanaBench_ieee.md` with reportlab (no LaTeX required) and copies the
result here. Regenerate after any edit to the Markdown; the script fails loudly
if a referenced figure is missing.

**Where the sources are**

| Artefact | Path |
|---|---|
| IEEE submission draft, source of truth (Markdown) | `paper/YojanaBench_ieee.md` |
| Full 16-page IEEE draft (Markdown) | `paper/YojanaBench_ieee_full.md` |
| IEEEtran LaTeX source (same content) | `paper/YojanaBench_ieee.tex` |
| IEEE PDF renderer (reportlab) | `paper/make_ieee_pdf.py` |
| IEEEtran converter (Markdown → `.tex`) | `paper/make_ieee_tex.py` |
| Earlier ACL draft (Markdown) | `paper/YojanaBench_paper.md` |
| Earlier ACL LaTeX shell | `paper/YojanaBench_paper.tex` |
| Earlier ACL PDF renderer | `paper/make_paper_pdf.py` |
| Reusable pattern for the next paper | `paper/TEMPLATE_paper.md` |
| Gap matrix against the 11 reference papers | `paper/GAP_ANALYSIS.md` |
| Figures (regenerable) | `paper/make_figures.py` → `paper/figures/` |

**One source, two renderings.** `paper/YojanaBench_ieee.md` is the single source of
truth. `make_ieee_pdf.py` turns it into the PDF above; `make_ieee_tex.py` turns it
into `paper/YojanaBench_ieee.tex` for venues that require a LaTeX source. Both
renditions use the same figure/table span rules (an item whose natural width
exceeds one column becomes a full-width `figure*` / `table*`; a wide table taller
than one page stays in a column so it can break) and the same Times New Roman
metrics, so they agree on pagination-critical decisions. Tables are numbered in
order of appearance by both renderers. The document class is `journal` (venue:
IEEE Transactions on Technology and Society). The author block matches the
reference PDF layout: each of the four authors is listed one-by-one with name,
department, college, city/state/country, and e-mail in a 2×2 grid. The project
guide block (`Prof. Disha Nagpure`) appears below the authors with
`Dept. of Artificial Intelligence and Machine Learning`, `Alard College of
Engineering and Management`, and `Pune, Maharashtra, India` on page 1.

To compile the LaTeX yourself:

```bash
cd paper
pdflatex -interaction=nonstopmode YojanaBench_ieee.tex
pdflatex -interaction=nonstopmode YojanaBench_ieee.tex
```

**Before you submit** — prepare an anonymised copy if the venue is double-blind.
Every number in the PDF is generated from
`data/qa/qa_benchmark.json` and `reports/*.csv`, so if the benchmark is re-run,
re-run `python report.py` and then `python paper/make_ieee_pdf.py`.
