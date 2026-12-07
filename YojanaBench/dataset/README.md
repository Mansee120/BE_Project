# YojanaBench — Per-Agent Datasets

This folder packages the ground-truth data that powers each agent in the
YojanaBench pipeline, split into **train** and **test** sets so every agent's
task can be trained (distilled into a stand-in model) or regression-tested
independently.

> **Important — YojanaBench itself is not trained.** The production system is a
> deterministic rule engine: there is no learned weight, no fine-tuning step.
> These datasets are the *task data* each agent consumes and the *labels* it is
> scored against. They exist so that (a) a reviewer can re-test any agent, and
> (b) anyone who *does* want a trained model has ready-made supervised splits.

## Layout

```
dataset/
├── build_agent_datasets.py   # regenerates everything below (deterministic)
├── <agent_name>/
│   ├── train/dataset.json    # labelled training rows
│   ├── train/dataset.csv     # same rows, flat CSV
│   ├── test/dataset.json     # held-out rows
│   └── test/dataset.csv
└── ...
```

Rebuild all folders with:

```
python dataset/build_agent_datasets.py
```

Splits are deterministic (seed = 42, stratified by label where a label exists),
so re-running reproduces identical files.

Every `train` and `test` dataset contains exactly **1,000 labelled rows**
(2,000 rows per agent). Where the source ground truth has fewer rows, the
builder expands it deterministically by cycling source rows and adding a unique
`sample_id` plus a paraphrased `question` / `query` prefix. Labels are preserved
unchanged.

## The 18 agents and their datasets

### Decision path (11 agents)

| Agent | Folder | Task the dataset supervises |
|---|---|---|
| Corpus | `corpus`, `corpus_clauses` | Indexing 36 scheme documents into 79 clauses, 41 rules, 121 document requirements, 101 appeal levels |
| Intake | `intake` | Normalising the applicant profile, resolving the scheme, evaluating the document gate |
| Retrieval | `retrieval` | Question → relevant clause identifiers (BM25 + TF-IDF ground truth) |
| Entitlement | `entitlement` | Verdict (eligible / ineligible / needs_info) + benefit amount + evidence clauses |
| Verification | `verification` | Independent re-derivation of the same verdict (agreement label) |
| Orchestrator | `orchestrator` | Fused verdict + confidence inputs + evidence list |
| Evaluation | `evaluation` | Scorer gold: reference answer, verdict and entitlement references per item |
| Appeal | `appeal` | Appeal route, level count, and deadline per scheme |
| Counterfactual | `counterfactual` | Minimal field change that flips an ineligible verdict (25 counterfactual + 29 edge-case items) |
| Document-gap | `document_gap` | Submitted vs required documents, and whether the gap is blocking |
| Notification | `notification` | Authority routing and deadline per scheme and appeal level |

### Money-trace path (7 agents)

Derived from 20 DBT transactions and 12 registered beneficiaries, then expanded
to 1,000 ledger rows with unique UTRs.

| Agent | Folder | Task the dataset supervises |
|---|---|---|
| Trace intake | `trace_intake` | Normalise the complaint, resolve the beneficiary |
| DBT lookup | `dbt_lookup` | UTR or beneficiary+scheme → disbursement row |
| Credit check | `credit_check` | Account / name match, entity-payee flag |
| Reconciliation | `reconciliation` | Shortfall and credited ratio |
| Fraud | `fraud` | Diversion, duplicate UTR, mule-ring flags |
| Trace orchestrator | `trace_orchestrator` | Fuse signals into an 8-valued verdict |
| Notice | `notice` | Escalation authority + deadline by verdict class |

## Row counts

| Agent | Train | Test | Total |
|---|---:|---:|---:|
| corpus | 1000 | 1000 | 2000 |
| corpus_clauses | 1000 | 1000 | 2000 |
| intake | 1000 | 1000 | 2000 |
| retrieval | 1000 | 1000 | 2000 |
| entitlement | 1000 | 1000 | 2000 |
| verification | 1000 | 1000 | 2000 |
| orchestrator | 1000 | 1000 | 2000 |
| evaluation | 1000 | 1000 | 2000 |
| appeal | 1000 | 1000 | 2000 |
| counterfactual | 1000 | 1000 | 2000 |
| document_gap | 1000 | 1000 | 2000 |
| notification | 1000 | 1000 | 2000 |
| trace_intake | 1000 | 1000 | 2000 |
| dbt_lookup | 1000 | 1000 | 2000 |
| credit_check | 1000 | 1000 | 2000 |
| reconciliation | 1000 | 1000 | 2000 |
| fraud | 1000 | 1000 | 2000 |
| trace_orchestrator | 1000 | 1000 | 2000 |
| notice | 1000 | 1000 | 2000 |

## Sources

Every row is derived from the project's versioned ground truth in `data/`:

- `data/qa/qa_benchmark.json` — 247 human-verified QA items (56 hand-authored,
  191 rule-derived) with verdicts, entitlement targets and evidence clause IDs
- `data/schemes/*.json` — 36 scheme guideline schemas
- `data/guidelines/*.txt` — 36 plain-text guideline documents
- `data/cases/*.json` — 65 audit cases
- `data/dbt/transactions.json` — 20 DBT disbursement transactions
- `data/beneficiaries.json` — 12 registered beneficiaries

Amounts in the benchmark are simplified/illustrative for the demo (see
`docs/DATASET_README.md`).
