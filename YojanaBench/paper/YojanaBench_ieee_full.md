---
title: "YojanaBench: An Open Benchmark for Auditable Welfare-Scheme Decision Reasoning with Tri-State Verdicts, Clause-Cited Evidence, and Post-Disbursement Money Traces"
venue: "IEEE Transactions on Technology and Society (submission draft)"
---

**Abstract—** A welfare scheme decides a citizen's entitlement, but the decision is rarely reproducible: the rules live in documents, the arithmetic is implicit, and a refusal carries no traceable justification. Existing work on government schemes largely stops at discovery and conversation, and the recent move toward verifiable neuro-symbolic reasoning over statutory rules has been confined to tax law, where the ground truth is a hand-written logic program and every case is fully specified. We present YojanaBench, an open benchmark and reference system for decision reasoning over Indian welfare-scheme documents. The corpus encodes 36 schemes as 79 eligibility clauses, 41 entitlement rules, 121 required-document entries, and 101 appeal levels, each with a stable clause identifier, and pairs it with 247 question-answer items (56 hand-authored, including all 29 boundary cases and all 25 counterfactuals, and 191 derived from the rule schemas), 65 demo applications, and a 20-transaction Direct Benefit Transfer ledger. A deterministic three-valued rule engine, never a language model, produces the verdict and the benefit amount; an independent verification agent re-derives the decision from a separate code path; every verdict cites the clauses that decided it; and a seven-agent money-trace module continues the audit after payment. The system reaches 99.4% verdict accuracy (167/168 scorable items), 0.0 absolute entitlement error, 1.0 document F1, and 0.036 calibration error, at zero inference cost and fully offline. Removing verification costs 1.78 accuracy points, and replacing deterministic arithmetic with a language-model-style estimator raises entitlement error from 0 to 1235.49 while leaving verdicts unchanged.

**Index Terms—** Direct Benefit Transfer, explainability, multi-agent systems, neuro-symbolic reasoning, rule-based verification, welfare schemes.

## Introduction

A government welfare scheme converts a set of statutory and administrative rules into a decision about a specific person: *are you eligible, for how much, on what grounds, and if you say no, who do I complain to?* For the citizen this is a high-stakes question; for the state it is a high-volume one. The information exists, but it is fragmented across guideline documents, circulars, and portals, and the decision itself is usually undocumented. The rules live in PDFs, the arithmetic is implicit, and a refusal arrives with no traceable justification.

Two largely separate research streams each address part of this. The first concerns retrieval and conversation over scheme documents. Chatbots and retrieval-augmented generation systems over government scheme corpora [1]–[5] and the official PM-KISAN assistant [5] demonstrate that grounded answers are achievable and are already a government service; interface studies of the myScheme portal show that citizens prefer a conversational alternative to the form flow [6]. What these systems do not provide is a way to check whether the *decision* is right, a way to compute the amount, or a way to express "the record is insufficient". The second stream concerns verifiable reasoning over statutory rules, mostly in tax law. Jurayj et al. [7] translate US tax statutes into Prolog programs that a symbolic solver executes; Sadowski and Chudziak [8] formalize statutes into an ontology that a multi-agent pipeline queries, lifting foundation-model accuracy on the SARA benchmark from 18.8% to 76.4%. These are the closest methodological precedents to our architecture, and they make the honest positioning of this paper clear: the *method* is precedented; the *artefacts* for welfare schemes are not.

We surveyed sixteen published papers spanning general question answering (GAIA [9]), document question answering (DocVQA [10]), legal-reasoning benchmarks (LawBench [11], LegalBench [12]), the retrieval-augmented generation and multi-agent method surveys [13], [14], Indian scheme-access systems [1]–[6], the verifiable-statutory-reasoning line [7], [8], statutory judgment and strategy-verification benchmarks [15], [16], and leakage and fraud research [17]–[20]. Three gaps recur.

**G1 — No decision-level welfare benchmark.** Benchmarks exist for general questions, document span extraction, and legal reasoning, and hand-built keys now exist for statutory reasoning in tax law, but none scores *scheme-eligibility decisions* with a computed benefit value, cited clauses, and a verdict label.

**G2 — No treatment of incomplete records.** Every verifiable-reasoning system we surveyed assumes a fully specified case: the SARA cases, the PLAT precedents, and the Shelter Check strategies all have all the facts. A citizen's application usually does not. The correct answer is frequently "one more document is needed", and, more subtly, "supplying that document will not change the outcome".

**G3 — No post-disbursement accountability.** Fraud and Direct Benefit Transfer (DBT) research is bank-centred and aggregate; grievance systems are form-centred and stop at "complaint registered". Nothing joins a welfare complaint to the sanction order, the ledger, and the credit record, and returns an explainable verdict with a routed notice.

We contribute five artefacts. **C1** is a structured scheme corpus with stable clause identity: 36 Indian welfare schemes encoded as machine-readable schemas (79 eligibility clauses, 41 entitlement rules, 121 required-document entries, and 101 appeal levels across 21 categories), together with 36 clause-tagged guideline documents, so that every claim a system makes can be pointed at a specific numbered clause. **C2** is a benchmark of decision questions with verdict ground truth: 247 items across four categories (eligibility, entitlement, documents, appeal), including 29 boundary items and 25 counterfactuals, all hand-authored, plus 65 runnable demo applications and a 20-transaction DBT ledger. **C3** is a deterministic, auditable multi-agent reference system: a three-valued rule engine decides, a separate verification agent re-derives the decision by a different code path, entitlement arithmetic is computed in Python, hybrid BM25 and TF-IDF retrieval preserves clause identifiers, and a language model is optional and may only rephrase. **C4** is advisory output that is verified rather than asserted: a counterfactual advisor proposes the smallest change that would flip an ineligible verdict and verifies it by re-running the rules, and a document-gap analyzer states whether submitting the missing papers would actually change the verdict. **C5** is an open evaluation protocol and leaderboard: six metrics computed by a single shared scorer (verdict accuracy, answer accuracy, token-F1, entitlement error, document F1, and expected calibration error), an item-level result file, an ablation harness, trivial baselines, and a public leaderboard with a documented submission format, so that a third party can be scored on exactly the same items.

The headline result is deliberately narrow: a fully offline, zero-cost, rule-grounded pipeline can decide welfare-scheme cases with essentially perfect accuracy on the decision and on the amount. The remaining work in the field is not accuracy but open measurement — shared answer keys, scoreable protocols, and honest treatment of incomplete records. Sec. VI reports the numbers, and reports them split so that the independently measured half is never hidden inside an aggregate.

## Related Work

### Benchmarks for Questions, Documents, and Legal Reasoning

GAIA [9] established the modern template for a benchmark: real questions, exact ground-truth answers, reproducible scoring, and a human-verified answer key. DocVQA [10] defined the vocabulary of document question answering — exact match and token-F1 over 50,000 questions on more than 12,000 document images — and established the *extractive* nature of the task, in which the answer is a span of the page. LawBench [11] organizes a domain benchmark by cognitive difficulty, and LegalBench [12] demonstrates that community-built task collections with clear labels can be scaled.

YojanaBench inherits the *evaluation discipline* of these benchmarks and departs from their *task definition*: the unit of measurement is a decision, not a span. Every item carries a verdict label from a three-way space, a computed entitlement value where one exists, and the identifiers of the clauses that justify it. A span-extraction model that perfectly reproduces the guideline sentence has not solved the task, because it has not decided anything.

### Grounding and Orchestration

The RAG survey of Gao et al. [13] organizes retrieval-augmented generation into naive, advanced, and modular paradigms, and is the standard citation for why a model should read the rulebook before answering. The multi-agent survey of Guo et al. [14] catalogs how agents are profiled, how they communicate, and how capabilities are acquired, and is the standard citation for decomposing a task into specialized agents under an orchestrator. YojanaBench implements both patterns — hybrid lexical and semantic retrieval that preserves clause identifiers, and a specialist-agent pipeline merged by a single orchestrator — and adds the element the surveys note is missing: a way to *score* the pipeline against ground truth.

### Verifiable, Logic-Grounded Reasoning over Statutory Rules

