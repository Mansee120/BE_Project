# YojanaBench - Overall Project Report

**An open, auditable benchmark and multi-agent audit platform for India welfare-scheme document reasoning, with a DBT money-trace grievance module**

Final-year B.E. project (Agentic AI / NLP / E-Governance)

Author: Mansi Patil

Date: 21 October 2026

Repository: https://github.com/Mansee120/BE_Project

---

## Abstract

Citizens applying for Indian welfare schemes are usually told only a final "yes" or
"no". They are rarely told which clause decided the outcome, how much money they
should receive, which missing document actually matters, what change would make
them eligible, or where a sanctioned payment went if it never reached their bank
account. Existing portals answer scheme discovery and rule-based eligibility, but
they do not expose a reproducible evaluation layer that makes such decisions
auditable.

YojanaBench addresses this gap with three integrated deliverables: (1) an open
benchmark of 36 high-volume welfare schemes with 247 human-verified question-answer
items spanning eligibility, entitlement, documents and appeal, including
counterfactual and edge cases with verdict ground truth; (2) a deterministic
multi-agent audit pipeline of ten agents that retrieves governing clauses, computes
entitlements in code, cross-checks decisions, produces clause-cited and
confidence-scored verdicts, advises on how to qualify, ranks missing documents, and
routes rejected cases to the correct appeal channel; and (3) a role-based DBT
grievance portal with a seven-agent money-trace pipeline that follows a payment from
the sanction order to the beneficiary account and detects non-credit, partial
credit, diversion and mule-account fraud rings. The complete system runs offline at
zero API cost: all decisions are deterministic Python, and a local Ollama model is
optional and used only to polish wording. On the 247-item benchmark the full
pipeline achieves 99.4 percent verdict accuracy, 100 percent document F1, an
entitlement error of 0.0 and a calibration ECE of 0.036, and the suite of 145
automated tests passes.

---

## 1. Introduction and Problem Statement

Welfare delivery in India involves dozens of schemes, each with its own eligibility
conditions, benefit formulas, required documents and grievance hierarchy. Three
practical problems follow.

1. **Opacity.** An applicant receives a binary decision without the clause that
   caused it, so the decision cannot be verified or challenged.
2. **Uncertainty.** Applications are frequently incomplete. Treating a missing
   field as "ineligible" is wrong; the honest answer is "needs information", which
   most rule engines cannot express.
3. **Post-disbursement failure.** Even an approved applicant may not receive the
   money. Tracing a Direct Benefit Transfer (DBT) across sanction orders, bank
   accounts and intermediaries is currently a manual grievance process.

The project treats each of these as a first-class engineering problem and provides
an open, reproducible benchmark so that alternative models and future systems can be
scored on exactly the same items and metrics.

---

## 2. Objectives

- Build a structured, publishable dataset of welfare schemes with clause-level
  guideline documents and verdict ground truth.
- Implement a deterministic, tri-state rule engine where "unknown" is a legitimate
  outcome that maps to a `needs_info` verdict.
- Separate decision logic and benefit mathematics from natural-language generation:
  money is always computed in Python, never by a language model.
- Provide an independent cross-check agent so that a disagreement downgrades the
  verdict instead of silently propagating an error.
- Produce grounded output: every verdict cites the clause identifiers that support
  it, together with a calibrated confidence score.
- Add advisory capabilities: counterfactual "how to qualify" guidance and honest
  document-gap analysis.
- Extend the system beyond eligibility to post-disbursement grievance handling with
  a DBT money-trace pipeline and fraud-ring detection.
- Keep the whole system offline, zero-cost and reproducible, with an open
  leaderboard for third-party scoring.

---

## 3. Scope and Deliverables

The project is organised into four functional parts.

- **Part A - Dataset.** 36 scheme schemas, 36 clause-tagged guideline documents,
  247 QA items, 65 demo application cases, synthetic beneficiary and DBT ledgers.
- **Part B - Audit pipeline.** Ten agents covering corpus ingestion, intake,
  retrieval, entitlement, verification, orchestration, evaluation, appeal routing,
  counterfactual advice and document-gap analysis.
- **Part C - Grievance and money trace.** Role-based authentication, complaint
  registration and a seven-agent DBT trace pipeline with escalation notices.
- **Part D - Application layer.** A FastAPI backend exposing 41 REST endpoints and a
  dependency-free vanilla JavaScript dashboard and grievance portal.

Two additional modules extend the platform for officials: a **Policy Sandbox** for
what-if rule simulation with budget impact, and a **Document Integrity** checker for
deterministic tamper and implausibility detection.

---

## 4. System Architecture

