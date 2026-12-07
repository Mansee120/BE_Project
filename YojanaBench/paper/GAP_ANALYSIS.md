# Gap Analysis — What the 11 Reference Papers Do Not Have, and What YojanaBench Adds

**Purpose.** This is the evidence base for the novelty claims in `paper/YojanaBench_paper.md`. For each reference paper in `C:\Users\Shree\Downloads\research paper` (13 PDFs → 11 distinct papers), it records (a) what the paper actually contributes, (b) the capabilities it does **not** provide, and (c) the specific YojanaBench feature that closes each gap.

**Reading the tables.** "✓" = the artefact provides it; "~" = partial/analogous; "—" = not addressed. Every YojanaBench cell is backed by a file path.

---

## 0. The archive at a glance

| File | Paper | Venue / ID | In this project? |
|---|---|---|---|
| `RP1.pdf` | LawBench: Benchmarking Legal Knowledge of LLMs | Fei et al., 2024 | ref [3] |
| `RP2.pdf` | GAIA: A Benchmark for General AI Assistants | Mialon et al., 2023 | ref [1] |
| `RP3.pdf` | DocVQA: A Dataset for VQA on Document Images | Mathew et al., 2021 | ref [2] |
| `RP4.pdf` | LegalBench | Guha et al., 2024 | ref [4] |
| `RP5.pdf` | Retrieval-Augmented Generation for LLMs: A Survey | Gao et al., 2023 | ref [5] |
| `RP6.pdf` = `RP 11.pdf` | First Impressions… (myScheme interfaces) | HCI+NLP 2025 | ref [8] — **byte-identical duplicate** |
| `RP7.pdf` = `00068-JurayjW.pdf` | Language Models and Logic Programs for Trustworthy Tax Reasoning | AAAI-26, arXiv:2508.21051 | **NEW → ref [17]** |
| `RP 8.pdf` | On Verifiable Legal Reasoning (SOLAR) | arXiv:2509.00710 | **NEW → ref [18]** |
| `RP 9.pdf` | Taxation Perspectives from LLMs (PLAT) | arXiv:2503.03444 | **NEW → ref [19]** |
| `RP 10.pdf` | Can LLMs Identify Tax Abuse? (Shelter Check) | AAAI-26, arXiv:2508.20097 | **NEW → ref [20]** |
| `Need_of_retrieval_augmented_generation_for_convers.pdf` | Need of RAG for conversational assistants for welfare schemes | IJSRA 2024 | ref [7] |

> **The four NEW papers are the dangerous ones** — they are prior art for *this project's own architecture*. The paper draft addresses them head-on in §2.3, §2.4 and §7.1 rather than leaving them uncited.

---

## 1. Capability matrix (11 papers × 12 capabilities)

| Paper | Verdicts (not spans) | Computed amount | Incomplete record → tri-state | Clause-ID provenance | Adversarial/edge items | Independent second path | Verified advice (re-run rules) | Shared answer key | Scoreable leaderboard | Post-disbursement per-citizen trace | Cost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GAIA [1] | — | — | — | — | — | — | — | ✓ | — | — | API |
| DocVQA [2] | — | — | — | — | — | — | — | ✓ | — | — | API |
| LawBench [3] | ~ | — | — | ~ | — | — | — | ✓ | — | — | API |
| LegalBench [4] | ~ | ~ | — | ~ | — | — | — | ✓ | — | — | API |
| RAG survey [5] | — | — | — | — | — | — | — | — | — | — | — |
| Multi-agent survey [6] | — | — | — | — | — | — | — | — | — | — | — |
| Vaishnav & Nathan [7] | — | — | — | — | — | — | — | — | — | — | API |
| myScheme interface [8] | — | — | — | — | — | — | — | — | — | — | — |
| Hybrid-RAG chatbot [9] | — | ~ | — | — | — | — | — | — | — | — | local |
| RF + RAG [10] | ~ | — | — | — | — | — | — | — | — | — | — |
| AgriGov [11] | — | — | — | ~ | — | — | — | — | — | — | — |
| **Jurayj et al. [17]** | ✓ | ✓ | — | ~ | — | ~ (solver) | — | ✓ (SARA) | — | — | API |
| **Sadowski & Chudziak [18]** | ✓ | ✓ | — | ✓ | — | ✓ | — | ✓ (SARA) | — | — | API |
| **Choi et al. [19]** | ✓ | — | — | — | ✓ graded | — | — | ✓ | — | — | API |
| **Blair-Stanek et al. [20]** | ✓ | — | — | — | ✓ adversarial | — | — | ✓ | — | — | API |
| DBT/fraud work [13][14][15][16] | — | ~ agg. | — | — | — | — | — | — | — | ~ aggregate | — |
| **YojanaBench** | **✓ tri-state** | **✓ deterministic** | **✓ first-class** | **✓ clause IDs** | **✓ 29 edge + 25 CF** | **✓ verified** | **✓ verified** | **✓ 247 items** | **✓ public** | **✓ 7-agent, per citizen** | **zero, offline** |