The closest prior art to our architecture appeared in 2025–2026 and must be stated precisely.

Jurayj et al. [7] frame statutory reasoning as *semantic parsing*: a language model translates plain-text statutes and case facts into executable Prolog, and a symbolic solver computes the answer. They evaluate on SARA (StAtutory Reasoning Assessment), nine sections of the US federal tax code with 376 hand-crafted cases, of which 100 require computing a numeric tax obligation, and compare direct solving, zero-shot parsing, and few-shot parsing with gold statute translations. They also price inference against real-world penalties for tax errors and release their code. The result is a neuro-symbolic system that is auditable by construction, and it establishes that separating "parse the rule" from "apply the rule" is a viable engineering pattern rather than a slogan.

Sadowski and Chudziak [8] pursue a parallel design, SOLAR, in which specialized agents first extract legal concepts and formalize conditional rules into an ontology, and a second stage maps case facts onto that schema, performs symbolic inference to derive entailed conclusions, and produces the final answer with a programmatic interpreter. On the numeric part of SARA, foundation models reach 76.4% average accuracy against 18.8% zero-shot, narrowing the gap to reasoning models from 68.2 to 5.9 points and reducing accuracy variance from $\sigma = 0.28$ to $\sigma = 0.08$. Each stage is an explicit inspection point a domain expert can check.

### Benchmarks for Statutory Judgment and Strategy Verification

PLAT [15] is a 300-item benchmark built from 100 Korean court precedents about the legitimacy of punitive additional tax penalties, comprising 100 binary-choice, 100 multiple-choice, and 100 essay items, designed for cases where the statute does not resolve the issue and precedents must be weighed. Across ten models, baseline capability is limited, and worst where conflicting issues demand a holistic reading of statute and facts; models struggle with the application and conclusion stages even with inference-time scaling.

Shelter Check [16] is a domain-expert-crafted dataset of 36 real-world tax-minimization strategies and 193 analysis steps, each with the enabling legal authorities, background facts, goal, and steps, used to test analysis verification, goal verification, and *adversarial* step verification. The adversarial result is the most instructive for our design: every model tested (o3, Claude 4, Gemini 2.5, Llama 3.3-70B) produced false positives on 12–31 of 36 adversarial steps where a domain expert finds none. The same paper also reports the first LLM-generated apparently novel tax strategy — a reminder that in a compliance setting, model output can be novel, persuasive, and wrong.

### AI for Indian Welfare-Scheme Access

Vaishnav and Nathan [1] built a RAG chatbot over 2,980 scraped government schemes and showed that retrieval augmentation substantially reduces hallucination relative to a bare LLM. The myScheme interface study [6] compares the official form flow with a conversational prototype and finds citizens prefer the conversational interface, but evaluates *usability*, not correctness. A hybrid-RAG scheme chatbot [2] combines BM25 with dense retrieval and adds a rule-based personalization filter; a Random-Forest-plus-RAG recommender [3] separates the deterministic classifier, which decides, from the LLM, which explains; AgriGov [4] shows the value of structured, multilingual scheme schemas for translation and retrieval; and the Government of India's PM-KISAN assistant [5] confirms that scheme question answering is now an official service.

The common limitation is the same in all of them: they answer, filter, recommend, or translate. None publishes a scored decision protocol, and none represents the case where the citizen's record is insufficient.

### DBT, Leakage, and Fraud

Direct benefit transfer is the largest payment rails experiment in the world, and its leakage is documented empirically [19]; the mule-account problem it creates is severe enough that the central bank has deployed a dedicated AI detection product [18]. The money-trace module addresses the citizen-facing end of that surface: given a sanction record, did the money reach the beneficiary's own account? It detects diversion to an unrelated account, shortfall against the sanctioned amount, and mule rings, which it defines as one non-expected account credited for three or more distinct beneficiaries. The module is deterministic and offline, so its answers are auditable.

### Positioning

The pattern is consistent: the capabilities exist in adjacent domains, the combination does not exist for welfare schemes, and nothing is published as a shared, scoreable key.

## Problem Formulation

### The Object of Study

A welfare scheme $S$ is a tuple $(C, R, D, A)$, where $C$ is a set of eligibility clauses, each $c = (id, text, field, operator, value, mandatory)$; $R$ is a set of entitlement rules, each with a computation specification (type, value, unit, period) and an optional guard; $D$ is a set of required documents, each with a mandatory flag; and $A$ is an ordered appeal hierarchy with authorities and deadlines. An *applicant profile* $x$ is a partial map from field names to values, and a *case* is $(S, x, D_{sub})$, where $D_{sub} \subseteq D$ is the set of documents the citizen submitted. A partial profile is the normal case in practice, not an edge case, and the formulation below is built around that fact.

### Three-Valued Clause Evaluation

Clause evaluation is a three-valued function $\delta(c, x) \in \{T, F, ?\}$. For a comparison clause with field $f$, operator $\mathrm{op}$, and value $v$:

$$
\begin{aligned}
\delta(c,x) &= \bot \quad \text{if } f \notin x \text{ or } x(f) = \bot, \\
\delta(c,x) &= \mathrm{op}(x(f),v) \quad \text{otherwise.}
\end{aligned}
$$

with true mapped to $T$ and false to $F$. Compound clauses use Kleene-style semantics: **and** is $F$ if any operand is $F$, otherwise $?$ if any operand is $?$, otherwise $T$; **or** is $T$ if any operand is $T$, otherwise $?$ if any operand is $?$, otherwise $F$. An unsupported operator or an incompatible type yields $?$ rather than an exception, because the audit must degrade to "unknown" and never crash. The comparator set is $\{\mathrm{lt}, \mathrm{lte}, \mathrm{gt}, \mathrm{gte}, \mathrm{eq}, \mathrm{ne}, \mathrm{in}, \mathrm{not\_in}, \mathrm{contains}\}$, plus the boolean literals $\mathrm{is\_true}$ and $\mathrm{is\_false}$, and the compound operators **and** and **or**. String comparison is case-insensitive after whitespace stripping, and a string compared against a list is matched case-insensitively.

### Verdict Space and Decision Function

The scheme-level decision aggregates clause outcomes:

$$
\begin{aligned}
\mathrm{verdict}(S,x) &= \mathrm{ineligible} \quad \text{if } \exists\, c \in C^{\mathrm{mand}} : \delta(c,x) = F, \\
\mathrm{verdict}(S,x) &= \mathrm{needs\_info} \quad \text{if no mandatory clause is } F \text{ but some } \delta(c,x) = ?, \\
&\quad \text{or a mandatory document is missing, or the two paths disagree,} \\
\mathrm{verdict}(S,x) &= \mathrm{eligible} \quad \text{otherwise.}
\end{aligned}
$$

The three-way space is this paper's first substantive design claim. Binary eligibility is the wrong abstraction for a partial record: *ineligible* conflates "provably not eligible" with "we cannot yet tell", and a citizen cannot act on the latter. The third state, *needs_info*, is produced by three mechanistically distinct conditions — unknown rule inputs, missing mandatory documents, and inter-agent disagreement — and the system additionally reports *which* fields or documents are responsible, together with the verdict-if-complete, that is, what the verdict would be if they were supplied.

### Entitlement Computation

Entitlement is a deterministic function of the selected rule and the profile. The rule set supports five computation types — *fixed_amount*, *per_member* (value times family size), *wage_days* (wage times days), *coverage*, and *tiered* (first matching tier) — with a unit and period attached to the result, such as `INR/month` or `kg/month`. A rule may carry a guard, and the first rule whose guard holds is applied. If no rule matches, the entitlement is 0 with an explicit "no entitlement rule matched the applicant profile" formula. Crucially, entitlement is computed **only** when the verdict is *eligible*, and **only** by code.

### Evidence and Provenance

Each clause, rule, and document carries a stable identifier (`<KEY>-C<n>`, `<KEY>-E<n>`, `<KEY>-D<n>`, `<KEY>-APL<level>`) that appears verbatim in the rendered guideline document. A verdict therefore returns a set of *evidence clause identifiers* — the retrieved clauses that justify it — and a notice renders them under a "Cited clauses (provenance)" line. This is the property that makes the output auditable by a human: the citizen, or a reviewing officer, can open the cited clause and check the reasoning by hand.

