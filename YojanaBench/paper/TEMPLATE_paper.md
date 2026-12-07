# Research-Paper Template & Pattern (reusable for the next paper)

This is the **pattern** for turning a YojanaBench-style project into a submittable paper. It is deliberately generic: copy it, replace the `⟨…⟩` slots, and keep the *ordering discipline* — most weak papers fail because the contribution appears late, the gap is stated vaguely, or the limitation is buried.

`paper/YojanaBench_paper.md` is the filled instance. `paper/YojanaBench_paper.tex` is the LaTeX counterpart.

---

## 0. The pattern in one screen

```
1  Introduction ............ problem → 2 streams of related work → 3 named gaps → contributions → headline table
2  Related Work ............ group by CLOSEST FIRST, not chronologically; every subsection ends "Relevance / Limitation"
3  Problem Formulation ..... formal objects, the decision function, the verdict space, the metrics you will claim
4  Resource ................ the corpus + the annotation protocol + the generation protocol (and its disclosure)
5  System .................. pipeline, the parts that are deterministic, the parts that are optional
6  Evaluation .............. protocol → RQs → results tables → ablation → error analysis → cost
7  Discussion .............. what the closest prior art does that you don't → what you add → threats to validity
8  Limitations ............. numbered, each with a mitigation or a fix-commitment
9  Future Work ............. 6–8 items, each one sentence, ordered by value
10 Conclusion .............. restate the narrow claim, not the grandiose one
A–D Appendices ............ schema example · item example · reproduction commands · artifact-to-claim map
```

**Non-negotiable rules**

1. **The gap must be falsifiable.** "No prior work does X" is worthless; "no prior work scores welfare-scheme *decisions* with verdict + amount + cited clauses" is checkable. Every gap sentence must be answerable with a pointer to a paper.
2. **Cite your closest prior art first.** If a reviewer finds the paper you omitted, the paper is dead. Put it in §2 and explain the difference in §7.
3. **Never let a self-generated answer key inflate your headline.** Report the independent block separately and say why.
4. **Every number must point at a file.** Use the artifact-to-claim map (Appendix D) so a reviewer can re-derive everything.
5. **Name your own weaknesses before the reviewer does.** Limitations is a strength section, not a confession.

---

## 1. Section-by-section instructions

### Title
`<Dataset/System name>: <what it is> for <task> with <the 2–3 differentiating mechanisms>`
> YojanaBench: An Open Benchmark for Auditable Welfare-Scheme Decision Reasoning with Tri-State Verdicts, Clause-Cited Evidence, and Post-Disbursement Money Traces

**Rules:** the title is the abstract's first sentence. Name the *task* and the *mechanism*, not the adjectives. Avoid "Novel", "Advanced", "Intelligent".

### Abstract (150–250 words)
Write it last. Six beats:
1. The real-world problem (2 sentences, citizen-centred).
2. What exists and why it is insufficient (2 sentences, cite the closest prior art by name).
3. What you built (2 sentences, with the corpus numbers).
4. The method in one sentence (the differentiating mechanism).
5. The headline results as numbers (2 sentences).
6. The narrow claim (1 sentence).

**Checklist:** no undefined acronyms; every number appears in a table later; no "we propose to"; no superlatives.

### 1. Introduction
- **§1.1 The problem** — a concrete citizen's question, not a field survey. One paragraph, ≤ 150 words.
- **§1.2 What is missing** — name 2–3 streams of work and the gap between them. Use the G1/G2/G3 pattern: *no benchmark for the decision*, *no treatment of incomplete records*, *no post-hoc accountability*.
- **§1.3 This paper** — contributions as a numbered list C1…Cn, each naming the artefact, not the idea.
- **§1.4 Headline results** — a table. Readers who stop here should still get the result.

### 2. Related Work
Order: **closest technical precedent first**, then benchmarks, then domain systems, then surveys. For each subsection use the fixed triplet:

```
**Has:** what it contributes
**Lacks:** the specific capability it does not provide
**YojanaBench adds:** the feature that covers it
```

End with a capability matrix (one row per work, one column per capability) and a one-paragraph "positioning" statement.

### 3. Problem Formulation
Make it precise enough that someone could re-implement it. Required elements:
- the object of study as a tuple;
- the decision function, with the precedence order written out;
- the **verdict space** (this is where tri-state reasoning is argued);
- the computation functions;
- the evidence/provenance contract.

Use notation sparingly; a table or a short algorithm block is often better.

### 4. The Resource
- 4.1 construction pipeline and what is encoded;
- 4.2 item schema + **composition table** (categories, labels, edge tags, counterfactuals);
- 4.3 the auxiliary artefacts (demo cases, ledgers, registries);
- 4.4 **the generation protocol and its disclosure** — state exactly which items are human-authored and which are derived, and what the derived ones can and cannot be used to claim.

### 5. The System
- 5.1 architecture (name every component; include the "Figure 1" placeholder for a diagram);
- 5.2 the decision path (and what is *deterministic* — say it explicitly, reviewers will ask);
- 5.3 retrieval / evidence;
- 5.4 confidence and the human gate;
- 5.5 advisory outputs and **how they are verified**;
- 5.6 any post-hoc module (money trace);
- 5.7 interfaces, deployment, cost, reproducibility.