---

## 2. Paper-by-paper: what exists, what does not, what we add

### [1] GAIA (Mialon et al., 2023)
- **Has:** 466 real-world questions; exact ground truth; reproducible scoring; human-verified answer key.
- **Lacks:** domain documents; eligibility/entitlement reasoning; verdict labels; anything India-specific.
- **YojanaBench adds:** a *decision* unit of measurement (verdict + computed value + cited clauses) on top of GAIA's evaluation discipline — `data/qa/qa_benchmark.json`, `backend/agents/evaluation_agent.py`.

### [2] DocVQA (Mathew et al., 2021)
- **Has:** 50,000 extractive QA pairs over 12,000+ document images; the EM/F1 vocabulary.
- **Lacks:** span extraction only — no verdict, no arithmetic, no counterfactuals, no clause labels.
- **YojanaBench adds:** the same lexical metrics applied to *decisions*, plus entitlement error, document F1, ECE and edge/base splits.

### [3] LawBench (Fei et al., 2024)
- **Has:** 20 Chinese legal tasks across three cognitive levels — the "organise by difficulty" template.
- **Lacks:** Chinese law; no computed benefits; no counterfactuals; single-model prompting.
- **YojanaBench adds:** a 4-category schema (eligibility/entitlement/documents/appeal) with base-vs-edge split and per-category scoring — `reports/category_breakdown.csv`, `reports/edge_vs_base.csv`.

### [4] LegalBench (Guha et al., 2024)
- **Has:** 162 collaboratively built legal-reasoning tasks.
- **Lacks:** US case law; no government benefit rules; no document checklists; no numeric entitlements.
- **YojanaBench adds:** a domain benchmark whose items carry *actionable* labels (a missing field, a document, an appeal authority) — `data/schemes/*.json` + `data/qa/qa_benchmark.json`.

### [5] RAG survey (Gao et al., 2023)
- **Has:** the naive/advanced/modular taxonomy; the "retrieve then generate" prescription.
- **Lacks:** no domain benchmark; answer-similarity evaluation only.
- **YojanaBench adds:** hybrid BM25 + TF-IDF with clause identity preserved (`backend/retrieval.py`) and *decision-level* metrics instead of similarity alone.

### [6] Multi-agent survey (Guo et al., 2024)
- **Has:** agent profiling, communication, capability acquisition.
- **Lacks:** no welfare application; no verified benchmark to score an agent pipeline against.
- **YojanaBench adds:** a concrete 11-agent instance plus the measurement surface the survey says is missing — `backend/agents/`, `backend/leaderboard.py`, `benchmark.py`.

### [7] Vaishnav & Nathan (2024) — RAG for welfare-scheme popularisation
- **Has:** RAG chatbot over 2,980 scraped schemes; shows retrieval reduces hallucination; larger models better.
- **Lacks:** no human-verified key; no verdict labels; no entitlement computation; no counterfactuals.
- **YojanaBench adds:** ground truth with verdicts and amounts, and a rule engine that cannot hallucinate because it does not generate the decision.

### [8] myScheme interface study (Chaitra C R et al., 2025)
- **Has:** a real usability comparison (myScheme form vs conversational prototype, 15 users).
- **Lacks:** evaluates *usability*, not *correctness*; nothing checks the answer against the guideline.
- **YojanaBench adds:** the correctness half — a scored protocol, a public key, and clause-level citations that a user can check.

### [9] Hybrid-RAG scheme chatbot (Vaishnavi & Paramarthalingam, 2024)
- **Has:** BM25 + dense retrieval, cross-encoder reranking, rule-based personalisation over ~3,500 schemes.
- **Lacks:** the personalisation layer is a *filter*, not an *auditor*; no tri-state verdict; no cross-check; no scored entitlement; no benchmark.
- **YojanaBench adds:** the audit half — independent verification path, tri-state verdict, exact entitlement, ablation quantifying each.

