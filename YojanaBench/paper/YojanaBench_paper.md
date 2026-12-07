# YojanaBench: An Open Benchmark for Auditable Welfare-Scheme Decision Reasoning with Tri-State Verdicts, Clause-Cited Evidence, and Post-Disbursement Money Traces

> **Status:** submission draft. Placeholders marked `⟨…⟩` must be filled in (author list, affiliation, venue, anonymisation, camera-ready figure files).
> **Every number in this draft is reproduced from the artefacts in this repository** (`data/`, `reports/`, `backend/`) and can be re-derived with the commands in Appendix C. The companion gap analysis is in `paper/GAP_ANALYSIS.md`; the reusable submission skeleton is in `paper/TEMPLATE_paper.md` and `paper/YojanaBench_paper.tex`.

⟨Author One⟩¹, ⟨Author Two⟩²
¹⟨Affiliation 1⟩  ²⟨Affiliation 2⟩
{⟨email⟩}

---

## Abstract

A welfare scheme decides a citizen's entitlement, but the decision is rarely reproducible: the rules live in PDFs, the arithmetic is implicit, and "the system says no" comes with no traceable justification. Existing AI work on government schemes mostly stops at *discovery and conversation*, and the recent move toward verifiable, neuro-symbolic reasoning over statutory rules [Jurayj et al., 2026; Sadowski & Chudziak, 2025] has been confined to tax law, where the ground truth is a hand-written logic program and every case is fully specified. We present **YojanaBench**, an open benchmark and reference system for *decision* reasoning over Indian welfare-scheme documents. The corpus encodes 36 schemes as 79 eligibility clauses, 41 entitlement rules, 121 required-document entries and 101 appeal levels, each with a stable clause identifier, and pairs it with 247 question–answer items (56 hand-authored, including all 29 boundary/edge cases and all 25 counterfactuals, and 191 derived from the rule schemas), 65 ready-to-run demo applications, and a 20-transaction Direct Benefit Transfer ledger. The reference pipeline is a multi-agent architecture in which a deterministic three-valued rule engine — never a language model — produces the verdict and the benefit amount, an independent verification agent re-derives the decision from a separate code path, every verdict cites the clause identifiers that decided it, and a seven-agent money-trace module continues the story after the money is paid. Across the 247 items the system reaches **99.4% verdict accuracy (167/168 scorable items), 0.0 absolute entitlement error, 1.0 document F1 and 0.036 calibration error**, at zero inference cost and fully offline. Ablations show that removing verification costs 1.78 accuracy points and that replacing deterministic arithmetic with a language-model-style estimator raises entitlement error from 0 to 1,235.49. Our contribution is not the first rule-grounded welfare assistant — it is the first *open, scoreable* one: a tri-state verdict space that admits "we need one more document", clause-level provenance, counterfactual and document-gap advice verified by re-running the rules, and a post-disbursement money trace with a citizen-facing escalation notice.

**Keywords:** welfare schemes, decision benchmarks, neuro-symbolic reasoning, multi-agent systems, rule-based verification, DBT, explainability, RAG

---

## 1. Introduction

### 1.1 The problem

Government welfare schemes in India — pensions, scholarships, ration entitlements, maternity benefits, income support — convert a set of statutory and administrative rules into a decision about a specific person: *are you eligible, for how much, on what grounds, and if you say no, who do I complain to?* For the citizen this is a high-stakes question; for the state it is a high-volume one. The information exists, but it is fragmented across guideline documents, circulars and portals, and the decision itself is usually undocumented.

The last five years have produced two largely separate research streams that each address part of this:

1. **Retrieval and conversation** over scheme documents. Chatbots and RAG systems over government scheme corpora [Vaishnav & Nathan, 2024; Vaishnavi & Paramarthalingam, 2024; Karunamurthy & Barath, 2026; Bilal & Gopakumar, 2026] and the official PM-KISAN assistant demonstrate that grounded answers are achievable and are already a government service. What they do not provide is a way to check whether the *decision* is right, a way to compute the amount, or a way to express "the record is insufficient".
2. **Verifiable reasoning over statutory rules**, mostly in tax law. Jurayj, Holzenberger & Van Durme [2026] translate US tax statutes into Prolog programs that a symbolic solver executes; Sadowski & Chudziak [2025] formalise statutes into an ontology that a multi-agent pipeline queries, lifting foundation-model accuracy on the SARA benchmark from 18.8% to 76.4%. These are the closest methodological precedents to our architecture — and they make the honest positioning of this paper clear: the *method* is precedented; the *artefacts* for welfare schemes are not.

### 1.2 What is missing

We surveyed eleven published papers spanning general QA benchmarks (GAIA [Mialon et al., 2023]), document QA (DocVQA [Mathew et al., 2021]), legal-reasoning benchmarks (LawBench [Fei et al., 2024], LegalBench [Guha et al., 2024]), the RAG and multi-agent method surveys [Gao et al., 2023; Guo et al., 2024], Indian scheme-access systems [Vaishnav & Nathan, 2024; Chaitra C R et al., 2025; Vaishnavi & Paramarthalingam, 2024; Karunamurthy & Barath, 2026; Bilal & Gopakumar, 2026], the verifiable-statutory-reasoning line [Jurayj et al., 2026; Sadowski & Chudziak, 2025], statutory reasoning benchmarks [Choi et al., 2026; Blair-Stanek et al., 2026] and DBT leakage and fraud research [Ahmad & Deodhar, 2026]. The detailed comparison is in `paper/GAP_ANALYSIS.md`; the three gaps that matter here are:

- **G1 — No decision-level welfare benchmark.** Benchmarks exist for general questions, document span extraction and legal reasoning, and hand-built keys now exist for statutory reasoning in tax law, but none scores *scheme-eligibility decisions* with a computed benefit value, cited clauses and a verdict label.
- **G2 — No treatment of incomplete records.** Every verifiable-reasoning system we surveyed assumes a fully specified case: SARA's cases, PLAT's precedents and Shelter Check's strategies all have all the facts. A citizen's application usually does not. The correct answer is frequently "one more document is needed" — and, more subtly, "supplying that document will not change the outcome".
- **G3 — No post-disbursement accountability.** Fraud and DBT research is bank-centred and aggregate; grievance systems are form-centred and stop at "complaint registered". Nothing joins a welfare complaint to the sanction order, the ledger and the credit record and returns an explainable verdict with a routed notice.

### 1.3 This paper

We contribute:

- **C1 — A structured scheme corpus with stable clause identity.** 36 Indian welfare schemes encoded as machine-readable schemas (79 eligibility clauses, 41 entitlement rules, 121 required-document entries, 101 appeal levels across 21 categories) together with 36 clause-tagged guideline documents, so that every claim a system makes can be pointed at a specific numbered clause.
- **C2 — A benchmark of decision questions with verdict ground truth.** 247 items across four categories (eligibility, entitlement, documents, appeal), including 29 boundary/edge items and 25 counterfactuals, all hand-authored, plus 65 runnable demo applications and a 20-transaction DBT ledger.
- **C3 — A deterministic, auditable multi-agent reference system.** A three-valued rule engine decides; a separate verification agent re-derives the decision by a different code path; entitlement arithmetic is computed in Python; hybrid BM25 + TF-IDF retrieval preserves clause identifiers; a language model is optional and may only rephrase. The system runs offline at zero marginal cost.
- **C4 — Advisory outputs that are verified rather than asserted.** A counterfactual advisor proposes the smallest change that would flip an ineligible verdict and verifies it by re-running the rules; a document-gap analyzer states whether submitting the missing papers would actually change the verdict.
- **C5 — An open evaluation protocol and leaderboard.** Six metrics computed by a single shared scorer (verdict accuracy, answer accuracy, token-F1, entitlement error, document-F1, ECE), an item-level result file, an ablation harness, and a public leaderboard with a documented submission format, so a third party can be scored on exactly the same items.