```
                     +--------------------------------------+
                     |        Browser (vanilla JS)          |
                     |  dashboard | grievance portal       |
                     +------------------+-------------------+
                                        |  JSON / REST
                     +------------------v-------------------+
                     |        FastAPI backend (app.py)       |
                     |  auth, audit, benchmark, sandbox,     |
                     |  appeals, complaints, email/SMS      |
                     +----+---------------------+-----------+
                          |                     |
          +---------------v--------+   +--------v-----------------+
          |  Audit pipeline        |   |  DBT trace pipeline       |
          |  (10 agents)           |   |  (7 agents)               |
          |  intake -> retrieval   |   |  intake -> lookup ->      |
          |  -> entitlement ->     |   |  credit check ->          |
          |  verification ->       |   |  reconcile -> fraud ->    |
          |  orchestrator ->       |   |  verdict -> notice        |
          |  evaluation -> appeal  |   |                           |
          |  -> counterfactual /   |   |                           |
          |  document-gap          |   |                           |
          +-----------+------------+   +-----------+---------------+
                      |                            |
          +-----------v----------------------------v---------------+
          |  Deterministic core: condition_eval, entitlement maths, |
          |  hybrid BM25+TF-IDF retrieval, stores, ledgers          |
          +-------------------------+-------------------------------+
                                    |
          +-------------------------v-------------------------------+
          |  Data: 36 schemes, 36 guidelines, 247 QA items,         |
          |  65 cases, beneficiaries, DBT transactions              |
          +---------------------------------------------------------+
```

The key architectural rule is that language models are never in the decision path.
Retrieval, rule evaluation, benefit computation, cross-checking and fraud detection
are pure Python; an optional local Ollama model may rephrase explanations only.

---

## 5. Dataset

- **Schemes.** 36 high-volume central and state welfare schemes, each described by a
  machine-readable schema containing eligibility conditions and benefit formulas,
  stored as JSON under `data/schemes/`.
- **Guidelines.** 36 clause-tagged guideline documents under `data/guidelines/`,
  generated from the schemas by `scripts/build_guidelines.py` so that every rule has
  a stable clause identifier.
- **QA benchmark.** 247 human-verified items: 114 eligibility, 54 entitlement,
  40 documents and 39 appeal. Items include counterfactuals and edge cases such as
  boundary ages, boundary incomes, disability thresholds, missing documents,
  category swaps and overlapping schemes.
- **Verdict ground truth.** Every scored item carries an `eligible`, `ineligible` or
  `needs_info` label, which is what allows verdict accuracy to be measured directly.
- **Demo cases.** 65 application cases for interactive auditing and for the Policy
  Sandbox cohort.
- **Grievance data.** A synthetic beneficiary registry and DBT transaction ledger
  that includes diversion, partial credit and mule-account scenarios as ground
  truth.

The first 56 items are hand-authored with independent human reference answers and
form the standard evaluation set used by the reports and by the public leaderboard;
the generated remainder extends coverage across every scheme in the corpus.

---

## 6. The Audit Pipeline (10 Agents)

1. **Corpus Agent.** Ingests guideline documents, splits them into clause-tagged
   units and builds the searchable clause store.
2. **Intake Agent.** Normalises the raw application into a validated case record.
3. **RAG Agent.** Performs clause-level hybrid retrieval using BM25 and TF-IDF
   scoring, preserving rule integrity at the clause level.
4. **Entitlement Agent.** Evaluates eligibility with a tri-state rule engine and
   computes the monetary benefit deterministically from the scheme formula.
5. **Verification Agent.** Independently re-derives the decision; any disagreement
   with the primary decision downgrades the result to `needs_info`.
6. **Orchestrator.** Produces the final verdict, a calibrated confidence score,
   supporting clause citations and a human-approval gate for low confidence.
7. **Evaluation Agent.** Scores predictions with exact match, token F1, verdict
   accuracy, entitlement error, document F1 and expected calibration error, with
   separate base-case and edge-case breakdowns.
8. **Appeal Agent.** Routes rejected cases to the correct authority using the
   scheme grievance hierarchy and drafts an appeal letter.
9. **Counterfactual Agent.** Finds the minimal profile changes that would flip an
   ineligible verdict to eligible, verifies which single change is sufficient and
   reports genuinely immutable blockers honestly.
10. **Document-Gap Agent.** Ranks missing documents and states whether submitting
    them would actually change the verdict.

Outputs are grounded: every verdict carries the clause identifiers used to support
it, so a human reviewer can audit the reasoning without trusting the model.

---

## 7. DBT Grievance and Money-Trace Module

### 7.1 Users and flows

The portal supports two roles with stdlib-only security: beneficiaries and
officials. Passwords are stored as PBKDF2 hashes and sessions use HMAC-signed
tokens. Complaint visibility is scoped per role.

A beneficiary registers a complaint such as "money not received" for a scheme and
period. The system then traces the corresponding disbursement.