### [10] Random Forest + RAG (Karunamurthy & Barath, 2026)
- **Has:** deterministic classifier decides, LLM only explains — the closest *architectural* cousin of this project in the Indian-scheme literature.
- **Lacks:** synthetic data; no human-verified key; no `needs_info`; no counterfactuals; no leaderboard.
- **YojanaBench adds:** a real answer key, the tri-state space, counterfactuals, document-gap advice, and a public leaderboard.

### [11] AgriGov (Bilal & Gopakumar, 2026)
- **Has:** trilingual structured scheme corpus (title, eligibility, process, documents, exclusions) — validates the *schema* design.
- **Lacks:** a dataset for translation/QA/retrieval; no verdict ground truth; no entitlement formulas; no edge cases; no evaluation pipeline.
- **YojanaBench adds:** the same structured-schema idea plus the *evaluation* half: verdict ground truth, formulas, edge cases and a scoring pipeline.

### [17] Jurayj, Holzenberger & Van Durme (2026) — Logic programs for tax reasoning ★ CLOSEST PRIOR ART
- **Has:** LLM → Prolog → symbolic solver; SARA (9 tax-code sections, 376 hand-crafted cases, 100 numeric); three parsing settings; a cost model based on real tax penalties; released code.
- **Lacks:** a *citizen* decision task; no incomplete-record handling (a Prolog key cannot express "one more document is needed"); the logic programs are hand-written by experts (a manual bottleneck); no welfare domain; no shared leaderboard.
- **YojanaBench adds:** the same separation of concerns in a citizen-facing domain, with a **tri-state verdict space** that a Prolog program cannot express, **incomplete records as a first-class case**, and a **shared answer key + leaderboard**. The trade is explicit: YojanaBench cannot adjudicate an un-encoded scheme, but it removes the parse step from the critical path and needs no frontier model.

### [18] Sadowski & Chudziak (2025) — SOLAR, ontology-based verifiable legal reasoning ★ CLOSEST PRIOR ART
- **Has:** multi-agent split (knowledge acquisition → knowledge application); ontology/TBox of statutes; symbolic inference; 76.4% vs 18.8% on SARA-numeric; reasoning-model gap cut 68.2 → 5.9 pp; variance σ 0.28 → 0.08; explicit expert inspection points.
- **Lacks:** a proof-of-concept on one task with a hand-built ontology; no benchmark release; no answer key others can score; no eligibility/incomplete-record case; no post-disbursement dimension.
- **YojanaBench adds:** the *same formalisation discipline* with a much lighter representation (pre-encoded JSON clauses rather than a per-domain ontology), a tri-state space, clause-ID provenance printed to the citizen, **advice that is verified by re-running the rules**, and a public scoring surface. YojanaBench's ablation (verification worth 1.78 pp) is the citizen-decision analogue of their measurement of formalisation.

### [19] Choi et al. (2026) — PLAT
- **Has:** 300 items from 100 Korean precedents (100 binary / 100 MCQ / 100 essay); graded difficulty; per-stage (IRAC) error analysis across 10 models; released on Hugging Face.
- **Lacks:** no computed benefit value; no missing-field state; a *diagnostic* of models, not a decision *system*; Korean tax.
- **YojanaBench adds:** per-category and edge/base scoring of a *system* rather than a model, plus the missing-field dimension PLAT does not model, and computed entitlements.

### [20] Blair-Stanek et al. (2026) — Shelter Check
- **Has:** 36 strategies / 193 analysis steps; three verification tests; **adversarial steps where every tested model produced 12–31/36 false positives** while an expert finds 0; first LLM-generated apparently novel tax strategy; released code+data.
- **Lacks:** fraud *discovery*, not citizen adjudication; ground truth is expert analysis, not a rule-engine verdict; no DBT/post-disbursement dimension.
- **YojanaBench adds:** the independent second decision path (`backend/agents/verification_agent.py`) and the document-gap analyzer, justified by exactly this finding — self-assessment is not verification. Also a citizen-facing money trace, which Shelter Check has no analogue of.

### [13]–[16] DBT, leakage and fraud
- **Have:** aggregate leakage measurement [13]; ML fraud detection at scale [14]; bank-side mule detection [15]; relational account-level mule reasoning [16].
- **Lack:** all aggregate or bank-internal; none joins a *welfare complaint* to a sanction order, a ledger and a credit record; none returns a citizen-facing verdict with a routed notice.
- **YojanaBench adds:** the 7-agent money trace with an 8-value verdict vocabulary, the explainable mule-ring rule (≥ 3 beneficiaries on a non-expected account), and escalation routing with deadlines — `backend/trace/`.

---

## 3. The eight claims, and what backs each