### 1.4 Headline results

| Metric | Value | Notes |
|---|---|---|
| Verdict accuracy | **0.994** (167/168 scorable items) | 79 of 247 items are informational (no verdict label) and excluded |
| Entitlement error (absolute) | **0.0** | mean \|predicted − reference\| over items with a reference value |
| Document F1 | **1.0** | set overlap on mandatory document names, 40 document items |
| Calibration ECE (5 buckets) | **0.036** | over verdict-scored items |
| Answer accuracy (token-F1 ≥ 0.5) | 0.794 | **0.196 on the hand-authored block only** (§6.4) |
| Token-F1 / Exact Match | 0.757 / 0.628 | same caveat as above |
| Edge-case accuracy | 0.966 (28/29) | all 29 edge items are hand-authored |
| Baseline: always eligible | 0.667 | trivial baseline, same items |
| Ablation: no verification | 0.976 (**−1.78 pp**) | also removes the missing-document gate |
| Ablation: LLM-style arithmetic | 0.994, entitlement error **1,235.49** | verdicts unchanged, amounts destroyed |
| Test suite | 145 tests, 9 files | `pytest -q` |

The headline claim of this paper is deliberately narrow: **a fully offline, zero-cost, rule-grounded pipeline can decide welfare-scheme cases with essentially perfect accuracy on the decision and the amount, and the remaining work in the field is not accuracy but open measurement** — shared answer keys, scoreable protocols, and honest treatment of incomplete records.

---

## 2. Related Work

### 2.1 Benchmarks for questions, documents and legal reasoning

**GAIA** [Mialon et al., 2023] established the modern template for a benchmark: real questions, exact ground-truth answers, reproducible scoring, and a human-verified answer key. **DocVQA** [Mathew et al., 2021] defined the vocabulary of document QA — exact match and token-F1 over 50,000 questions on 12,000+ document images — and established the *extractive* nature of document QA: the answer is a span of the page. **LawBench** [Fei et al., 2024] organises a domain benchmark by cognitive difficulty, and **LegalBench** [Guha et al., 2024] demonstrates community-built task collections with clear labels.

YojanaBench inherits the *evaluation discipline* of these benchmarks and departs from their *task definition*: the unit of measurement is a decision, not a span. Every item carries a verdict label from a three-way space, a computed entitlement value where one exists, and the identifiers of the clauses that justify it. A span-extraction model that perfectly reproduces the guideline sentence has not solved the task; it has not decided anything.

### 2.2 Grounding and orchestration: RAG and multi-agent systems

The RAG survey of Gao et al. [2023] organises retrieval-augmented generation into naive, advanced and modular paradigms and is the standard citation for why a model should read the rulebook before answering. The multi-agent survey of Guo et al. [2024] catalogues how agents are profiled, how they communicate and how capabilities are acquired, and is the standard citation for decomposing a task into specialised agents under an orchestrator. YojanaBench implements both patterns — hybrid lexical/semantic retrieval that preserves clause identifiers, and a specialist-agent pipeline merged by a single orchestrator — and adds the element the surveys note is missing: a way to *score* the pipeline against ground truth.

### 2.3 Verifiable, logic-grounded reasoning over statutory rules

The closest prior art to our architecture appeared in 2025–2026 and must be stated precisely.

Jurayj, Holzenberger & Van Durme [2026] frame statutory reasoning as *semantic parsing*: a language model translates plain-text statutes and case facts into executable Prolog, and a symbolic solver computes the answer. They evaluate on **SARA** (StAtutory Reasoning Assessment) — nine sections of the US federal tax code with 376 hand-crafted cases, of which 100 require computing a numeric tax obligation — and compare direct solving, zero-shot parsing and few-shot parsing with gold statute translations. They also price inference against real-world penalties for tax errors and release their code. The result is a neuro-symbolic system that is auditable by construction, and it establishes that separating "parse the rule" from "apply the rule" is a viable engineering pattern rather than a slogan.

Sadowski & Chudziak [2025] pursue a parallel design, **SOLAR**, in which specialised agents first extract legal concepts and formalise conditional rules into an ontology (TBox), and a second stage maps case facts onto that schema, performs symbolic inference to derive entailed conclusions, and produces the final answer with a programmatic interpreter. On the numeric part of SARA, foundational models reach 76.4% average accuracy against 18.8% zero-shot, narrowing the gap to reasoning models from 68.2 to 5.9 points and reducing accuracy variance from σ = 0.28 to σ = 0.08. Each stage is an explicit inspection point a domain expert can check.

### 2.4 Benchmarks for statutory judgment and strategy verification

**PLAT** [Choi et al., 2026] is a 300-item benchmark built from 100 Korean court precedents about the legitimacy of punitive additional tax penalties — 100 binary-choice, 100 multiple-choice and 100 essay items — designed for cases where the statute does not resolve the issue and precedents must be weighed. Across ten models, baseline capability is limited, worst where conflicting issues demand a holistic reading of statute and facts; models struggle with the Application and Conclusion stages of IRAC even for o3 with inference-time scaling. The dataset is released.

**Shelter Check** [Blair-Stanek et al., 2026] is a domain-expert-crafted dataset of 36 real-world tax-minimisation strategies and 193 analysis steps, each with the enabling legal authorities, background facts, goal and steps, used to test analysis verification, goal verification and *adversarial* step verification. The adversarial result is the most instructive for our design: every model tested (o3, Claude 4, Gemini 2.5, Llama 3.3-70B) produced false positives on 12–31 of 36 adversarial steps where a domain expert finds none. The same paper also reports the first LLM-generated apparently novel tax strategy — a reminder that in a compliance setting, model output can be novel, persuasive and wrong.

### 2.5 AI for Indian welfare-scheme access

Vaishnav & Nathan [2024] built a RAG chatbot over 2,980 scraped government schemes and showed that retrieval augmentation substantially reduces hallucination relative to a bare LLM. The myScheme interface study [Chaitra C R et al., 2025] compares the official myScheme form flow with a conversational prototype and finds citizens prefer the conversational interface, but evaluates *usability*, not correctness. A hybrid-RAG scheme chatbot [Vaishnavi & Paramarthalingam, 2024] combines BM25 with dense retrieval and adds a rule-based personalisation filter; a Random-Forest-plus-RAG recommender [Karunamurthy & Barath, 2026] separates the deterministic classifier (decides) from the LLM (explains); AgriGov [Bilal & Gopakumar, 2026] shows the value of structured, multilingual scheme schemas for translation and retrieval; and the Government of India's PM-KISAN assistant confirms that scheme Q&A is now an official service.