### 7.2 The seven trace agents

1. **Intake.** Validates the complaint and resolves the beneficiary record.
2. **DBT Lookup.** Finds the disbursement by UTR or by scheme and period.
3. **Credit Check.** Verifies whether the credited account and name match the
   registered beneficiary account.
4. **Reconcile.** Compares the sanctioned amount with the credited amount and
   quantifies any shortfall.
5. **Fraud.** Detects diversion to third-party accounts, duplicate UTRs and
   mule-account rings, where one receiving account is shared by three or more
   beneficiaries.
6. **Orchestrator.** Emits a verdict with confidence and a recommended action.
7. **Notice.** Drafts an escalation notice addressed to the correct authority with a
   response deadline.

### 7.3 Verdicts

`received`, `not_credited`, `partial`, `diverted`, `failed`, `multiple`,
`not_found` and `needs_info`. Each verdict maps to a plain-language headline and a
concrete next step, which makes the output usable by a citizen without training.

---

## 8. Policy Sandbox and Document Integrity

**Policy Sandbox.** Officials can change a single eligibility rule, for example
raise an income limit or lower a pension age, and immediately see over the scheme
cohort how many verdicts flip, the total budget impact before and after, and a
per-applicant breakdown. The simulation reuses the production rule engine and the
production entitlement mathematics on an in-memory patched copy; the official corpus
is never modified and no formula is duplicated.

**Document Integrity.** The engine deliberately does not read uploaded document
content. Instead it validates that everything an application declares can plausibly
be true at the same time. It flags impossible values, cross-field conflicts such as
a below-poverty-line household with a large income, and unsubstantiated claims whose
backing certificate is not among the submitted documents. A tamper simulator lets
the sandbox report how many forged or omitted documents the checker would catch.

---

## 9. Evaluation Methodology and Results

All models are scored with the same protocol in the evaluation agent, so the
benchmark is comparable across systems.

### 9.1 Metrics

- **Verdict accuracy (primary):** correct `eligible` / `ineligible` / `needs_info`.
- **Answer accuracy:** token F1 at or above 0.5.
- **Token F1 and Exact Match:** standard reading-comprehension measures.
- **Entitlement error:** absolute and relative difference from the true benefit.
- **Document F1:** correctness of the required-document set.
- **Calibration ECE:** how well stated confidence matches observed accuracy.

### 9.2 Overall results (247 scored items)

- Items scored: 247
- Verdict accuracy: 0.994
- Answer accuracy (F1 >= 0.5): 0.794
- Token F1: 0.757
- Exact Match: 0.628
- Entitlement error, absolute and relative: 0.0
- Document F1: 1.000
- Calibration ECE: 0.036
- Edge-case accuracy: 0.966
- Base-case accuracy: 1.000

The high verdict accuracy and zero entitlement error reflect the deterministic
design. Of the 247 items, 56 are hand-authored with independent human reference
answers; the remaining 191 are generated from the rule schemas, so their reference
answers are derived from the same deterministic engine and their text metrics are
near-perfect by construction. The hand-authored block alone scores 0.196 answer
accuracy and 0.256 token F1 - the honest measure of free-text overlap.

### 9.3 Ablation study

- **Full pipeline:** 99.4 percent verdict accuracy, entitlement error 0.0.
- **No verification:** 97.6 percent accuracy, a drop of 1.8 percentage points,
  which quantifies the value of the independent cross-check.
- **LLM-only mathematics:** 99.4 percent verdict accuracy but an entitlement error of
  1235.5, showing that language models must not be trusted with benefit arithmetic.
- **No counterfactuals (base items):** 100 percent accuracy, confirming that the
  advisor adds explanation without disturbing decisions.

### 9.4 Breakdown by category and case type

- Eligibility: 114 items, verdict accuracy 1.000, token F1 0.779.
- Entitlement: 54 items, verdict accuracy 0.981, token F1 0.395.
- Documents: 40 items, document F1 1.000.
- Appeal: 39 items, token F1 0.967.
- Base cases: 218 items, verdict accuracy 1.000, token F1 0.827.
- Edge cases: 29 items, verdict accuracy 0.966, token F1 0.225.

Verdict accuracy is near-perfect on both base and edge cases, including boundary
conditions, which is the central claim of the benchmark.

---

## 10. Testing and Quality Assurance

The project ships 9 test modules containing **145 automated tests**, all passing in
approximately three minutes on the development machine (145 passed, 1 deprecation
warning from a third-party client library).