## The YojanaBench Benchmark

### Corpus Construction

Schemes were selected to span the high-volume central welfare programmes and 21 semantic categories: pension, livelihood, nutrition, credit, employment, scholarship, food, housing, agriculture, insurance, energy, skill, labour, water, women, health, banking, maternity, sanitation, savings, and entrepreneurship. Each scheme was encoded as a schema, following Sec. III-A, and rendered deterministically into a clause-tagged guideline document, so that the text and the structured form cannot drift apart.

**TABLE III**
Corpus statistics. Every row is the row count of a released CSV.

| Artefact | Count | Detail |
|---|---|---|
| Schemes | 36 | 35 central, 1 state (Maharashtra) |
| Eligibility clauses | 79 | all mandatory; eq 31, gte 22, lte 13, in 7, is_false 3, lt 1, and 1, or 1 |
| Entitlement rules | 41 | fixed 31, coverage 7, wage-days 1, tiered 1, per-member 1; 12 carry a guard |
| Required documents | 121 | 118 mandatory, 3 optional; 41 distinct names |
| Appeal levels | 101 | 2–3 levels per scheme; deadlines 15–120 days |
| Guideline documents | 36 | 54,703 characters total |
| Categories | 21 | largest: pension (5) |

### Question Items

Each of the 247 items records an identifier, a scheme identifier, a category, a question, a reference answer, a verdict, an entitlement value and unit, the evidence clause identifiers, an edge-case tag, a counterfactual pointer, and an applicant profile. Categories are eligibility (114), entitlement (54), documents (40), and appeal (39). Verdict labels are eligible (112), ineligible (53), informational (79 — the documents and appeal items, which have no applicant and therefore no verdict), and needs_info (3). The 168 items with a scorable verdict form the denominator for verdict accuracy; the 79 informational items are scored on answer text and document F1 only.

**TABLE IV**
Item composition (E = eligibility, A = entitlement, D = documents, P = appeal).

| Group | n | E | A | D | P | Edge | C-fact |
|---|---|---|---|---|---|---|---|
| Hand-authored | 56 | 31 | 18 | 4 | 3 | 29 | 25 |
| Rule-derived | 191 | 83 | 36 | 36 | 36 | 0 | 0 |
| **Total** | **247** | **114** | **54** | **40** | **39** | **29** | **25** |

*Edge cases* are tagged by the boundary they probe: category swap (8), boundary age (8), exclusion (5), missing document (3), boundary income (2), boundary disability (1), boundary class (1), and overlapping schemes (1). *Counterfactuals* are items that differ from a base item in exactly one field and ask what the outcome would be if that field changed; 25 such items accompany 25 base items. All 29 edge items and all 25 counterfactuals are hand-authored, which is by design: a generator that enumerates the rule space cannot produce the cases where the rule space is *almost* satisfied.

![Fig. 1. Benchmark composition: question categories (left) and answer-key provenance (right). Only the hand-authored block is an independent measurement; the derived block takes its reference answers from the engine under test.](figures/figure2_composition.png)

### Demo Applications, DBT Ledger, and Registry

Sixty-five demo applications (5 hand-authored, 60 generated) cover all 36 schemes; each records the applicant profile, the submitted document list, and a human-readable label of the expected outcome, so that a demonstration can be run without typing. A synthetic but structurally faithful DBT ledger of 20 transactions across 12 beneficiaries records, per disbursement, the sanctioned and credited amounts, the expected and actual credited account, the payee name, the channel, and a status in {credited (9), diverted (5), not_credited (3), partial (2), failed (1)}. Four records credit to a shared account labeled with an entity name — the deliberate mule-ring fixture.

### The Generation Protocol, and Why It Is Disclosed

Items are produced by a generator that preserves the first 56 items byte-for-byte and derives the remainder by running the production pipeline over hand-specified applicant profiles (83 profiles across 36 schemes), one entitlement item per scheme, and one templated documents item and one templated appeal item per scheme. The consequence must be stated plainly: **for the 191 derived items, the reference answer is produced by the same deterministic engine that the pipeline under evaluation uses.** Their text metrics are therefore near-perfect by construction and carry no independent evidence about answer quality. Their value is coverage (all 36 schemes, all four categories, all computation types) and regression detection, not measurement. The honest measure of free-text answer quality is the 56 hand-authored items, which are not derived from the engine; Sec. VI-C reports them separately. We make this split a permanent, machine-readable property of the dataset rather than a footnote.

## The Reference System

### Architecture

The system is a multi-agent pipeline of eleven agent classes: eight core agents (corpus, intake, retrieval-augmented generation, entitlement, verification, orchestrator, evaluation, appeal), two advisory agents (counterfactual, document-gap), and one notification agent. The corpus agent runs offline at start-up; the online path executes intake, retrieval, entitlement, verification, orchestration, appeal, counterfactual, document-gap, and notification, and every step is timed and logged into a per-case trace.

Table V lists the eleven agents with the mechanism each implements and the artifact it emits. The mechanism column is the one that carries the argument of the paper: every decision-bearing agent is a deterministic function of the scheme corpus and the applicant record, so its output is reproducible, diffable, and independent of any model. The two advisory agents are separated out because they never decide: they return advice, and the orchestrator re-runs the pipeline with the advice applied.

**TABLE V**
The eleven decision-path agents, the mechanism each implements, and the artifact it emits.

| Agent | Role | Deterministic mechanism | Artifact emitted |
|---|---|---|---|
| Corpus | offline store | parses 36 scheme files into 79 clauses, 41 rules, 121 document requirements, and 101 appeal levels | clause, rule, document, and appeal index with stable identifiers |
| Intake | normalise | canonicalises the applicant profile, resolves the scheme, and evaluates the document gate | normalised profile, document verdict |
| Retrieval | ground | BM25 ($k_1 = 1.5$, $b = 0.75$) plus TF-IDF cosine, min-max normalised and combined with equal weights | ranked clause hits carrying the original clause identifiers |
| Entitlement | decide | three-valued clause engine, clause precedence, and the rule's typed computation | verdict, amount, per-clause trace |
| Verification | re-derive | an independent clause scan that short-circuits on the first $F$ and keeps scanning for $?$ | agreement flag, second verdict |
| Orchestrator | fuse | rule-based confidence, evidence assembly, and a deterministic explanation template | verdict, confidence, evidence list |
| Evaluation | score | the shared scorer used for every item and every third-party submission | metrics, leaderboard rows |
| Appeal | escalate | the authority table indexed by scheme and level, with deadline arithmetic | appeal route, deadline, draft letter |
| Counterfactual | advise | the minimal satisfying value of each violated clause, self-checked by re-running the rules on a modified profile | minimum fix, action, sufficiency flag |
| Document-gap | advise | the document set difference plus a re-run that assumes the missing documents are supplied | missing documents, blocking flag, verdict if complete |
| Notification | inform | authority routing and a deterministic notice template with a dry-run outbox fallback | citizen notice, outbox record |

The pipeline has no learned component, no vector store, and no model-serving dependency, and the corpus agent's output is a pure function of the versioned scheme files.

![Fig. 2. Reference pipeline of the YojanaBench system. The solid mid-blue arrows are the deterministic decision path, the dashed orange arrows are the corpus lookup and the ledger input, the solid green arrow is the independent verification path, and the dashed green double-headed arrows are the advisory re-run loops. No language model participates in any decision.](figures/figure1_pipeline.png)

The only two places a language model may be used are rephrasing the orchestrator's deterministic explanation and drafting a free-form notice. Both have deterministic fallbacks, and if no model is reachable the system behaves identically apart from phrasing.

### Deterministic Decision Path and Independent Verification