### 6. Evaluation
- 6.1 protocol: metrics with **exact definitions** (including denominators!);
- 6.2 research questions RQ1…RQn, one line each;
- 6.3 RQ1 results table + baselines;
- 6.4 **the honest split** (independent vs derived block);
- 6.5 RQ3 ablation with a Δ column and an interpretation paragraph per row;
- 6.6 RQ4 results;
- 6.7 efficiency/reproducibility.

**Rules:** report the denominator next to every rate. Never quote a percentage without its n. Put the ablation *before* the conclusion, and interpret each row in prose, not just the table.

### 7. Discussion
- 7.1 **what the closest prior art does that you do not** (protects the paper);
- 7.2 **what you add that nobody has** (the actual contribution);
- 7.3 **threats to validity** (construct / internal / external / baseline validity — use these four labels explicitly; they are standard in ACL/EMNLP).

### 8. Limitations
Numbered. Each limitation: the fact, the consequence, and either a mitigation or a commitment to fix it. Never apologise; bound the claim.

### 9. Future Work
6–8 bullets, each one sentence, ordered by *value to the community* (an open leaderboard beats a new model). Include the thing that would most improve the *evaluation* (e.g. "score frontier models on the same items").

### 10. Conclusion
Restate the **narrow** claim in the same words as the abstract. No new information. End with the falsifiable next step.

### Appendices
- **A** one full worked example of your primary data structure;
- **B** one full worked example of an evaluation item;
- **C** reproduction commands, copy-pasteable, in order;
- **D** artifact-to-claim map (claim → file path). This is the appendix reviewers reward most.

---

## 2. The gap-matrix pattern (reuse this method every time)

```
For each reference work R:
  (a) extract R's actual contribution from its abstract + results  → "Has"
  (b) list the capabilities R does NOT provide                     → "Lacks"
  (c) map one YojanaBench artefact to each missing capability      → "adds"
Then:
  build the capability matrix (works × capabilities)
  extract the union of missing capabilities → 3–8 gap statements G1..Gn
  map each G to a file in the repo
  write the "not novel here" section (what you reuse) — mandatory
  pre-answer 6–10 reviewer questions in a table
```

The "not novel here" section is the single highest-value part of this pattern: it converts a threat into a contribution.

---

## 3. The gap statements to reuse (YojanaBench wording)

| ID | Statement | Observed in |
|---|---|---|
| G1 | No benchmark scores Indian welfare-scheme reasoning with verdicts, entitlement values and cited clauses | [1][2][3][4] |
| G2 | Extraction ≠ decision — document QA never decides eligibility or handles missing information | [2][7][9] |
| G3 | Evaluation without truth — scheme chatbots are evaluated by similarity/usability, not against a human-verified key | [7][8][9][10] |
| G4 | No honesty about uncertainty — no first-class "needs information" verdict with the missing fields named | [7][9][10][12] |
| G5 | Decision/maths not separated or verified (now partly closed in tax law by [17][18] — not for welfare) | [7][9][10] |
| G6 | No post-disbursement accountability — nothing traces one complaint from sanction → credit | [13][14][15][16] |
| G7 | No reproducible comparison — no shared answer key or leaderboard | all of Theme C |
| G8 | No decision system for partially specified records — every verifiable-reasoning system assumes a complete case | [17][18][19][20] |

---

## 4. Submission checklist (before you send it)

- [ ] Every number in the abstract appears in a table.
- [ ] Every table has its source file named in the caption.
- [ ] The closest prior art is cited in §2 **and** discussed in §7.
- [ ] The independent block of the answer key is reported separately.
- [ ] Limitations mention the single biggest weakness of your own system.
- [ ] Reproduction commands were run from a clean clone by someone else (or by you, twice).
- [ ] Placeholders `⟨…⟩` are all gone; author names, affiliation, venue, and the "no funding / no conflict" statement are filled in.
- [ ] Figures are exported as PDF/PNG at publication resolution; no screenshots of code.
- [ ] The PDF is regenerated from the final Markdown (`python docs/make_pdfs.py`).
- [ ] Dataset and code have a licence, a CITATION file and a version tag.
- [ ] Anonymised copy prepared if the venue is double-blind (remove names, URLs, repo links).

---

## 5. Venue-flavour variants of the same content

| Venue | Length | Extra burden | Same artefacts |
|---|---|---|---|
| **ACL/EMNLP Findings** | 8 pages | no system-prompt appendix, 2 versions (short/long) | dataset, code, leaderboard |
| **ACM/JAIR** | 20–30 pages | full algorithm blocks, complexity, larger study | + larger human study |
| **IEEE Access / Springer** | 10–15 pages | more system engineering, deployment detail | + deployment + cost analysis |
| **Reproducibility track (MLSys/NeurIPS D&B)** | 10 pages | artifact evaluation, exact environment | + Docker, seeds, hardware |

Nothing above changes the *content* — only the depth of the engineering sections. Write the long version once (§4–§6 fully detailed), then compress.