- `test_pipeline.py` - end-to-end audit pipeline behaviour.
- `test_agents.py` - individual agent contracts and outputs.
- `test_api.py` - REST endpoint behaviour and validation.
- `test_ablation.py` - ablation variants and metric computation.
- `test_advisors.py` - counterfactual and document-gap advisors.
- `test_grievance.py` - complaints, roles and money-trace verdicts.
- `test_notifications.py` - email and SMS notification handling.
- `test_policy_sandbox.py` - rule simulation and budget impact.
- `test_document_integrity.py` - implausibility and tamper detection.

---

## 11. Technology Stack

- **Language:** Python 3.10.
- **Backend:** FastAPI with Uvicorn, Pydantic models, requests.
- **Retrieval and rules:** pure Python, no external vector database; BM25 plus
  TF-IDF hybrid retrieval.
- **Frontend:** vanilla JavaScript, HTML and CSS with no build step.
- **Optional language model:** local Ollama client, used only for wording.
- **Notifications:** SMTP/IMAP email and SMS outbox for extension letters.
- **Documentation tooling:** ReportLab for Markdown-to-PDF rendering.
- **Testing:** pytest with httpx test clients.

---

## 12. Running the Project

```
pip install -r requirements.txt
python run.py
```

The launcher opens http://127.0.0.1:8000 automatically. Interactive API
documentation is available at http://127.0.0.1:8000/docs. The full test suite runs
with:

```
python -m pytest -q
```

Scoring a third-party model:

```
python benchmark.py --name "MyModel" --predictions my_predictions.json
```

The ranked table is served at `GET /api/leaderboard` and displayed on the
dashboard.

---

## 13. Novelty and Contribution

Portals such as myScheme.gov.in and its public rules API already perform scheme
discovery and rule-based eligibility, and recent research applies retrieval-augmented
generation to scheme question answering. YojanaBench does not claim to be the first
scheme finder. Its contribution is the open, reproducible evaluation layer those
tools lack, together with capabilities that are absent from them:

- An open benchmark with tri-state verdict ground truth and counterfactual and edge
  cases.
- Clause-cited verdicts with calibrated confidence and a human-approval gate.
- A counterfactual advisor that reports minimal sufficient changes and honest
  immutable blockers.
- A document-gap analyzer that states whether a missing document will actually help.
- A public leaderboard that scores any model on identical items and metrics.
- A DBT money-trace pipeline with mule-account ring detection and automatic
  escalation drafting.
- A Policy Sandbox with rule simulation and budget impact for officials.
- Deterministic document-integrity checks for implausible and tampered claims.
- Full offline operation at zero API cost.

---

## 14. Limitations

- The beneficiary and DBT ledgers are synthetic; live integration with bank and
  government systems is out of scope and would require formal authorisation.
- Guideline documents are generated from structured schemas rather than scraped from
  live portals, which favours rule integrity over document-format variety.
- Free-text answer quality is modest, as reflected in token F1 and Exact Match;
  decisions are reliable but explanations remain concise.
- Calibration is good but not perfect (ECE 0.036); confidence is not yet a formal
  probability guarantee.
- Email and SMS delivery uses outboxes and configurable SMTP/IMAP, not a production
  messaging gateway.
- The benchmark covers 36 schemes and 247 items; broader coverage would strengthen
  external validity.

---

## 15. Future Scope

- Integrate live scheme catalogues and public rules APIs to keep the corpus current.
- Add multilingual interfaces and voice interaction for low-literacy users.
- Replace the synthetic ledger with authorised DBT and banking integrations.
- Extend fraud analytics with graph-based ring detection across time and geography.
- Broaden the benchmark with more schemes, languages and annotator diversity.
- Provide a hosted leaderboard and a model-submission API.
- Add formal calibration guarantees and per-clause attribution studies.
- Package the system as a deployable government-facing service with audit logging.

---

## 16. Conclusion

YojanaBench demonstrates that welfare-scheme adjudication can be made transparent,
auditable and reproducible without relying on language models for decisions. By
combining an open benchmark, a deterministic multi-agent audit pipeline, advisory
agents, a policy simulator, document-integrity checks and a DBT money-trace
grievance module, the project covers the full citizen journey from application to
post-disbursement redress. The measured results - 99.4 percent verdict accuracy,
zero entitlement error, document F1 of 1.0 and a passing suite of 145 tests - show
that a fully offline, zero-cost design can still deliver accurate and explainable
outcomes.

---

## 17. Key References and Project Artefacts

- Project README: `README.md`
- Novelty map: `NOVELTY.md`
- Detailed explanation: `docs/Project_Explained.md`
- Mathematical details: `docs/Mathematical_Calculations.md`
- Literature review: `docs/Literature_Review.md`
- Setup guide: `docs/Setup_Guide.md`
- Dataset notes: `docs/DATASET_README.md`
- Source code: `backend/`, `frontend/`, `scripts/`, `tests/`
- Benchmark data: `data/`
- Evaluation reports: `reports/`