The entitlement agent evaluates all clauses with the three-valued engine, applies the precedence of Sec. III-C, and computes the amount with the rule's computation type. The verification agent then **re-derives the decision by a separate code path**: it iterates the raw clause list itself, evaluates each clause directly rather than consuming the entitlement agent's per-clause results, short-circuits on the first $F$, and continues scanning for $?$ even after recording a needs_info condition. Agreement is a boolean; disagreement demotes the verdict to *needs_info*, removes the agreement bonus from the confidence score, flags the case for human approval, and adds an explicit "agent disagreement requires human review" line to the explanation. The two paths are not redundant: they fail differently, which is what makes the check informative.

### Retrieval with Preserved Clause Identity

Retrieval is a dependency-free hybrid: BM25 with $k_1 = 1.5$, $b = 0.75$, and smoothed IDF, and TF-IDF cosine, each min–max normalized and combined with equal weights. The tokenizer keeps alphanumerics and percent signs, so "80%" survives, and drops 31 stopwords. Critically, the retriever **never renumbers**: each hit carries the original clause identifier, and the orchestrator copies those identifiers into the evidence field and thence into the notice. Retrieval filters by scheme and by clause type; the audit path retrieves 10 clauses, of which 6 are used in the default answer path.

### Confidence and the Human-Approval Gate

Confidence is a deterministic function of the evidence, not a model output: base 0.5; plus 0.2 when evidence exists; plus 0.15 when the two decision paths agree; plus 0.15 when the verdict is *ineligible* on a failed mandatory clause; plus 0.1 when the verdict is *eligible* with a computed entitlement; plus 0.05 when documents were explicitly submitted and complete; minus 0.2 on disagreement; clamped to $[0.05, 0.98]$. A case is routed to human approval when confidence falls below 0.60, when the paths disagree, or when a high-severity document-integrity flag is raised.

### Verified Advice

**Counterfactual advisor.** For an ineligible verdict, the advisor decomposes compound clauses into leaves and computes the *minimal* satisfying value for each violated clause given its operator and direction: a `gte` clause yields the threshold with an "increase" action, an `lt` clause yields threshold minus one with a "decrease" action, and an `eq` or `in` clause yields the admissible value with a "set" action. It separates actionable fields from immutable ones — category, gender, widowhood, income-tax-payer status, institutional landholding, and SECC listing are never proposed as changeable, and an age reduction is refused as physically impossible. It then **verifies its own advice**: the proposed changes are applied to a copy of the profile and the rules are re-run, and a suggestion is marked *alone sufficient* only if a single-field probe re-evaluates to a non-failing state. Advice is therefore a checked statement about the rule set, not a plausible-sounding suggestion.

**Document-gap analyzer.** This agent answers the question a citizen actually asks at the counter: *will submitting these papers even change the verdict?* It reports the missing documents in priority order, the underlying verdict if documents were complete, and whether the document gate is blocking, as opposed to the applicant already failing a mandatory rule. A missing document that cannot change the outcome is reported as such.

### Post-Disbursement Money Trace

Seven further agents answer the question that follows a positive verdict: *the government says it paid — where is the money?* Intake normalizes the complaint and resolves the beneficiary; a lookup agent finds the disbursement by UTR or by beneficiary plus scheme; a credit-check agent asks whether the money reached the beneficiary's own registered account, comparing account digits and normalized names and flagging payees that look like an entity; a reconciliation agent computes shortfall and credited ratio; a fraud agent detects diversion, duplicate UTRs, and **mule rings**, defined as an account that is not the expected one but is credited for three or more distinct beneficiaries; an orchestrator fuses the findings into a verdict with confidence and a recommended action; and a notice agent drafts the escalation letter routed to the authority appropriate to the verdict, with a deadline — a diversion goes to the District Grievance Cell and the Bank Fraud Desk within 15 days, whereas a not-credited case goes to the Scheme Nodal Officer or Branch Manager within 30. The verdict vocabulary is eight-valued: received, not_credited, partial, diverted, failed, multiple, not_found, and needs_info.

**TABLE VI**
The seven money-trace agents and the check each one performs.

| Agent | Check performed | Signal produced |
|---|---|---|
| Trace intake | normalise the complaint and resolve the beneficiary | complaint record, beneficiary |
| DBT lookup | find the disbursement by UTR or by beneficiary plus scheme | disbursement row |
| Credit check | did the money reach the beneficiary's own registered account? | account match, entity-payee flag |
| Reconciliation | shortfall and credited ratio | credited amount, ratio |
| Fraud | diversion, duplicate UTRs, and mule rings | fraud flags |
| Trace orchestrator | fuse the signals into a verdict with confidence | verdict, confidence, action |
| Notice | route the escalation letter to the responsible authority | notice, deadline, authority |

### Interfaces and Reproducibility

The system exposes 39 API endpoints over 37 distinct paths, including a single-case audit endpoint, benchmark execution, ablation, a policy sandbox for what-if threshold changes, a leaderboard, complaint filing with role-scoped access (stdlib PBKDF2-SHA256 with 200,000 iterations and HMAC-signed 12-hour bearer tokens), an appeal register, a multilingual voice assistant, and notification channels that fall back to a dry-run outbox when no SMTP or IMAP server is configured. The test suite comprises 145 tests across nine files and covers the rule engine, agents, API, document integrity, the money trace, notifications, and the policy sandbox. There is no vector database, no embedding model, and no model-serving dependency: the pipeline is pure Python over JSON and text, so a reviewer can reproduce every number in this paper on a laptop with no network access and no API key.

## Evaluation

### Protocol and Metrics

All items are executed by the same pipeline and scored by a single shared scorer, which is also the scorer used for third-party submissions. We report verdict accuracy, over items with a scorable ground-truth verdict (168 of 247); answer accuracy, the fraction of items with token-F1 of at least 0.5 against the reference answer; token-F1 and exact match, as lexical overlap with the reference answer; absolute and relative entitlement error, the mean absolute difference between prediction and reference over items with a reference value; document F1, as set overlap on mandatory document names, over the 40 document items; five-bucket expected calibration error (ECE) over verdict-scored items, computed as

$$
\mathrm{ECE} = \sum_{b} \frac{n_b}{N} \left| \overline{c}_b - \overline{a}_b \right|
$$

where $\overline{c}_b$ and $\overline{a}_b$ are the mean confidence and mean accuracy of bucket $b$; and edge versus base accuracy, with a per-category and per-scheme breakdown. Two trivial baselines, "always eligible" and "always ineligible", are scored on the same items and published on the same leaderboard.

The evaluation asks four questions. **RQ1** asks whether a rule-grounded, language-model-free pipeline can decide welfare-scheme cases accurately and compute the benefit amount exactly. **RQ2** asks whether accuracy holds on boundary conditions and when records are incomplete. **RQ3** asks what each architectural component contributes. **RQ4** asks whether the system can account for money after the verdict, per citizen rather than in aggregate.

### RQ1: Overall Performance

**TABLE VII**
Overall metrics over 247 items (168 verdict-scorable).

| Metric | Value | Denominator / note |
|---|---|---|
| Verdict accuracy | **0.994** | 167/168 scorable items |
| Answer accuracy (F1 ≥ 0.5) | 0.794 | 247 items |
| Token-F1 | 0.757 | 247 items |
| Exact match | 0.628 | 247 items |
| Entitlement error (abs) | **0.0** | items with a reference value |
| Document F1 | **1.0** | 40 document items |
| Calibration ECE | 0.036 | 5 buckets, verdict items |
| Edge-case accuracy | 0.966 | 28/29 edge items |
| Base-case accuracy | 1.000 | 139/139 scorable base items |

**TABLE VIII**
Per-category scores.

| Category | n | Verdict acc. | Exact match | Token-F1 |
|---|---|---|---|---|
| eligibility | 114 | 1.000 | 0.728 | 0.779 |
| entitlement | 54 | 0.982 | 0.000 | 0.395 |
| documents | 40 | n/a (informational) | 0.900 | 0.976 |
| appeal | 39 | n/a (informational) | 0.923 | 0.967 |

**TABLE IX**
Baselines on the same 168 scorable items.

| System | Verdict acc. | Answer acc. | Ent. error | Doc. F1 | ECE |
|---|---|---|---|---|---|
| **YojanaBench (built-in)** | **0.994** | 0.794 | 0.0 | 1.0 | 0.036 |
| Always eligible | 0.667 | 0.000 | – | 0.000 | 0.000 |
| Always ineligible | 0.316 | 0.000 | – | 0.000 | 0.000 |