| # | Claim | Backed by | Falsified if… |
|---|---|---|---|
| 1 | No published benchmark scores welfare-scheme *decisions* with verdict + computed amount + cited clauses | `data/qa/qa_benchmark.json` (247 items, 168 scorable, 49 with values, `evidence_clause_ids` on every item) | a welfare benchmark with the same fields appears |
| 2 | No system treats an *incomplete* citizen record as a first-class case with named missing fields | `backend/condition_eval.py` (three-valued), `backend/agents/document_gap_agent.py` (unknown fields, verdict-if-complete), 3 `needs_info` items | a welfare system reports which field is missing |
| 3 | Verdict accuracy 0.994 with 0.0 entitlement error, at zero cost | `reports/overall_metrics.csv` | re-scoring on `data/qa/qa_benchmark.json` disagrees |
| 4 | Verification is worth 1.78 pp | `reports/ablation_comparison.csv` (`no_verification` row) | the ablation no longer shows the delta |
| 5 | Delegating arithmetic destroys the amount, not the verdict | `reports/ablation_comparison.csv` (`llm_math`: entitlement error 1235.49, verdict 0.994) | the naive proxy stops diverging |
| 6 | Edge/counterfactual items are the hard cases (28/29 vs 139/139) | `reports/edge_vs_base.csv` | edge accuracy rises to base |
| 7 | Only the 56 hand-authored items are an independent measure (0.196 answer acc., 0.256 token-F1) | `data/qa/qa_benchmark.json` (items 1–56 protected by `N_HAND = 56`) | the derived items' keys are shown to be independently authored |
| 8 | Nothing joins a welfare complaint to a sanction → credit trace with an explainable verdict | `backend/trace/` (7 agents, 8 verdicts, escalation table) | a published grievance system does this |

---

## 4. Where YojanaBench is *not* novel (state it yourself)

- **The separation of rule application from language generation.** Precedented by [17] and [18], and earlier by the classifier-decides/LLM-explains design of [10].
- **Formalising rules before use.** Precedented by [17] (Prolog) and [18] (ontology); YojanaBench's contribution is a *lightweight* version of it (offline JSON schemas) and evidence that it makes the frontier model unnecessary.
- **Hybrid BM25 + dense retrieval over government schemes.** Precedented by [9]; YojanaBench implements BM25 + TF-IDF cosine in pure Python.
- **Structured, multilingual scheme corpora.** Precedented by [11].
- **Benchmarking by cognitive difficulty / adversarial items.** Precedented by [3], [19] and [20].
- **Human-verified answer keys for a domain.** Precedented by [1]–[4]; YojanaBench's version is smaller but *decision-shaped*.

**Therefore the defensible claim is:** *to our knowledge, one of the first **open, reproducible benchmarks for welfare-scheme decision reasoning*** — not "the first verifiable rule engine", not "the first scheme assistant", and not "the first structured scheme corpus".

---

## 5. Reviewer-proof questions, answered in advance

| Likely reviewer question | Where the draft answers it | Substance of the answer |
|---|---|---|
| "Your answer key came from your own engine — circular." | §4.4, §6.4, §7.3 (construct validity) | 56 items are hand-authored and independent; the derived 191 are labelled as coverage/regression artefacts and reported separately (0.196 answer accuracy, 0.256 token-F1 on the independent block vs 0.994 decision accuracy). |
| "This is not a real benchmark — the guidelines are synthetic." | §7.3, §8 | Correct, and stated: they are rendered from schemas and are stand-ins for official PDFs; replacing them with official documents is future work. |
| "SolAR/Jurayj already do rule-grounded reasoning." | §2.3, §7.1 | Their method is precedented; ours is the citizen-decision variant with a tri-state space, incomplete-record handling, verified advice and an open key — and the trade (no runtime parsing) is stated explicitly. |
| "Your baselines are trivial." | §6.1, §6.3, §8.4 | Agreed: only constant baselines are scored so far; inviting frontier-model submissions is the first future-work item and the leaderboard is open with a documented format. |
| "Only one state scheme, one language." | §7.3, §8.2 | Bounded and stated; more state schemes and Hindi/Marathi items are future work. |
| "Is the `needs_info` state really first-class?" | §3.3, §5.5 | Mechanically: three distinct producers (unknown inputs, missing documents, path disagreement) with named missing fields and a computed verdict-if-complete; but only 3 ground-truth items exist, so a dedicated incompleteness benchmark is needed (§8.3). |
| "How is this different from myScheme?" | §2.5, §2.7 | Discovery and conversation versus an auditable decision with a key, citations and a money trace. |