The common limitation is the same in all of them: they answer, filter, recommend or translate. None publishes a scored decision protocol, and none represents the case where the citizen's record is insufficient.

### 2.6 DBT, leakage and fraud

Impact assessment of DBT in Haryana [IJCRT, 2023] quantifies the stakes — identity-linked transfers saving ₹1,200 crore, with only a fraction of every rupee historically reaching the intended recipient. AI/ML work on social-protection integrity [IJCSP, 2025] reports large reductions in false beneficiary inclusion, and the RBI's **MuleHunter.AI** operationalises mule-account detection at scale. Ahmad & Deodhar [2026] show that a mule's individual transfers look ordinary and that what reveals the account is its relationships and temporal shape, and argue that production systems remain largely rule-based. All of this is bank-centred and aggregate; the citizen's question — *the record says I was paid, so where is my money?* — is not answered by any of it.

### 2.7 Positioning

Table 1 summarises the positioning. Rows are works; columns are capabilities. The pattern is consistent: the *capabilities* exist in adjacent domains, the *combination* does not exist for welfare schemes, and nothing is published as a shared, scoreable key.

**Table 1 — Capability comparison against the surveyed literature** (✓ = provided, ~ = partial, — = not addressed)

| Work | Domain | Decision label | Computed amount | Incomplete records | Clause-level provenance | Adversarial items | Shared answer key | Scoreable leaderboard | Post-disbursement trace |
|---|---|---|---|---|---|---|---|---|---|
| GAIA [2023] | general QA | — | — | — | — | — | ✓ | — | — |
| DocVQA [2021] | document spans | — | — | — | — | — | ✓ | — | — |
| LawBench [2024] | Chinese law | ~ | — | — | ~ | — | ✓ | — | — |
| LegalBench [2024] | US law | ~ | ~ | — | ~ | — | ✓ | — | — |
| RAG survey [2023] | method | — | — | — | — | — | — | — | — |
| Multi-agent survey [2024] | method | — | — | — | — | — | — | — | — |
| Scheme chatbots (2024–2026) | IN schemes | — | ~ | — | — | — | — | — | — |
| myScheme interface study [2025] | usability | — | — | — | — | — | — | — | — |
| Jurayj et al. [2026] | US tax | ✓ | ✓ (Prolog solver) | — | ~ (program trace) | — | ✓ (SARA) | — | — |
| Sadowski & Chudziak [2025] | US tax | ✓ | ✓ | — | ✓ (ontology) | — | ✓ (SARA) | — | — |
| PLAT [2026] | KR tax | ✓ | — | — | — | ✓ (graded) | ✓ | — | — |
| Shelter Check [2026] | US tax | ✓ | — | — | — | ✓ (adversarial) | ✓ | — | — |
| DBT/fraud work (2023–2026) | banking | — | ~ (aggregate) | — | — | — | — | — | ✓ (aggregate) |
| **YojanaBench (this work)** | **IN welfare** | **✓ tri-state** | **✓ deterministic** | **✓ first-class** | **✓ clause IDs** | **✓ 29 edge + 25 CF** | **✓ 247 items** | **✓ public** | **✓ 7-agent, per citizen** |

The one row that is fully marked in every column is the row we contribute; the columns it fills are precisely the ones left empty by the row above it.

---

## 3. Problem Formulation

### 3.1 The object of study

A welfare scheme *S* is a tuple *(C, R, D, A)*:

- **C** = set of eligibility clauses, each *c* = (*id*, *text*, *field*, *operator*, *value*, *mandatory*);
- **R** = set of entitlement rules, each with a *compute* specification (type, value, unit, period) and an optional guard *when*;
- **D** = set of required documents, each with a *mandatory* flag;
- **A** = ordered appeal hierarchy with authorities and deadlines.

An **applicant profile** *x* is a partial map from field names to values. A **case** is (*S*, *x*, *D_sub*), where *D_sub* ⊆ *D* is the set of documents the citizen submitted.

### 3.2 Three-valued clause evaluation

Clause evaluation is a three-valued function *δ(c, x) ∈ {T, F, ?}*. For a comparison clause with field *f*, operator *op* and value *v*:

> if *f* ∉ *x* or *x*(*f*) is null → **?**
> otherwise evaluate *op*(*x*(*f*), *v*) under the comparator table, mapping *true* → **T**, *false* → **F**

Compound clauses use Kleene-style semantics: **and** is *F* if any operand is *F*, else *?* if any operand is *?*, else *T*; **or** is *T* if any operand is *T*, else *?* if any operand is *?*, else *F*. An unsupported operator or an incompatible type yields *?* rather than an exception — the audit must degrade to "unknown", never crash.

The comparator set is {lt, lte, gt, gte, eq, ne, in, not_in, contains} plus the boolean literals is_true, is_false, and the compound operators and, or. String comparison is case-insensitive after whitespace stripping; a string compared against a list is matched case-insensitively.

### 3.3 Verdict space and decision function

The scheme-level decision aggregates clause outcomes *δ(C, x)*:

> **ineligible** if any *mandatory* clause is *F*;
> **needs_info** if no *mandatory* clause is *F* but at least one is *?*, or a mandatory document is missing, or the two independent decision paths disagree;
> **eligible** otherwise.

The three-way space is the paper's first substantive design claim. Binary eligibility is the wrong abstraction for a partial record: "ineligible" conflates "provably not eligible" with "we cannot yet tell", and a citizen cannot act on the latter. The third state, *needs_info*, is produced by three mechanistically distinct conditions — unknown rule inputs, missing mandatory documents, and inter-agent disagreement — and the system additionally reports *which* fields or documents are responsible, plus what the verdict would be if they were supplied (the **verdict-if-complete**).

### 3.4 Entitlement computation

Entitlement is a deterministic function of the selected rule and the profile. The rule set supports five computation types — *fixed_amount*, *per_member* (value × family size), *wage_days* (wage × days), *coverage*, and *tiered* (first matching tier) — with a unit and period attached to the result (e.g. `INR/month`, `kg/month`). A rule may carry a guard *when*; the first rule whose guard holds is applied. If no rule matches, the entitlement is 0 with an explicit "no entitlement rule matched the applicant profile" formula. Crucially, entitlement is computed **only** when the verdict is *eligible*, and **only** by code.

### 3.5 Evidence and provenance

Each clause, rule and document carries a stable identifier (`<KEY>-C<n>`, `<KEY>-E<n>`, `<KEY>-D<n>`, `<KEY>-APL<level>`) that appears verbatim in the rendered guideline document. A verdict therefore returns a set of *evidence clause identifiers* — the retrieved clauses that justify it — and a notice renders them under a "Cited clauses (provenance)" line. This is the property that makes the output auditable by a human: the citizen (or a reviewing officer) can open the cited clause and check the reasoning by hand.

---

## 4. The YojanaBench Benchmark

### 4.1 Corpus construction