The one error is item YB-IGNDPS-0004, an edge item on the boundary-age tag whose ground truth is *eligible* and whose prediction is *ineligible*; it is the sole scheme below 1.0 verdict accuracy, at 0.875. Both the entitlement and document categories behave as expected: the entitlement category's low lexical overlap reflects the fact that generated reference answers use the terse canonical form ("Entitlement: 500 INR/month.") while the pipeline's answer is a full sentence. The *value* is exact in every case, which is what the entitlement-error metric measures, and the low overlap is a property of the metric rather than of the decision.

### RQ1 and RQ2: The Honest Split

Because the 191 derived items take their reference answers from the engine under test, we report the two blocks separately.

**TABLE X**
Block-wise scores.

| Block | n | Scorable | Verdict acc. | Token-F1 | Exact match | Answer acc. |
|---|---|---|---|---|---|---|
| Hand-authored | 56 | 49 | 0.980 (48/49) | 0.256 | 0.000 | 0.196 |
| Rule-derived | 191 | 119 | 1.000 | 0.903 | 0.812 | 0.969 |
| All | 247 | 168 | 0.994 | 0.757 | 0.628 | 0.794 |

The two blocks answer different questions. The hand-authored block is the only independent measure of *answer* quality, and it is sobering: the pipeline reproduces reference answers verbatim only 0% of the time and exceeds the lenient 0.5-F1 threshold on 19.6% of items, while still getting the *decision* right on 48 of 49 scorable items. In other words, the system decides correctly but paraphrases loosely; the lexicographic metrics penalize wording, and any claim about answer accuracy that pools the two blocks is inflated by the derived block. The derived block's role is coverage and regression detection, and it should be reported as such.

The RQ2 answer is that accuracy holds where it matters. All 29 edge items — boundary ages, incomes, disability percentages, and class levels, category swaps, exclusions, a missing-document case, and an overlapping-schemes case — and all 25 counterfactuals live in the independent block, and the system scores 28 of 29 on them, against 139 of 139 on scorable base items. The single failure is a boundary-age case, and the diagnosis is instructive rather than algorithmic: the encoded file for that scheme has no age-enhanced tier, so a perfectly correct engine applies an incomplete rule. Sec. VI-F traces it.

Table XI breaks the 29 edge items down by tag and localises the residual error. Every tag that changes *which* clause set applies rather than *where* a threshold lies is decided correctly: category swaps (8 of 8), exclusions (5 of 5), missing documents (3 of 3), and the overlapping-schemes case. The residual error is confined to the threshold tags, and only one of them — boundary age — contains a verdict error at all. The token-F1 column of the same table is the reason this table matters for the text metrics as well: the tags where the decision is right are the tags where the *wording* is worst, because a boundary item is a numeric answer and the reference answer states the number in a terse canonical form. This is the same measurement artefact that Sec. VI-C documents at the block level, visible here at the item level.

**TABLE XI**
Edge-case taxonomy with per-tag scores. The base row is the 218 items carrying no edge tag; the Scorable column counts items with a gradeable ground-truth verdict.

| Edge tag | Items | Scorable | Verdict acc. | Mean conf. | Token-F1 |
|---|---|---|---|---|---|
| base (no edge tag) | 218 | 139 | 1.000 | 0.922 | 0.827 |
| boundary age | 8 | 8 | 0.875 | 0.965 | 0.157 |
| category swap | 8 | 8 | 1.000 | 0.969 | 0.214 |
| exclusion | 5 | 5 | 1.000 | 0.980 | 0.223 |
| missing document | 3 | 3 | 1.000 | 0.850 | 0.611 |
| boundary income | 2 | 2 | 1.000 | 0.965 | 0.087 |
| boundary class | 1 | 1 | 1.000 | 0.980 | 0.095 |
| boundary disability | 1 | 1 | 1.000 | 0.980 | 0.353 |
| overlapping schemes | 1 | 1 | 1.000 | 0.950 | 0.000 |

### RQ3: Ablation

**TABLE XII**
Ablation on the 247-item benchmark.

| Variant | Items | Verdict acc. | Δ (pp) | Ent. error | Token-F1 | Answer acc. |
|---|---|---|---|---|---|---|
| Full pipeline | 247 | 0.994 | – | 0.0 | 0.757 | 0.794 |
| No verification | 247 | 0.976 | **−1.78** | 0.0 | 0.749 | 0.781 |
| LLM-style arithmetic | 247 | 0.994 | 0.00 | **1235.49** | 0.616 | 0.494 |
| No counterfactuals (base only) | 218 | 1.000 | +0.60 | 0.0 | 0.827 | 0.881 |

![Fig. 3. Ablation. Verdict accuracy (left) is almost unchanged by replacing deterministic arithmetic, while absolute entitlement error (right) explodes from 0 to 1235.49.](figures/figure3_ablation.png)

Three readings follow. *Verification earns its place.* Removing the verification agent costs 1.78 accuracy points, because that agent also carries the missing-document gate and the document-integrity check, and the losses concentrate exactly on the cases that need a second opinion. This is the same phenomenon that Blair-Stanek et al. [16] observe in a different domain, where every tested model produced false positives on adversarial steps that an expert would reject: self-assessment is not verification.

*Arithmetic must not be delegated.* Substituting a language-model-style estimator for deterministic computation leaves the *verdicts* untouched at 0.994 but destroys the *amounts*: mean absolute entitlement error rises from 0.0 to 1235.49, and answer accuracy more than halves. This is the single most important empirical result in the paper, because it demonstrates that a system can be perfectly accurate on the decision and still be useless in practice if the number it gives the citizen is wrong. It is also the direct empirical answer to the tax-law prior art: the value of neuro-symbolic decomposition is not accuracy but *exactness of the computed quantity*, and it can be obtained without a solver at all when the rules are already formalized.

*Edge cases are the hard cases.* Restricting the cohort to base items raises accuracy by 0.6 points and lifts the text metrics substantially, confirming that the boundary items are where the residual error lives.

### RQ4: Post-Disbursement Trace

The money-trace module is exercised over the 20-transaction ledger. Its behavior separates the failure modes a citizen can face: money credited to the correct account (*received*), a sanction marked paid with no credit (*not_credited*), a credit that fell short (*partial*, with the shortfall reported in rupees), and a credit that landed in an account that is not the beneficiary's (*diverted*, with the mule-ring alert raised when that account is shared by three or more beneficiaries). Each outcome routes to a named authority with a deadline and a drafted notice. The module is deterministic and offline by construction, and its fixtures cover all five ledger statuses.

### Error Analysis

Two error populations have to be separated, because they have different causes and different remedies. The first is the *decision* error, of which there is exactly one in 168 scorable items. The second is the *expression* error, and it is large, but it is not an error of the decision at all: it is the gap between a canonical answer string and a sentence.

**The single decision error.** Item YB-IGNDPS-0004 asks how much pension an 82-year-old with 90% disability receives; its hand-authored ground truth is *eligible* at the enhanced rate of Rs. 500 per month, and the pipeline answers *ineligible* with confidence 0.98. The cause is visible in the encoded scheme file and is not a reasoning defect: `data/schemes/IGNDPS-2023.json` states one mandatory age clause, IGNDPS-C2, "the applicant must be below 80 years of age", and one flat rule IGNDPS-E1 worth Rs. 300 per month. The scheme's 80-and-over enhanced tier, which the hand-authored item encodes because it is part of the published scheme, is **absent from the machine-readable corpus**. The engine is faithful to the data it was given, and the data was incomplete: a wrong corpus is indistinguishable from a wrong applicant, which is the one failure mode a rule engine cannot detect from the inside. It also explains why the derived block never exposes it — every generated IGNDPS item uses applicants below 80 years of age. The remedy is an authoring discipline, not a better engine: each hand-authored item should be traceable to a clause in the encoded file, and the benchmark should carry a cross-check that flags any item whose expected verdict no clause combination can produce. We report the error rather than patching the file, because a benchmark that silently repairs its own ground truth measures nothing.

**The expression error.** The per-scheme breakdown is in Appendix E, and Fig. 4 shows the same phenomenon as a distribution. Both make the same point: the aggregate text metrics are dominated by items whose reference answer was generated by the engine under test, so they cluster at token-F1 = 1.0 and inflate every pooled average. The hand-authored block has a median token-F1 of 0.174 and a mean of 0.256, and it is the only block that measures free-text answer quality at all. The honest reading of Table VII is therefore: the decision is essentially exact, the amount is exactly right, and the *phrasing* of the answer is not a solved problem — the system is a reasoner with a fixed sentence template, not a conversational writer. Natural phrasing is a *presentation* problem that must be measured on the hand-authored block, not a reasoning problem.

![Fig. 4. Token-F1 distribution by answer-key provenance. The rule-derived block (191 items, reference answers produced by the engine under test) concentrates at token-F1 = 1.0 and therefore measures nothing about answer quality. The hand-authored block (56 items) is spread across the low-F1 range, and it is the only independent measurement of free-text answer quality in the benchmark.](figures/figure4_provenance.png)

Fig. 4 is the clearest single picture of why the aggregate is misleading: the derived block is a spike at 1.0, because its reference answer was written by the same template the system emits, while the hand-authored block is a broad low-F1 distribution. Pooling the two yields 0.757, a number that describes neither population. The correction is not cosmetic: it is the difference between a benchmark that measures a capability and one that measures its own echo.

### Efficiency and Reproducibility

The pipeline performs no network I/O and no model inference; a full 247-item run completes in seconds on a single CPU core, and every artefact is plain JSON and text in a public repository. The 145-test suite is the executable specification of the decision semantics.

## Discussion

### What the Closest Prior Work Does That This Paper Does Not

Stating this precisely protects the contribution. Jurayj et al. [7] induce a language model to emit a correct logic program for an unseen statute — a capability YojanaBench deliberately does not require, because its rules are pre-formalized. That is a genuine trade: YojanaBench cannot adjudicate a scheme that has not been encoded, at an authoring cost of roughly one schema per scheme, whereas a Prolog-parsing system can in principle read a new statute. If the goal is *adjudicating arbitrary documents*, the tax-law line is ahead; if the goal is *auditing a bounded, high-volume set of schemes with a public answer key*, pre-formalization is strictly better, because it removes the parse step from the critical path.

Sadowski and Chudziak [8] demonstrate the same principle with an ontology rather than a program, and their measurement — 76.4% against 18.8%, variance reduced from $\sigma = 0.28$ to $\sigma = 0.08$ — is the closest published evidence that formalization, not model scale, makes rule application reliable. YojanaBench reproduces the effect in a different domain and shows that once the rules are formalized *offline*, no frontier model is required: the residual error is 1 in 168.

Choi et al. [15] show that graded difficulty is essential because base cases flatter models, and Blair-Stanek et al. [16] show that adversarial cases are where competent-looking models fail. YojanaBench adopts both instruments — 29 edge items and 25 counterfactuals — but applies them to *citizen records* rather than expert-authored analyses, and reports the failure (1 of 29) instead of hiding it in an aggregate.

### What This Paper Adds

First, a *decision-space argument*: *needs_info* is a first-class output with named missing fields, a computed verdict-if-complete, and a document-gap analyzer that states whether the missing paper would change the outcome. In the surveyed literature every system either answers or abstains; none reports what would make the answer changeable. Second, *clause-level provenance as a citizen-facing artefact*: the identifiers that make the audit auditable are printed in the notice to the citizen and the digest to the officer. Third, *verified advice*: counterfactuals and document-gap advice are checked by re-running the rule set, which converts a plausible suggestion into a checkable claim. Fourth, a *measurable cost profile*: zero inference cost, no API key, no network. Fifth, an *open measurement surface*: 247 items, per-item results, six metrics, an ablation harness, trivial baselines, and a documented submission format, so that a third party can be scored on the same items — the gap that Gao et al. [13] and Guo et al. [14] both note is unfilled in the multi-agent literature.

### Threats to Validity

**Construct validity.** The schema is an *encoding* of the scheme, authored by us, not the official text, and the guideline documents are rendered from the schemas rather than being official PDFs. If a schema misstates a rule, the benchmark is wrong in the same way the system is wrong, and the pipeline will agree with itself. This is the most serious threat and it is structural: agreement between the engine and the answer key derived from the same encoding is guaranteed on derived items. We mitigate it partially by hand-authoring 56 items against the intent of each scheme, by tagging every edge case with the boundary it probes, and by the explicit hand/derived split, but we do not claim the corpus is an authoritative statement of any scheme's rules; amounts and ceilings in the corpus are simplified and illustrative, as stated in the dataset documentation.

**Internal validity.** The headline metrics are computed on a cohort whose derived portion is circular by construction. We therefore lead with the hand-authored block for any claim about answer quality, and with the scorable verdict split for claims about decisions.

**External validity.** Thirty-five of 36 schemes are central; only one is a state scheme, in Maharashtra. Language coverage is English only at the corpus level, with Hindi and Marathi aliases in the assistant layer but no Hindi or Marathi benchmark items. The DBT ledger is synthetic. All of these bound the claims to "a bounded, encoded, offline corpus", not to "welfare decisions in India".

**Baseline validity.** The public leaderboard currently contains the built-in system and two constant baselines. No language model has been scored on the same items with the same protocol, so we cannot yet quantify the gap between a frontier model and a rule engine on this task. We report the leaderboard as open and invite such submissions; adding them is the first item of future work.

## Limitations

The corpus is a faithful encoding of the published rules as the authors read them, tagged by boundary and by the explicit hand/derived split, but it is not an authoritative statement of any scheme's rules: amounts and ceilings in the corpus should be verified against the current official text before any real use. The single decision error in Sec. VI-F is exactly this risk realised. The benchmark measures one pipeline, not a family of systems, and its text metrics are dominated by the derived block. The money trace runs on a synthetic ledger of 20 transactions, which is enough to fix the interface and the vocabulary but not to estimate a fraud rate.

## Future Work

Four extensions follow directly from the error analysis in Sec. VI-F. The corpus needs an authoring cross-check that flags any hand-authored item whose expected verdict no clause combination in the encoded files can produce, and a second encoding pass over the schemes whose tiers are incomplete. The retrieval layer can be given a structured query surface so that clause identity survives not just the answer but the notice. The money-trace module can be exercised on a larger ledger with real diversion rings rather than the four-entity fixture. And the leaderboard can be opened to third-party systems on the same 247 items, which is the measurement that the existing multi-agent literature does not provide.

## Conclusion

We argued in Sec. II that the methods are ready and the measurement is not: the RAG and multi-agent literature has matured, and since 2025 the verifiable-reasoning literature has shown in tax law that formalizing rules, rather than scaling models, is what makes statutory application reliable and auditable. What remained missing was a domain in which the rules are *benefit rules for citizens*, the records are *incomplete*, the amounts *matter*, and the money *has already been paid* — together with a measurement apparatus that lets anyone else check the claim.

YojanaBench contributes that measurement apparatus and a reference system that uses it: 36 encoded schemes with stable clause identity, 247 decision questions with 29 boundary cases and 25 counterfactuals, 65 demo applications, and a DBT ledger; a pipeline in which a three-valued rule engine decides, a second independent path re-decides, the arithmetic is computed in code, and every verdict names the clauses that produced it; advisory output that is verified by re-running the rules; and a seven-agent money trace that continues the audit past the sanction order. On the independent portion of the benchmark the system decides 48 of 49 scorable cases correctly and computes every benefit amount exactly, at zero inference cost; removing verification costs 1.78 points, and delegating the arithmetic to a language-model-style estimator inflates entitlement error from 0 to 1235.49 while leaving the verdicts untouched.

The claim we make is therefore narrow and, we hope, falsifiable: to our knowledge, one of the first open, reproducible benchmarks for welfare-scheme decision reasoning, with a verdict space that admits "one more document is needed", clause-level provenance, verified counterfactual and document-gap advice, an item-level result file, a public leaderboard with trivial baselines, and a citizen-facing money trace. The next step is not a better system but a better leaderboard: let others score their models on the same items, and let the remaining disagreements show where the rules themselves are ambiguous.