Schemes were selected to span the high-volume central welfare programmes and 21 semantic categories (pension, livelihood, nutrition, credit, employment, scholarship, food, housing, agriculture, insurance, energy, skill, labour, water, women, health, banking, maternity, sanitation, savings, entrepreneurship). Each scheme was encoded as a schema (§3.1) and rendered deterministically into a clause-tagged guideline document by `scripts/build_guidelines.py`, so the text and the structured form cannot drift apart.

**Table 2 — Corpus statistics** (from `data/csv/*.csv`)

| Artefact | Count | Detail |
|---|---|---|
| Schemes | 36 | 35 central, 1 state (Maharashtra) |
| Eligibility clauses | 79 | all mandatory; operators: eq 31, gte 22, lte 13, in 7, is_false 3, lt 1, and 1, or 1 |
| Entitlement rules | 41 | fixed_amount 31, coverage 7, wage_days 1, tiered 1, per_member 1; 12 carry a `when` guard |
| Required documents | 121 | 118 mandatory, 3 optional; 41 distinct document names |
| Appeal levels | 101 | 2–3 levels per scheme; deadlines 15–120 days |
| Guideline documents | 36 | 54,703 characters total |
| Categories | 21 | largest: pension 5 |

### 4.2 Question items

Each of the 247 items records: `id`, `scheme_id`, `category`, `question`, `reference_answer`, `verdict`, `entitlement_value`, `entitlement_unit`, `evidence_clause_ids`, `edge_case`, `counterfactual_of`, and an `applicant` profile. Categories are eligibility (114), entitlement (54), documents (40) and appeal (39). Verdict labels are eligible (112), ineligible (53), informational (79 — the documents and appeal items, which have no applicant and therefore no verdict) and needs_info (3). The 168 items with a scorable verdict form the denominator for verdict accuracy; the 79 informational items are scored on answer text and document F1 only.

**Table 3 — Item composition**

| Group | n | eligibility | entitlement | documents | appeal | edge tags | counterfactuals |
|---|---|---|---|---|---|---|---|
| Hand-authored | 56 | 31 | 18 | 4 | 3 | 29 | 25 |
| Rule-derived | 191 | 83 | 36 | 36 | 36 | 0 | 0 |
| **Total** | **247** | **114** | **54** | **40** | **39** | **29** | **25** |

**Edge cases** are tagged by the boundary they probe: `category_swap` (8), `boundary_age` (8), `exclusion` (5), `missing_document` (3), `boundary_income` (2), `boundary_disability` (1), `boundary_class` (1), `overlapping_schemes` (1). **Counterfactuals** are items that differ from a base item in exactly one field and ask what the outcome would be if that field changed; 25 such items accompany 25 base items. All 29 edge items and all 25 counterfactuals are hand-authored, which is by design: a generator that enumerates the rule space cannot produce the cases where the rule space is *almost* satisfied.

**Figure 2 — benchmark composition** (`paper/figures/figure2_composition.pdf`; regenerate with `python paper/make_figures.py`): category distribution on the left, answer-key provenance on the right. The right panel is the honesty panel of this paper — only the green block is an independent measurement.

### 4.3 Demo applications, DBT ledger and registry

65 demo applications (5 hand-authored, 60 generated) cover all 36 schemes; each records the applicant profile, the submitted document list and a human-readable label of the expected outcome, so a demonstration can be run without typing. A synthetic but structurally faithful DBT ledger of 20 transactions across 12 beneficiaries records, per disbursement, the sanctioned and credited amounts, the expected and actual credited account, the payee name, the channel and a status in {credited (9), diverted (5), not_credited (3), partial (2), failed (1)}. Four records credit to a shared account labelled with an entity name — the deliberate mule-ring fixture.

### 4.4 The generation protocol, and why it is disclosed

Items are produced by `scripts/gen_qa.py`, which preserves the first 56 items byte-for-byte (`N_HAND = 56`) and derives the remainder by running the production pipeline over hand-specified applicant profiles (83 profiles across 36 schemes), one entitlement item per scheme, and one templated documents and one templated appeal item per scheme. The consequence must be stated plainly: **for the 191 derived items, the reference answer is produced by the same deterministic engine that the pipeline under evaluation uses.** Their text metrics are therefore near-perfect by construction and carry no independent evidence about answer quality. Their value is coverage (all 36 schemes, all four categories, all computation types) and regression detection, not measurement. The honest measure of free-text answer quality is the 56 hand-authored items, which are not derived from the engine; §6.4 reports them separately. We make this split a permanent, machine-readable property of the dataset rather than a footnote.

---

## 5. The Reference System

### 5.1 Architecture

The system is a multi-agent pipeline of eleven agent classes: eight core agents (corpus, intake, retrieval-augmented generation, entitlement, verification, orchestrator, evaluation, appeal), two advisory agents (counterfactual, document-gap) and one notification agent. The corpus agent runs offline at start-up; the online path executes intake → retrieval → entitlement → verification → orchestration → appeal → counterfactual → document-gap → notification, and every step is timed and logged into a per-case trace.

**Figure 1 — pipeline** (`paper/figures/figure1_pipeline.pdf`; regenerate with `python paper/make_figures.py`). The only two places a language model may be used are (i) rephrasing the orchestrator's deterministic explanation and (ii) drafting a free-form notice; both have deterministic fallbacks, and if no model is reachable the system behaves identically apart from phrasing.

### 5.2 Deterministic decision path

The entitlement agent evaluates all clauses with the three-valued engine, applies the precedence of §3.3, and computes the amount with the rule's computation type. The verification agent then **re-derives the decision by a separate code path**: it iterates the raw clause list itself, evaluates each clause directly rather than consuming the entitlement agent's per-clause results, short-circuits on the first *F*, and continues scanning for *?* even after recording a needs_info condition. Agreement is a boolean; disagreement demotes the verdict to *needs_info*, removes the agreement bonus from the confidence score, flags the case for human approval, and adds an explicit "agent disagreement requires human review" line to the explanation. The two paths are not redundant: they fail differently, which is what makes the check informative.

### 5.3 Retrieval with preserved clause identity

Retrieval is a dependency-free hybrid: BM25 (*k₁* = 1.5, *b* = 0.75, smoothed IDF) and TF-IDF cosine, each min–max normalised and combined with equal weights (0.5/0.5). The tokenizer keeps alphanumerics and percent signs (so "80%" survives) and drops 33 stopwords. Critically, the retriever **never renumbers**: each hit carries the original clause identifier, and the orchestrator copies those identifiers into `evidence_clause_ids` and thence into the notice. Retrieval filters by scheme and by clause type; the audit path retrieves 10 clauses, of which 6 are used in the default answer path.

### 5.4 Confidence and the human gate

Confidence is a deterministic function of the evidence, not a model output: base 0.5; +0.2 when evidence exists; +0.15 when the two decision paths agree; +0.15 when the verdict is *ineligible* on a failed mandatory clause; +0.1 when the verdict is *eligible* with a computed entitlement; +0.05 when documents were explicitly submitted and complete; −0.2 on disagreement; clamped to [0.05, 0.98]. A case is routed to human approval when confidence falls below 0.60, the paths disagree, or a high-severity document-integrity flag is raised.

### 5.5 Advisory agents: verified, not asserted