## Acknowledgment

The authors thank *funding body or named collaborator* for support.

## Appendix A: Scheme Schema

The complete schema of one scheme (Ladki Bahin, Maharashtra) as stored in the released corpus:

```
{
  "scheme_id": "LADKIBAHIN-2024",
  "name": "Mukhyamantri Majhi Ladki Bahin Yojana",
  "level": "state", "state": "Maharashtra",
  "category": "women",
  "eligibility_clauses": [
    {"clause_id": "LADKIBAHIN-C1", "field": "gender",
     "operator": "eq", "value": "female",
     "mandatory": true,
     "text": "The applicant must be a female beneficiary."},
    {"clause_id": "LADKIBAHIN-C5", "field": "annual_income",
     "operator": "lte", "value": 250000,
     "mandatory": true,
     "text": "The annual family income of the household
               must not exceed Rs. 2,50,000."}
  ],
  "entitlement_rules": [
    {"rule_id": "LADKIBAHIN-E1",
     "compute": {"type": "fixed_amount", "value": 1500,
                 "unit": "INR/month", "per_period": "month"},
     "clause_ids": ["LADKIBAHIN-C1", "LADKIBAHIN-C5"]}
  ],
  "required_documents": [
    {"doc_id": "LADKIBAHIN-D1",
     "name": "Aadhaar Card", "mandatory": true}
  ],
  "appeal_hierarchy": [
    {"level": 1, "authority": "Anganwadi Supervisor / Talathi",
     "deadline_days": 30,
     "description": "First grievance at the village level."}
  ]
}
```

## Appendix B: Evaluation-Item Schema

The benchmark is released as a JSON list; a single entitlement item is reproduced below.

```
{
  "id": "YB-PDS-0002",
  "scheme_id": "PDS-NFSA-2023",
  "category": "entitlement",
  "question": "How many kg of foodgrains per month is an
               Antyodaya (AAY) household entitled to?",
  "reference_answer": "35 kg of foodgrains per household per month.",
  "verdict": "eligible",
  "entitlement_value": 35,
  "entitlement_unit": "kg/month",
  "evidence_clause_ids": ["PDS-E1"],
  "counterfactual_of": null,
  "edge_case": null,
  "applicant": {"age": 45, "category": "SC",
                "annual_income": 60000, "region": "rural",
                "family_size": 5, "card_type": "AAY",
                "bpl": true, "is_income_tax_payer": false}
}
```

## Appendix C: Reproduction

```
git clone <repository-url> && cd YojanaBench
pip install -r requirements.txt

python scripts/build_guidelines.py   # render the 36 guideline documents
python scripts/gen_qa.py             # regenerate the 191 derived items
python scripts/gen_cases.py          # regenerate the 60 derived demo cases
python scripts/export_csv.py         # refresh data/csv/*.csv
python report.py                     # refresh reports/*.csv
python benchmark.py --name "YojanaBench (built-in)"
python -m pytest -q                  # 145 tests
python paper/make_figures.py         # rebuild Figures 1-4
python paper/make_ieee_pdf.py        # render this paper to PDF
```

Every table in this paper is a rendering of the released metric, category, edge-versus-base, ablation, and per-scheme CSV files; the hand/derived split is computed from the released benchmark JSON and the item-level result file.

## Appendix D: Artifact-to-Claim Map

**TABLE XIII**
Artifact-to-claim map.

| Claim | Where to check |
|---|---|
| 36 schemes, 79 clauses, 41 rules, 121 documents, 101 appeal levels | `data/csv/schemes.csv`, `eligibility_clauses.csv`, `entitlement_rules.csv`, `required_documents.csv`, `appeal_hierarchy.csv` |
| 247 items, category and verdict distributions, 29 edge tags, 25 counterfactuals | `data/qa/qa_benchmark.json`, `data/csv/qa_benchmark.csv` |
| 65 cases, 12 beneficiaries, 20 transactions | `data/cases/`, `data/beneficiaries.json`, `data/dbt/transactions.json` |
| All metrics in Tables VII–XIII | `reports/*.csv` |
| Figures 1–4 | `paper/make_figures.py` |
| Tri-state semantics, comparator table, confidence formula | `backend/condition_eval.py`, `backend/agents/orchestrator.py` |
| Verification as an independent path, disagreement handling | `backend/agents/verification_agent.py` |
| Counterfactual minimality and verification | `backend/agents/counterfactual_agent.py` |
| Document-gap analysis and verdict-if-complete | `backend/agents/document_gap_agent.py` |
| Money-trace stages, verdict vocabulary, mule threshold, escalation table | `backend/trace/*.py` |
| Ablation definitions | `backend/pipeline.py`, `backend/ablation.py` |
| Leaderboard protocol and submission format | `backend/leaderboard.py`, `benchmark.py` |
| The 56-item hand-authored block | first 56 items of `data/qa/qa_benchmark.json` |
| The one verdict error and its cause | `data/schemes/IGNDPS-2023.json`, item `YB-IGNDPS-0004` in `data/qa/qa_benchmark.json` |

## Appendix E: The Scheme Corpus

Table XV lists the 36 encoded schemes with the size of each one's rule set. Thirty-five are central and one is a state scheme, and the corpus spans 21 semantic categories. The corpus is deliberately uneven in rule count: a single-clause scheme such as Jal Jeevan Mission or MUDRA is encoded exactly as short as the published eligibility is, while a seven-clause scheme such as the Maharashtra Ladki Bahin Yojana carries every clause that a counter must clear. Encoding length tracks published rule length, and the benchmark inherits that unevenness: the decision difficulty of an item is a property of the scheme, not an artefact of the authoring.

**TABLE XIV**
The 36 encoded schemes: rule-set sizes and per-scheme verdict accuracy. Cl. = eligibility clauses, Rules = entitlement rules, Docs = required documents, App. = appeal levels. Items and accuracy are over the benchmark items of that scheme; IGNDPS-2023 is the only scheme below 1.000. Full names and per-scheme token-F1 are in `data/csv/schemes.csv` and `reports/per_scheme_accuracy.csv`.

| Scheme | Cl. | Rules | Docs | App. | Items | Verdict acc. |
|---|---|---|---|---|---|---|
| APY-2023 | 3 | 1 | 3 | 3 | 5 | 1.000 |
| DDUGKY-2023 | 2 | 1 | 3 | 3 | 5 | 1.000 |
| ESRAM-2023 | 2 | 1 | 3 | 3 | 5 | 1.000 |
| ICDS-2023 | 1 | 1 | 3 | 3 | 5 | 1.000 |
| IGNDPS-2023 | 4 | 1 | 5 | 3 | 11 | 0.875 |
| IGNOAPS-2023 | 2 | 2 | 4 | 3 | 15 | 1.000 |
| IGNWPS-2023 | 3 | 2 | 4 | 3 | 12 | 1.000 |
| JJM-2023 | 1 | 1 | 2 | 3 | 5 | 1.000 |
| KCC-2023 | 2 | 1 | 3 | 3 | 5 | 1.000 |
| LADKIBAHIN-2024 | 7 | 1 | 6 | 3 | 6 | 1.000 |
| MDM-2023 | 2 | 1 | 2 | 3 | 5 | 1.000 |
| MGNREGA-2023 | 2 | 1 | 3 | 2 | 10 | 1.000 |
| MUDRA-2023 | 1 | 1 | 3 | 3 | 5 | 1.000 |
| NRLM-2023 | 2 | 1 | 3 | 3 | 5 | 1.000 |
| NSP-PREMATRIC-2023 | 3 | 2 | 4 | 2 | 11 | 1.000 |
| PDS-NFSA-2023 | 3 | 2 | 3 | 2 | 12 | 1.000 |
| PMAYG-2023 | 3 | 1 | 4 | 2 | 10 | 1.000 |
| PMAYU-2023 | 2 | 1 | 4 | 3 | 5 | 1.000 |
| PMEGP-2023 | 1 | 1 | 3 | 3 | 5 | 1.000 |
| PMFBY-2023 | 1 | 1 | 4 | 3 | 5 | 1.000 |
| PMFME-2023 | 1 | 1 | 3 | 3 | 5 | 1.000 |
| PMJAY-2023 | 3 | 1 | 3 | 2 | 10 | 1.000 |
| PMJDY-2023 | 1 | 1 | 3 | 3 | 5 | 1.000 |
| PMJJBY-2023 | 2 | 1 | 3 | 3 | 5 | 1.000 |
| PMKISAN-2023 | 3 | 1 | 3 | 2 | 11 | 1.000 |
| PMKMY-2023 | 2 | 1 | 3 | 3 | 5 | 1.000 |
| PMKUSUM-2023 | 1 | 1 | 4 | 3 | 5 | 1.000 |
| PMMVY-2023 | 2 | 1 | 3 | 3 | 5 | 1.000 |
| PMS-SC-2023 | 3 | 2 | 4 | 2 | 14 | 1.000 |
| PMSBY-2023 | 2 | 1 | 3 | 3 | 5 | 1.000 |
| PMUY-2023 | 3 | 1 | 4 | 3 | 5 | 1.000 |
| PMVK-2023 | 1 | 1 | 3 | 3 | 5 | 1.000 |
| SBMG-2023 | 2 | 1 | 3 | 3 | 5 | 1.000 |
| SSY-2023 | 2 | 1 | 3 | 3 | 5 | 1.000 |
| SUI-2023 | 2 | 1 | 4 | 3 | 5 | 1.000 |
| SVA-2023 | 2 | 1 | 3 | 3 | 5 | 1.000 |

## Appendix F: Released Artefact Inventory

Table XVI lists everything the paper depends on, in the form in which it is released. Each row is a file a reader can open, and each is the single source for the claim it backs: nothing in this paper is computed from a source that is not listed here, and nothing in the tables is a hand-entered number.

**TABLE XV**
Released artefact inventory. Count is the number of files or records of the stated kind.

| Artefact | Count | Backs |
|---|---|---|
| Scheme definitions, `data/schemes/*.json` | 36 | Table XIV, every clause, rule, document, and appeal level |
| Rendered guidelines, `data/guidelines/*.txt` | 36 | the clause identifiers printed in notices and evidence lists |
| Clause, rule, document, appeal CSVs, `data/csv/` | 342 rows | the three-valued engine, the 0.0 entitlement error, and the document gate |
| Benchmark items, `data/qa/qa_benchmark.json` | 247 | every metric, with the hand and derived blocks marked |
| Demo cases, `data/cases/` | 65 | the end-to-end runs and the per-case trace |
| Beneficiary registry and DBT ledger | 12 / 20 | money-trace identity resolution and outcomes |
| Case, ledger, and registry exports, `data/csv/` | 3 files | the same content in tabular form |
| Metric reports, `reports/*.csv` | 5 files | Tables VII–XV, rendered directly from these files |
| Per-item results, `reports/item_results.csv` | 247 rows | Tables XI and XIV, and every claim about a single item |
| Agent implementations, `backend/agents/` | 11 | Table V |
| Money-trace agents, `backend/trace/` | 7 | Table VI |
| API surface, `backend/app.py` | 39 endpoints, 37 paths | the reproducibility and interface claims |
| Test suite, `tests/test_*.py` | 9 files, 145 tests | the executable specification of the decision semantics |
| Generators, `scripts/*.py` | 4 scripts | the derivation of the corpus, the items, and the cases |
| Figure sources, `paper/make_figures.py` | 4 figures | Figures 1–4 |

## References

[1] @vaishnav2024need: V. Vaishnav and G. O. Nathan, "Need of retrieval augmented generation for conversational assistants for government social welfare scheme popularization," *Int. J. Sci. Res. Arch.*, vol. 13, no. 1, pp. 1299–1312, 2024.

[2] @vaishnavi2024hybrid: P. C. Vaishnavi and A. Paramarthalingam, "AI-driven chatbot for government scheme accessibility in India using hybrid retrieval-augmented generation with large language models," *Int. J. Innov. Res. Technol.*, 2024.

[3] @karunamurthy2026rf: A. Karunamurthy and S. Barath, "AI-driven welfare scheme recommendation using random forest and RAG," *IJLTEMAS*, 2026.

[4] @bilal2026agrigov: M. Bilal and G. Gopakumar, "AgriGov: A structured multilingual dataset curation for Indian government schemes for farmers," arXiv:2606.08272, 2026.

[5] @pmkisan2024: Ministry of Agriculture and Farmers Welfare, Government of India, "AI chatbot launched for the Pradhan Mantri Kisan Samman Nidhi (PM-KISAN) scheme," Press Information Bureau, 2024.

[6] @chaitra2025first: C. R. Chaitra, P. Voora, B. R. Bikkina *et al.*, "First impressions from comparing form-based and conversational interfaces for public service access in India," in *Proc. Fourth Workshop on Bridging Human-Computer Interaction and Natural Language Processing (HCI+NLP)*, 2025, pp. 60–71.

[7] @jurayj2026logic: W. Jurayj, N. Holzenberger, and B. Van Durme, "Language models and logic programs for trustworthy tax reasoning," in *Proc. AAAI Conf. Artif. Intell. (AAAI-26)*, 2026, arXiv:2508.21051.

[8] @sadowski2025solar: A. Sadowski and J. A. Chudziak, "On verifiable legal reasoning: A multi-agent framework with formalized knowledge representations," arXiv:2509.00710, 2025.

[9] @mialon2023gaia: G. Mialon, C. Fourrier, C. Swift, T. Wolf, Y. LeCun, and T. Scialom, "GAIA: A benchmark for general AI assistants," 2023.

[10] @mathew2021docvqa: M. Mathew, D. Karatzas, and C. V. Jawahar, "DocVQA: A dataset for VQA on document images," in *Proc. IEEE/CVF Winter Conf. Appl. Comput. Vis. (WACV)*, 2021, pp. 510–517.

[11] @fei2024lawbench: Z. Fei, X. Shen, D. Zhu *et al.*, "LawBench: Benchmarking legal knowledge of large language models," 2024.

[12] @guha2024legalbench: N. Guha, J. Nyarko, D. E. Ho *et al.*, "LegalBench: A collaboratively built benchmark for measuring legal reasoning in LLMs," 2024.

[13] @gao2023rag: Y. Gao, Y. Xiong, X. Gao *et al.*, "Retrieval-augmented generation for large language models: A survey," 2023.

[14] @guo2024multiagent: T. Guo, X. Chen, Y. Wang *et al.*, "Large language model based multi-agents: A survey of progress and challenges," 2024.

[15] @choi2026plat: E. Choi, Y. Suh, S. Lee, H. Oh, J. Kang, W. Hur, H. Park, and W. Hwang, "Taxation perspectives from large language models: A case study on additional tax penalties," Univ. of Seoul, Seoul, South Korea, arXiv:2503.03444, 2025 (v2, 2026).

[16] @blairstanek2026tax: A. Blair-Stanek, N. Holzenberger, and B. Van Durme, "Can LLMs identify tax abuse?" in *Proc. AAAI Conf. Artif. Intell. (AAAI-26)*, 2026, arXiv:2508.20097.

[17] @ahmad2026mule: O. Ahmad and A. Deodhar, "Money-mule detection as a relational learning problem: A study on the RBIH NFPC dataset," arXiv:2610.21314, 2026.

[18] @rbi2025mulehunter: Reserve Bank of India, "MuleHunter.AI — AI/ML solution for mule account detection," Press Information Bureau, Government of India, 2025.

[19] @ijcrt2023dbt: "Impact assessment of the Direct Benefit Transfer scheme in India: A case study of Haryana," *Int. J. Curr. Res. Technol.*, 2023.

[20] @ijcsp2025: "Leveraging artificial intelligence and machine learning to enhance the integrity and efficiency of India's social protection and direct benefit transfer systems," *Int. J. Comput. Sci. Inf. Tech.*, 2025.