**Counterfactual advisor.** For an ineligible verdict, the advisor decomposes compound clauses into leaves, computes the *minimal* satisfying value for each violated clause given its operator and direction (e.g. `gte` → the threshold, "increase"; `lt` → threshold − 1, "decrease"; `eq`/`in` → the admissible value, "set"), and separates actionable fields from immutable ones (category, gender, widowhood, income-tax-payer status, institutional landholding, SECC listing are never proposed as changeable; an age reduction is refused as physically impossible). It then **verifies its own advice**: the proposed changes are applied to a copy of the profile and the rules are re-run, and a suggestion is marked *alone sufficient* only if a single-field probe re-evaluates to a non-failing state. Advice is therefore a checked statement about the rule set, not a plausible-sounding suggestion.

**Document-gap analyzer.** This agent answers the question a citizen actually asks at the counter: *will submitting these papers even change the verdict?* It reports the missing documents in priority order, the underlying verdict if documents were complete, and whether the document gate is blocking (as opposed to the applicant already failing a mandatory rule). A missing document that cannot change the outcome is reported as such.

### 5.6 Post-disbursement money trace

Seven further agents answer the question that follows a positive verdict: *the government says it paid — where is the money?* Intake normalises the complaint and resolves the beneficiary; a lookup agent finds the disbursement by UTR or by beneficiary-plus-scheme; a credit-check agent asks whether the money reached the beneficiary's own registered account (comparing account digits and normalised names, and flagging payees that look like an entity); a reconciliation agent computes shortfall and credited ratio; a fraud agent detects diversion, duplicate UTRs and **mule rings** (an account that is not the expected one but is credited for **three or more distinct beneficiaries**); an orchestrator fuses the findings into a verdict with confidence and a recommended action; and a notice agent drafts the escalation letter routed to the authority appropriate to the verdict, with a deadline (for example, a diversion goes to the District Grievance Cell and the Bank Fraud Desk within 15 days, whereas a "not credited" case goes to the Scheme Nodal Officer or Branch Manager within 30). The verdict vocabulary is eight-valued: `received`, `not_credited`, `partial`, `diverted`, `failed`, `multiple`, `not_found`, `needs_info`.

### 5.7 Interfaces, deployment and reproducibility

The system exposes 42 HTTP routes, including a single-case audit endpoint, benchmark execution, ablation, a policy sandbox for what-if threshold changes, a leaderboard, complaint filing with role-scoped access (beneficiary vs officer, stdlib PBKDF2-SHA256 with 200,000 iterations and HMAC-signed 12-hour bearer tokens), an appeal register, a multilingual voice assistant, and notification channels that fall back to a dry-run outbox when no SMTP/IMAP server is configured. The test suite comprises 145 tests across nine files and covers the rule engine, agents, API, document integrity, the money trace, notifications and the policy sandbox. There is no vector database, no embedding model, and no model-serving dependency: the pipeline is pure Python over JSON and text, so a reviewer can reproduce every number in this paper on a laptop with no network access and no API key.

---

## 6. Evaluation

### 6.1 Protocol and metrics

All items are executed by the same pipeline and scored by a single shared scorer, which is also the scorer used for third-party submissions. We report:

- **Verdict accuracy** — over items with a scorable ground-truth verdict (168 of 247).
- **Answer accuracy** — fraction of items with token-F1 ≥ 0.5 against the reference answer.
- **Token-F1** and **Exact Match** — lexical overlap with the reference answer.
- **Entitlement error (absolute / relative)** — mean \|predicted − reference\| over items with a reference value.
- **Document F1** — set overlap on mandatory document names, over the 40 document items.
- **Calibration ECE** — 5-bucket expected calibration error over verdict-scored items: Σ (*n_b*/*N*)·|mean confidence − mean accuracy|.
- **Edge vs base accuracy**, and a per-category and per-scheme breakdown.

**Baselines.** Two trivial baselines ("always eligible", "always ineligible") are scored on the same items and published on the same leaderboard.

### 6.2 Research questions

- **RQ1** Can a rule-grounded, language-model-free pipeline decide welfare-scheme cases accurately and compute the benefit amount exactly?
- **RQ2** Does accuracy hold on boundary conditions and when records are incomplete?
- **RQ3** What does each architectural component contribute?
- **RQ4** Can the system account for money after the verdict, per citizen rather than in aggregate?

### 6.3 RQ1 — Overall performance

**Table 4 — Overall metrics (247 items)**

| Metric | Value |
|---|---|
| Verdict accuracy (168 scorable items) | **0.994** (167/168) |
| Answer accuracy (token-F1 ≥ 0.5) | 0.794 |
| Token-F1 | 0.757 |
| Exact Match | 0.628 |
| Entitlement error (absolute) | **0.0** |
| Entitlement error (relative) | 0.0 |
| Document F1 | **1.0** |
| Calibration ECE | 0.036 |
| Edge-case accuracy (29 items) | 0.966 |
| Base-case accuracy (139 scorable items) | 1.000 |

**Table 5 — Per category**

| Category | n | Verdict accuracy | Exact Match | Token-F1 |
|---|---|---|---|---|
| eligibility | 114 | 1.000 | 0.728 | 0.779 |
| entitlement | 54 | 0.982 | 0.000 | 0.395 |
| documents | 40 | n/a (informational) | 0.900 | 0.976 |
| appeal | 39 | n/a (informational) | 0.923 | 0.967 |

The one error is item `YB-IGNDPS-0004`, an edge item on the `boundary_age` tag whose ground truth is *eligible* and whose prediction is *ineligible* — the sole scheme below 1.0 verdict accuracy (0.875). Both the entitlement and document categories behave as expected: the entitlement category's low lexical overlap reflects the fact that generated reference answers use the terse canonical form ("Entitlement: 500 INR/month.") while the pipeline's answer is a full sentence — the *value* is exact in every case, which is what the entitlement-error metric measures.

**Table 6 — Baselines (same 168 scorable items)**

| System | Verdict accuracy | Answer accuracy | Entitlement error | Document F1 | ECE |
|---|---|---|---|---|---|
| **YojanaBench (built-in)** | **0.994** | 0.794 | 0.0 | 1.0 | 0.036 |
| Baseline: always eligible | 0.667 | 0.000 | — | 0.000 | 0.000 |
| Baseline: always ineligible | 0.316 | 0.000 | — | 0.000 | 0.000 |

### 6.4 RQ1/RQ2 — The honest split: hand-authored vs derived items

Because the 191 derived items take their reference answers from the engine under test, we report the two blocks separately.

**Table 7 — Block-wise scores**

| Block | n | Scorable | Verdict accuracy | Token-F1 | Exact Match | Answer accuracy |
|---|---|---|---|---|---|---|
| Hand-authored | 56 | 49 | 0.980 (48/49) | 0.256 | 0.000 | 0.196 |
| Rule-derived | 191 | 119 | 1.000 | 0.903 | 0.812 | 0.969 |
| All | 247 | 168 | 0.994 | 0.757 | 0.628 | 0.794 |

The two blocks answer different questions. The hand-authored block is the only independent measure of *answer* quality, and it is sobering: the pipeline reproduces reference answers verbatim only 0% of the time and exceeds the lenient 0.5-F1 threshold on 19.6% of items — while still getting the *decision* right on 48 of 49 scorable items. In other words, the system decides correctly but paraphrases loosely; the lexicographic metrics penalise wording, and any claim about "answer accuracy" that pools the two blocks is inflated by the derived block. The derived block's role is coverage and regression detection, and it should be reported as such.

**RQ2 answer.** Accuracy holds where it matters. All 29 edge items (boundary ages, incomes, disability percentages and class levels; category swaps; exclusions; a missing-document case; an overlapping-schemes case) and all 25 counterfactuals live in the independent block, and the system scores 28/29 (0.966) on them, against 139/139 on scorable base items. The single failure is a boundary-age case, which is the expected failure mode of a rule engine: the boundary is decided by the comparator, and one scheme's threshold interacts with another of its clauses.

### 6.5 RQ3 — Ablation

**Table 8 — Ablation on the 247-item benchmark**

| Variant | Items | Verdict accuracy | Δ (pp) | Entitlement error | Token-F1 | Answer accuracy |
|---|---|---|---|---|---|---|
| Full pipeline | 247 | 0.994 | — | 0.0 | 0.757 | 0.794 |
| No Verification | 247 | 0.976 | **−1.78** | 0.0 | 0.749 | 0.781 |
| LLM-style arithmetic | 247 | 0.994 | 0.00 | **1,235.49** | 0.616 | 0.494 |
| No counterfactuals (base items only) | 218 | 1.000 | +0.60 | 0.0 | 0.827 | 0.881 |

Three readings follow.

*Verification earns its place.* Removing the verification agent costs 1.78 accuracy points, because that agent also carries the missing-document gate and the document-integrity check; the losses concentrate exactly on the cases that need a second opinion. This is the same phenomenon that Blair-Stanek et al. [2026] observe in a different domain, where every tested model produced false positives on adversarial steps that an expert would reject: self-assessment is not verification.

*Arithmetic must not be delegated.* Substituting a language-model-style estimator for deterministic computation leaves the *verdicts* untouched (0.994) but destroys the *amounts*: mean absolute entitlement error rises from 0.0 to 1,235.49, and answer accuracy more than halves. This is the single most important empirical result in the paper, because it demonstrates that a system can be perfectly accurate on the decision and still be useless in practice if the number it gives the citizen is wrong. It is also the direct empirical answer to the tax-law prior art: the value of neuro-symbolic decomposition is not accuracy but *exactness of the computed quantity*, and it can be obtained without a solver at all when the rules are already formalised.

*Edge cases are the hard cases.* Restricting the cohort to base items raises accuracy by 0.6 points and lifts text metrics substantially, confirming that the boundary items are where the residual error lives.

**Figure 3 — ablation** (`paper/figures/figure3_ablation.pdf`; regenerate with `python paper/make_figures.py`): verdict accuracy on the left, absolute entitlement error on the right. The two panels together make the paper's central point visually — the variant that keeps every verdict right (LLM-style arithmetic) is the one that gets every amount wrong.

### 6.6 RQ4 — Post-disbursement trace

The money-trace module is exercised over the 20-transaction ledger. Its behaviour separates the four failure modes a citizen can face: money credited to the correct account (`received`), a sanction marked paid with no credit (`not_credited`), a credit that fell short (`partial`, with the shortfall reported in rupees), and a credit that landed in an account that is not the beneficiary's (`diverted`, with the mule-ring alert raised when that account is shared by three or more beneficiaries). Each outcome routes to a named authority with a deadline and a drafted notice. The module is deterministic and offline by construction, and its fixtures cover all five ledger statuses.

### 6.7 Efficiency and reproducibility

The pipeline performs no network I/O and no model inference. A full 247-item benchmark run completes in seconds on a single CPU core, and the artefacts that constitute the benchmark (schemas, guidelines, items, cases, ledger) are plain JSON and text in a public repository, together with the CSVs needed to load them into any framework. The 145-test suite is the executable specification of the decision semantics.

---

## 7. Discussion

### 7.1 What the reference papers do that this paper does not

Stating this precisely protects the contribution. Jurayj et al. [2026] show that a language model can be induced to emit a correct logic program for a statute it has never seen — a capability YojanaBench deliberately does not require, because its rules are pre-formalised. That is a genuine trade: YojanaBench cannot adjudicate a scheme that has not been encoded (an authoring cost of roughly one schema per scheme, plus the risk of encoding error), whereas a Prolog-parsing system can in principle read a new statute. If the goal is *adjudicating arbitrary documents*, the tax-law line is ahead; if the goal is *auditing a bounded, high-volume set of schemes with a public answer key*, pre-formalisation is strictly better, because it removes the parse step from the critical path and makes the decision a pure function of versioned data.

Sadowski & Chudziak [2025] demonstrate the same principle with an ontology rather than a program, and their measurement — 76.4% versus 18.8%, and variance reduced from σ = 0.28 to σ = 0.08 — is the closest published evidence that formalisation, not model scale, is what makes rule application reliable. YojanaBench reproduces the qualitative effect in a different domain, and additionally shows that once the rules are formalised *offline*, no frontier model is required at all: the residual error is 1/168.

Choi et al. [2026] show that graded difficulty is essential because base cases flatter models, and Blair-Stanek et al. [2026] show that adversarial cases are where competent-looking models fail. YojanaBench adopts both instruments — 29 edge items and 25 counterfactuals — but applies them to *citizen records* rather than to expert-authored analyses, and reports the failure honestly (1 of 29) instead of hiding it inside an aggregate.

### 7.2 What this paper adds that the reference papers do not have

1. **A decision-space argument.** *needs_info* is a first-class output with named missing fields, a computed "verdict if complete", and a document-gap analyzer that states whether the missing paper would change the outcome. In the surveyed literature every system either answers or abstains; none reports what would make the answer changeable.
2. **Clause-level provenance as a citizen-facing artefact.** The identifiers that make the audit auditable are also printed in the notice sent to the citizen and in the digest sent to the officer.
3. **Verified advice.** Counterfactuals and document-gap advice are checked by re-running the rule set, which converts a plausible suggestion into a checkable claim — the same discipline that Sadowski & Chudziak call for at each stage of their pipeline, applied to advice rather than to reasoning steps.
4. **A measurable cost profile.** Zero inference cost, no API key, no network. For a public service, the operating economics of a verification-first design are part of the contribution.
5. **An open measurement surface.** 247 items, per-item results, six metrics, an ablation harness, trivial baselines and a documented submission format, so that a third party can be scored on the same items — the gap that Gao et al. [2023] and Guo et al. [2024] both note is unfilled in the multi-agent literature.

### 7.3 Threats to validity

**Construct validity.** The schema is an *encoding* of the scheme, authored by us, not the official text; the guideline documents are rendered from the schemas and are not official PDFs. If a schema misstates a rule, the benchmark is wrong in the same way the system is wrong, and the pipeline will agree with itself. This is the most serious threat and it is structural: agreement between the engine and the answer key derived from the same encoding is guaranteed on derived items. We mitigate it partially by hand-authoring 56 items against the intent of each scheme, by tagging every edge case with the boundary it probes, and by the explicit hand/derived split, but we do not claim the corpus is an authoritative statement of any scheme's rules; amounts and ceilings in the corpus are simplified and illustrative, as stated in the dataset documentation.

**Internal validity.** The headline metrics are computed on a cohort whose derived portion is circular by construction (§4.4). We therefore lead with the hand-authored block for any claim about answer quality, and with the scorable verdict split for claims about decisions.

**External validity.** Thirty-five of 36 schemes are central; only one is a state scheme (Maharashtra, added in this cycle). Language coverage is English only at the corpus level, with Hindi/Marathi aliases in the assistant layer but no Hindi or Marathi *benchmark items*. The DBT ledger is synthetic. All of these bound the claims to "a bounded, encoded, offline corpus", not to "welfare decisions in India".

**Baseline validity.** The public leaderboard currently contains the built-in system and two constant baselines. No language model has been scored on the same items with the same protocol, so we cannot yet quantify the gap between a frontier model and a rule engine on this task. We report the leaderboard as open and invite such submissions; adding them is the first item of future work.

---

## 8. Limitations

1. **The answer key is partly self-generated.** 191 of 247 items derive their reference answers from the engine under test; only 56 items are independent. Reported metrics are pooled for coverage, and the block-wise split is given whenever an answer-quality claim is made.
2. **The corpus is a re-encoding, not the official law.** Amounts and ceilings are simplified and illustrative; one of 36 schemes is a state scheme; the guideline documents are synthetic renderings, not official PDFs.
3. **Only three items carry a `needs_info` ground truth**, so the tri-state behaviour — the paper's central design claim — is under-measured relative to its importance. A dedicated incompleteness benchmark (items whose *correct* answer is a request for a specific missing field) is needed.
4. **No language-model baselines are on the leaderboard yet**, so the value of the rule-first design is demonstrated against the *ablation* proxy rather than against a measured frontier model.
5. **Document integrity checking is heuristic** (implausible values, internal contradictions, tampering signatures) and is exercised against fixtures, not against real forged documents.
6. **The money-trace ledger is synthetic**; the mule-ring rule (≥ 3 beneficiaries on a non-expected account) is a deliberately simple, explainable proxy for a problem that the literature treats with learned models.
7. **Single-language, single-country, offline.** The multilingual assistant layer is not evaluated; the benchmark is not.

---

## 9. Future Work

- **Open the leaderboard to real models.** Score 6–10 language models (open-weight and commercial) on the same 247 items with the same protocol and publish the table. This converts the ablation proxy into a measured comparison and is the single highest-value next step.
- **An incompleteness benchmark.** A dedicated set of items whose correct verdict is *needs_info*, with the *required* missing field named in the key, plus a metric for "correctly identified the missing field" — the natural extension of the document-gap analyzer.
- **Adversarial items modelled on Shelter Check.** Deliberate near-miss cases (a document that looks sufficient but proves nothing, a rule that appears satisfied at the threshold) to probe the residual failure mode.
- **Real documents.** Replace rendered guidelines with official guideline PDFs and add an OCR-and-structure stage; the clause-identifier discipline then has to survive extraction.
- **More state schemes and languages.** Encode state-level schemes and author Hindi/Marathi items to test the multilingual claim rather than assume it.
- **Human validation study.** Have domain-expert or field-worker participants adjudicate a sample of decisions and compare with the system, and measure whether the clause-cited audit is usable in practice.
- **Per-scheme error taxonomy** published as an artefact, so that future systems can be compared not just on accuracy but on *which* rule boundaries they get wrong.

---

## 10. Conclusion

We argued in §2 that the methods are ready and the measurement is not: the RAG and multi-agent literature has matured, and since 2025 the verifiable-reasoning literature has shown in tax law that formalising rules — not scaling models — is what makes statutory application reliable and auditable. What remained missing was a domain in which the rules are *benefit rules for citizens*, the records are *incomplete*, the amounts *matter*, and the money *has already been paid* — and a measurement apparatus (answer key, metrics, baselines, leaderboard) that lets anyone else check the claim.

YojanaBench contributes that measurement apparatus and a reference system that uses it: 36 encoded schemes with stable clause identity, 247 decision questions with 29 boundary cases and 25 counterfactuals, 65 demo applications and a DBT ledger; a pipeline in which a three-valued rule engine decides, a second independent path re-decides, the arithmetic is computed in code, and every verdict names the clauses that produced it; advisory outputs that are verified by re-running the rules; and a seven-agent money trace that continues the audit past the sanction order. On the independent portion of the benchmark the system decides 48 of 49 scorable cases correctly and computes every benefit amount exactly, at zero inference cost; removing verification costs 1.78 points, and delegating the arithmetic to a language-model-style estimator inflates entitlement error from 0 to 1,235.49 while leaving the verdicts untouched.

The claim we make is therefore narrow and, we hope, falsifiable: **to our knowledge, one of the first open, reproducible benchmarks for welfare-scheme decision reasoning** — with a verdict space that admits "one more document is needed", clause-level provenance, verified counterfactual and document-gap advice, an item-level result file, a public leaderboard with trivial baselines, and a citizen-facing money trace. The next step is not a better system but a better leaderboard: let others score their models on the same items, and let the remaining disagreements show where the rules themselves are ambiguous.

---

## Appendix A — Scheme schema (worked example)

```json
{
  "scheme_id": "LADKIBAHIN-2024",
  "name": "Mukhyamantri Majhi Ladki Bahin Yojana",
  "level": "state", "state": "Maharashtra", "category": "women",
  "eligibility_clauses": [
    {"clause_id": "LADKIBAHIN-C1", "field": "gender", "operator": "eq",
     "value": "female", "mandatory": true,
     "text": "The applicant must be a female beneficiary."},
    {"clause_id": "LADKIBAHIN-C5", "field": "annual_income", "operator": "lte",
     "value": 250000, "mandatory": true,
     "text": "The annual family income of the applicant's household must not exceed Rs. 2,50,000."}
  ],
  "entitlement_rules": [
    {"rule_id": "LADKIBAHIN-E1",
     "compute": {"type": "fixed_amount", "value": 1500,
                 "unit": "INR/month", "per_period": "month"},
     "clause_ids": ["LADKIBAHIN-C1", "LADKIBAHIN-C5"]}
  ],
  "required_documents": [
    {"doc_id": "LADKIBAHIN-D1", "name": "Aadhaar Card", "mandatory": true}
  ],
  "appeal_hierarchy": [
    {"level": 1, "authority": "Anganwadi Supervisor / Talathi",
     "deadline_days": 30, "description": "First grievance at the village level."}
  ]
}
```

## Appendix B — Evaluation-item schema

```json
{
  "id": "YB-PDS-0002",
  "scheme_id": "PDS-NFSA-2023",
  "category": "entitlement",
  "question": "How many kg of foodgrains per month is an Antyodaya (AAY) household entitled to?",
  "reference_answer": "35 kg of foodgrains per household per month.",
  "verdict": "eligible",
  "entitlement_value": 35,
  "entitlement_unit": "kg/month",
  "evidence_clause_ids": ["PDS-E1"],
  "counterfactual_of": null,
  "edge_case": null,
  "applicant": {"age": 45, "category": "SC", "annual_income": 60000,
                "region": "rural", "family_size": 5, "card_type": "AAY",
                "bpl": true, "is_income_tax_payer": false}
}
```

## Appendix C — Reproduction

```bash
git clone <repository-url> && cd YojanaBench
pip install -r requirements.txt

python scripts/build_guidelines.py     # render the 36 guideline documents
python scripts/gen_qa.py               # regenerate the 191 derived QA items (56 hand items preserved)
python scripts/gen_cases.py            # regenerate the 60 derived demo cases (5 preserved)
python scripts/export_csv.py           # refresh data/csv/*.csv
python report.py                       # refresh reports/*.csv
python benchmark.py --name "YojanaBench (built-in)"   # score + leaderboard
python -m pytest -q                   # 145 tests
python paper/make_figures.py          # rebuild Figures 1-3 (needs matplotlib)
python paper/make_paper_pdf.py        # render this draft to PDF (needs reportlab)
```

Every table in this paper is a rendering of `reports/overall_metrics.csv`, `reports/category_breakdown.csv`, `reports/edge_vs_base.csv`, `reports/ablation_comparison.csv` and `reports/per_scheme_accuracy.csv`; the hand/derived split is computed from `data/qa/qa_benchmark.json` and `reports/item_results.csv`.

## Appendix D — Artifact-to-claim map

| Claim | Where to check |
|---|---|
| 36 schemes / 79 clauses / 41 rules / 121 documents / 101 appeal levels | `data/csv/schemes.csv`, `data/csv/eligibility_clauses.csv`, `data/csv/entitlement_rules.csv`, `data/csv/required_documents.csv`, `data/csv/appeal_hierarchy.csv` |
| 247 items, category and verdict distributions, 29 edge tags, 25 counterfactuals | `data/qa/qa_benchmark.json`, `data/csv/qa_benchmark.csv` |
| 65 cases, 12 beneficiaries, 20 transactions | `data/cases/`, `data/beneficiaries.json`, `data/dbt/transactions.json` |
| All metrics in Tables 4–8 | `reports/*.csv` |
| Figures 1–3 (pipeline, composition, ablation) | `paper/make_figures.py`; regenerates `paper/figures/` from `data/qa/qa_benchmark.json` and `reports/*.csv`, with an automated overlap check on the diagram layout |
| Tri-state semantics, comparator table, confidence formula | `backend/condition_eval.py`, `backend/agents/orchestrator.py` |
| Verification as an independent path, disagreement handling | `backend/agents/verification_agent.py` |
| Counterfactual minimality and verification | `backend/agents/counterfactual_agent.py` |
| Document-gap analysis and verdict-if-complete | `backend/agents/document_gap_agent.py` |
| Money-trace stages, 8-verdict vocabulary, mule threshold, escalation table | `backend/trace/*.py` |
| Ablation definitions | `backend/pipeline.py` (`ABLATION_MODES`), `backend/ablation.py` |
| Leaderboard protocol and submission format | `backend/leaderboard.py`, `benchmark.py` |
| The 56-item hand-authored block | first 56 items of `data/qa/qa_benchmark.json`; protected by `N_HAND = 56` in `scripts/gen_qa.py` |

---

## References

[Ahmad & Deodhar, 2026] O. Ahmad and A. Deodhar. Money-mule detection as a relational learning problem: A study on the RBIH NFPC dataset. arXiv:2610.21314, 2026.

[Blair-Stanek et al., 2026] A. Blair-Stanek, N. Holzenberger, and B. Van Durme. Can LLMs identify tax abuse? In Proceedings of the AAAI Conference on Artificial Intelligence (AAAI-26), 2026. arXiv:2508.20097.

[Chaitra C R et al., 2025] C. C. R., P. Voora, B. R. Bikkina, et al. First impressions from comparing form-based and conversational interfaces for public service access in India. In Proceedings of the Fourth Workshop on Bridging Human-Computer Interaction and Natural Language Processing (HCI+NLP), pages 60–71, 2025.

[Choi et al., 2026] E. Choi, Y. Suh, S. Lee, H. Oh, J. Kang, W. Hur, H. Park, and W. Hwang. Taxation perspectives from large language models: A case study on additional tax penalties. University of Seoul. arXiv:2503.03444, 2025 (v2, 2026).

[Fei et al., 2024] Z. Fei, X. Shen, D. Zhu, et al. LawBench: Benchmarking legal knowledge of large language models, 2024.

[Gao et al., 2023] Y. Gao, Y. Xiong, X. Gao, et al. Retrieval-augmented generation for large language models: A survey, 2023.

[Guha et al., 2024] N. Guha, J. Nyarko, D. E. Ho, et al. LegalBench: A collaboratively built benchmark for measuring legal reasoning in large language models, 2024.

[Guo et al., 2024] T. Guo, X. Chen, Y. Wang, et al. Large language model based multi-agents: A survey of progress and challenges, 2024.

[Jurayj et al., 2026] W. Jurayj, N. Holzenberger, and B. Van Durme. Language models and logic programs for trustworthy tax reasoning. In Proceedings of the AAAI Conference on Artificial Intelligence (AAAI-26), 2026. arXiv:2508.21051.

[Karunamurthy & Barath, 2026] A. Karunamurthy and S. Barath. AI-driven welfare scheme recommendation using random forest and RAG. IJLTEMAS, 2026.

[Mathew et al., 2021] M. Mathew, D. Karatzas, and C. V. Jawahar. DocVQA: A dataset for VQA on document images. In WACV, 2021.

[Mialon et al., 2023] G. Mialon, C. Fourrier, C. Swift, T. Wolf, Y. LeCun, and T. Scialom. GAIA: A benchmark for general AI assistants, 2023.

[Ministry of Agriculture & Farmers Welfare, 2024] Government of India. AI chatbot launched for the Pradhan Mantri Kisan Samman Nidhi (PM-KISAN) scheme. Press Information Bureau release.

[Sadowski & Chudziak, 2025] A. Sadowski and J. A. Chudziak. On verifiable legal reasoning: A multi-agent framework with formalized knowledge representations. arXiv:2509.00710, 2025.

[Vaishnav & Nathan, 2024] V. Vaishnav and G. O. Nathan. Need of retrieval augmented generation for conversational assistants for government social welfare scheme popularization. International Journal of Science and Research Archive, 13(01):1299–1312, 2024.

[Vaishnavi & Paramarthalingam, 2024] P. C. Vaishnavi and A. Paramarthalingam. AI-driven chatbot for government scheme accessibility in India using hybrid retrieval-augmented generation with large language models. International Journal of Innovative Research in Technology, 2024.

[Bilal & Gopakumar, 2026] M. Bilal and G. Gopakumar. AgriGov: A structured multilingual dataset curation for Indian government schemes for farmers. arXiv:2606.08272, 2026.

[IJCRT, 2023] Impact assessment of the Direct Benefit Transfer scheme in India: A case study of Haryana. IJCRT, 2023.

[IJCSP, 2025] Leveraging artificial intelligence and machine learning to enhance the integrity and efficiency of India's social protection and direct benefit transfer systems. IJCSP, 2025.

[Reserve Bank of India, 2025] MuleHunter.AI — AI/ML solution for mule account detection. Press Information Bureau releases, Government of India.
