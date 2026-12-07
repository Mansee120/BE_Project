---
title: "AI-Driven Conversational Agent for Enhancing Government Schemes: A Rule-Grounded and Auditable Framework"
venue: "IEEE International Conference (submission draft)"
authors: "Mansi Patil | patilmansiv12@gmail.com; Prachi Landge | prachilandge2021@gmail.com; Shweta Nakhate | shwetanakhate24@gmail.com; Om Bhavsar | ombhavsar305@gmail.com"
affiliation: "Dept. of Artificial Intelligence and Machine Learning"
institution: "Alard College of Engineering and Management"
location: "Pune, Maharashtra, India"
guide: "Prof. Disha Nagpure"
---

**Abstract—** Citizens often struggle to determine which welfare schemes they qualify for, how much they will receive, and why an application was rejected. Existing portals and chatbots support discovery and conversation, but they rarely expose a reproducible decision. This paper presents a rule-grounded conversational agent that combines natural-language intake with a machine-readable scheme knowledge base. Eligibility conditions, entitlement rules, document requirements, and appeal paths are encoded as stable clauses. A deterministic three-valued engine returns eligible, ineligible, or needs_info, computes the benefit amount in code, and cites the clauses that decided the case. An independent verification path re-derives the result, while lexical retrieval keeps clause identifiers attached to every explanation. The released snapshot contains 35 scheme schemas, 72 eligibility clauses, 40 entitlement rules, 115 document entries, 98 appeal levels, 241 benchmark items, and 62 demo applications. On the project evaluation cohort, the pipeline reports 99.4% verdict accuracy, zero absolute entitlement error, document F1 of 1.0, and calibration error of 0.036, entirely offline. The results indicate that a conversational front end can remain useful without delegating high-stakes decisions to a language model.

**Index Terms—** Conversational agents, explainability, government schemes, retrieval-augmented generation, rule-based reasoning, welfare systems.

## Introduction

Government welfare schemes are a primary interface between the state and the citizen. A scheme decides whether a person is eligible, what benefit they receive, which documents they must submit, and where they can appeal. For the citizen, this is a high-stakes decision. For the administration, it is a high-volume one. The underlying information is public but fragmented across scheme guidelines, departmental circulars, and portal pages. The decision itself is usually undocumented: a rejection may arrive without a clause-level reason, and a citizen may not know whether a missing document or an unmet condition caused the outcome.

Conversational interfaces are a natural response to this problem. A chatbot can accept a citizen's circumstances in ordinary language, retrieve the relevant scheme text, and explain the result in a short answer. Recent work has shown that retrieval-augmented generation can ground scheme answers in official documents [1], [2], and interface studies report that citizens prefer a conversational flow over long forms [6]. A recent agent for government healthcare schemes further demonstrates that personalized recommendations can improve access [11]. These systems make scheme information easier to reach, but most of them stop at discovery, recommendation, or free-text explanation. They do not publish a decision-level answer key, they do not compute the benefit amount under an explicit rule, and they do not treat an incomplete application as a distinct outcome.

This paper describes a conversational agent for Indian welfare schemes that is designed around auditability rather than open-ended generation. The system separates four concerns: understanding the citizen's request, retrieving the relevant scheme clauses, applying the rules deterministically, and explaining the result with evidence. A language model may rephrase the final explanation, but it does not decide eligibility or compute the amount. The main contributions are: a clause-addressable scheme corpus with stable identifiers; a three-valued decision engine that distinguishes ineligible from needs_info; an independent verification path that re-derives the decision; a benchmark of scheme questions with verdict ground truth; and a post-disbursement money-trace module that continues the audit after payment. The result is a conversational system whose answers can be checked by a citizen, a caseworker, or a reviewing officer.

## Related Work

Research on government-scheme access has followed two broad lines. The first is retrieval and conversation. Vaishnav and Nathan [1] build a retrieval-augmented chatbot over a large scheme corpus and show that grounding reduces hallucination relative to a bare language model. Vaishnavi and Paramarthalingam [2] combine lexical and dense retrieval with a rule-based personalization filter, while Chaitra et al. [6] compare form-based and conversational access and find that users prefer the conversational interface. The PM-KISAN assistant shows that scheme question answering is now an official service. These systems establish that citizens will use conversational access and that retrieval improves answer grounding. Their evaluation, however, is usually answer-level or usability-level. They do not report whether the underlying eligibility decision is correct, and they do not represent the case where the available record is insufficient.

The second line is verifiable reasoning over statutory rules. Jurayj et al. [4] translate tax statutes and case facts into logic programs and let a symbolic solver compute the answer. Sadowski and Chudziak [5] formalize legal concepts into an ontology and use a multi-agent pipeline to map facts onto the schema before symbolic inference. Both demonstrate that separating rule interpretation from rule application makes statutory reasoning more reliable. Their setting, however, assumes that the case is fully specified and that the rules have already been formalized. Welfare applications violate both assumptions: records are partial, and scheme rules are written for administrators rather than for a solver.

Broader benchmarks provide the evaluation discipline that this work adopts. GAIA [9] popularized real questions with verified answers, and DocVQA [10] established extractive question answering over documents. Surveys of retrieval-augmented generation [7] and multi-agent systems [8] describe the architectural patterns used here, but they also note the absence of shared task-level evaluation. The present work is closest to the scheme-access line in domain and to the statutory-reasoning line in method. Its distinguishing artefact is a decision-level benchmark: every item carries a verdict, an entitlement where one exists, and the identifiers of the clauses that justify the answer.

## Proposed System

### System Overview

The system is organized as a pipeline rather than a single model. A conversational intake agent converts the citizen's message and profile into a structured case. A retrieval agent selects the relevant scheme and clause set. A deterministic entitlement agent evaluates the clauses and computes the benefit. A verification agent re-derives the decision through a separate code path. An orchestrator merges the outputs, attaches evidence identifiers, and produces a notice. Advisory agents can suggest a counterfactual change or identify a missing document, but their suggestions are accepted only after the rules are re-run. A language model is optional and is restricted to phrasing; if no model is available, the system falls back to deterministic templates.

This separation is deliberate. A conversational agent can be helpful at the front end without being trusted with the final decision. The decision path is pure Python over JSON and text, so a reviewer can reproduce a case on a laptop with no network access and no API key.

### Scheme Knowledge Base

A scheme $S$ is represented as a tuple $(C, R, D, A)$. $C$ is a set of eligibility clauses, each with a stable identifier, a field, an operator, a value, and a mandatory flag. $R$ is a set of entitlement rules, each with a computation type and an optional guard. $D$ is a set of required documents, and $A$ is an ordered appeal hierarchy with authorities and deadlines. An applicant profile is a partial map from field names to values, and a case combines a scheme, a profile, and the documents the citizen submitted.

Every clause, rule, document, and appeal level carries an identifier such as `PMKISAN-C2` or `PMAY-E1`. The identifier is preserved through retrieval, decision, explanation, and notice. This is the property that makes the output auditable: a citizen can open the cited clause and check the reasoning by hand.

### Conversational Intake and Retrieval

The intake agent extracts the scheme of interest and the applicant fields needed by that scheme. Missing fields are not treated as errors. They are recorded as unknown and passed to the decision engine. The retrieval layer uses BM25 and TF-IDF cosine similarity, each normalized and combined with equal weights. The tokenizer preserves alphanumerics and percent signs, so thresholds such as "80%" survive. The retriever filters by scheme and clause type and never renumbers a hit. Each retrieved clause keeps its original identifier, which the orchestrator copies into the evidence field.

The conversational layer supports English text with Hindi and Marathi aliases in the assistant interface. The corpus itself is English, and the benchmark is English. This is a deliberate scope limit: the goal of the present release is to establish the decision protocol, not to claim complete multilingual coverage.

### Decision, Entitlement, and Verification

Clause evaluation is three-valued. For a comparison clause, the result is true if the field is known and the comparison holds, false if it is known and the comparison fails, and unknown if the field is absent or has an unsupported type. Compound clauses use Kleene-style semantics: an AND is false if any operand is false, unknown if no operand is false but some operand is unknown, and true otherwise; an OR is true if any operand is true, unknown if no operand is true but some operand is unknown, and false otherwise. The scheme verdict is ineligible if any mandatory clause is false, needs_info if no mandatory clause is false but some clause is unknown or a mandatory document is missing, and eligible otherwise.

Entitlement is computed only when the verdict is eligible, and only in code. The rule set supports fixed amount, per-member, wage-days, coverage, and tiered computations, with a unit and period attached to the result. If no rule matches, the entitlement is zero with an explicit formula. The verification agent then evaluates the raw clause list independently, short-circuits on the first false clause, and continues scanning for unknown clauses. If the two paths disagree, the verdict is demoted to needs_info, the confidence is reduced, and the case is flagged for human review. The two paths fail differently, which is what makes the check informative.

## Methodology

### Rule Encoding and Data Preparation

Schemes were selected to cover high-volume central programmes across pension, livelihood, nutrition, credit, employment, scholarship, food, housing, agriculture, insurance, energy, skill, labour, water, women, health, banking, maternity, sanitation, savings, and entrepreneurship. Each scheme was read from official sources and encoded as a schema. The schema was then rendered deterministically into a clause-tagged guideline document, so that the structured form and the readable text cannot drift apart. Amounts and ceilings in the corpus are simplified and illustrative; they are not a substitute for the current official notification.

### Benchmark Construction

The benchmark contains 241 items across eligibility, entitlement, documents, and appeal. Each item records an identifier, a scheme identifier, a category, a question, a reference answer, a verdict, an entitlement value and unit, the evidence clause identifiers, an edge-case tag, a counterfactual pointer, and an applicant profile. The set includes 29 edge items and 25 counterfactuals. Edge items probe category swaps, boundary ages, boundary incomes, disability thresholds, exclusions, missing documents, and overlapping schemes. Counterfactual items differ from a base item in exactly one field. These cases are important because a generator that enumerates the rule space cannot produce the cases where the rule space is almost satisfied.

Sixty-two demo applications cover the encoded schemes. Each records the applicant profile, the submitted documents, and a human-readable label of the expected outcome. A synthetic but structurally faithful Direct Benefit Transfer ledger contains 20 transactions across 12 beneficiaries. Each transaction records the sanctioned and credited amounts, the expected and actual account, the payee name, the channel, and a status in {credited, diverted, not_credited, partial, failed}. Four records credit a shared account labelled with an entity name, which serves as the mule-ring fixture.

### Post-Disbursement Money Trace

Seven further agents answer the question that follows a positive verdict: the government says it paid, so where is the money? An intake agent normalizes the complaint and resolves the beneficiary. A lookup agent finds the disbursement by UTR or by beneficiary and scheme. A credit-check agent asks whether the money reached the beneficiary's own registered account. A reconciliation agent computes the shortfall and credited ratio. A fraud agent detects diversion, duplicate UTRs, and mule rings, defined as an account that is not the expected one but is credited for three or more distinct beneficiaries. An orchestrator fuses the findings into a verdict with confidence and a recommended action, and a notice agent drafts the escalation letter for the appropriate authority with a deadline.

## Results and Discussion

### Implementation and Dataset

The system is implemented in pure Python and exposes 39 API endpoints over 37 distinct paths. The test suite contains 145 tests covering the rule engine, agents, API, document integrity, money trace, notifications, and the policy sandbox. There is no vector database, no embedding model, and no model-serving dependency. The packaged snapshot is summarized in Table I.

**TABLE I**
Packaged dataset snapshot.

| Component | Count | Detail |
|---|---|---|
| Scheme schemas | 35 | Central schemes with one state case |
| Eligibility clauses | 72 | Clause identifiers, fields, operators, values |
| Entitlement rules | 40 | Fixed, coverage, wage-days, tiered, per-member |
| Required-document entries | 115 | Mandatory and supporting documents |
| Appeal levels | 98 | Authority, level, and deadline |
| Benchmark items | 241 | Eligibility, entitlement, documents, appeal |
| Edge and counterfactual items | 29 + 25 | Boundary, exclusion, missing-document cases |
| Demo applications | 62 | Applicant profiles for end-to-end audit |
| DBT ledger | 20 | 12 beneficiaries, five statuses |

### Evaluation

The evaluation asks whether a rule-grounded, language-model-free pipeline can decide scheme cases accurately, whether it can compute the amount exactly, and whether the decision remains auditable on boundary and incomplete cases. The project evaluation cohort reports 99.4% verdict accuracy, zero absolute entitlement error, document F1 of 1.0, calibration error of 0.036, and 96.6% edge-case accuracy. The system runs fully offline at zero inference cost. These results are summarized in Table II.

**TABLE II**
Reported evaluation outcomes.

| Metric | Result | Interpretation |
|---|---|---|
| Verdict accuracy | 99.4% | Decision matches the benchmark key |
| Entitlement error (absolute) | 0.0 | Computed amount matches exactly |
| Document F1 | 1.0 | Required-document set is correct |
| Calibration error | 0.036 | Confidence tracks correctness |
| Edge-case accuracy | 96.6% | Boundary and exclusion cases |
| Inference cost | 0 | Deterministic, offline pipeline |

The ablations clarify where the gains come from. Removing the verification agent reduces verdict accuracy by 1.78 percentage points, because that agent also carries the missing-document gate and the document-integrity check. Replacing deterministic arithmetic with a language-model-style estimator leaves the verdicts unchanged but raises mean absolute entitlement error from 0 to 1235.49 and more than halves answer accuracy. This is the central empirical lesson: a system can appear correct on the decision and still be unusable if the amount it gives the citizen is wrong. Arithmetic must remain in code.

The error analysis is equally informative. The single reported decision error is an edge case in which the machine-readable scheme file lacks an enhanced age tier that the published scheme contains. The engine is faithful to the data it was given; the data was incomplete. This is the one failure mode a rule engine cannot detect from the inside, and it argues for an authoring cross-check that ties every hand-authored item to a clause in the encoded file.

### Limitations

The schema is an encoding of each scheme, authored by the project team, not the official text itself. If a schema misstates a rule, the benchmark and the system can agree with each other while both are wrong. The guideline documents are rendered from the schemas rather than being official PDFs. Thirty-four of the 35 schemes are central, and only one is a state scheme. The corpus is English, with Hindi and Marathi aliases only in the assistant layer. The DBT ledger is synthetic and is large enough to fix the interface and vocabulary, but not to estimate a fraud rate. The benchmark measures one pipeline, not a family of systems, and its text metrics are dominated by items whose reference answers were derived from the same engine. The hand-authored block is the independent measure of answer quality, and it is reported separately.

## Conclusion and Future Work

This paper presented a conversational agent for government schemes that keeps the decision path deterministic and auditable. The system encodes scheme rules as stable clauses, retrieves them without losing identifiers, returns a three-valued verdict, computes the benefit in code, and verifies the result through a second path. The conversational layer makes the system accessible; the rule layer makes it accountable. On the project benchmark, the pipeline decides almost all cases correctly and computes every reported benefit amount exactly, at zero inference cost.

Future work has four directions. The corpus needs a second encoding pass and an authoring cross-check that flags any item whose expected verdict no clause combination can produce. The assistant layer needs benchmark items in Hindi and Marathi, not only aliases. The money-trace module needs a larger ledger with realistic diversion rings. Finally, the benchmark should be opened to third-party systems on the same items, so that the remaining disagreements show where the rules themselves are ambiguous rather than where one implementation happens to fail.

## References

[1] V. Vaishnav and G. O. Nathan, "Need of retrieval augmented generation for conversational assistants for government social welfare scheme popularization," *Int. J. Sci. Res. Arch.*, vol. 13, no. 1, pp. 1299–1312, 2024.

[2] P. C. Vaishnavi and A. Paramarthalingam, "AI-driven chatbot for government scheme accessibility in India using hybrid retrieval-augmented generation with large language models," *Int. J. Innov. Res. Technol.*, 2024.

[3] A. Karunamurthy and S. Barath, "AI-driven welfare scheme recommendation using random forest and RAG," *IJLTEMAS*, 2026.

[4] W. Jurayj, N. Holzenberger, and B. Van Durme, "Language models and logic programs for trustworthy tax reasoning," in *Proc. AAAI Conf. Artif. Intell. (AAAI-26)*, 2026, arXiv:2508.21051.

[5] A. Sadowski and J. A. Chudziak, "On verifiable legal reasoning: A multi-agent framework with formalized knowledge representations," arXiv:2509.00710, 2025.

[6] C. R. Chaitra, P. Voora, B. R. Bikkina *et al.*, "First impressions from comparing form-based and conversational interfaces for public service access in India," in *Proc. Fourth Workshop on Bridging Human-Computer Interaction and Natural Language Processing (HCI+NLP)*, 2025, pp. 60–71.

[7] Y. Gao, Y. Xiong, X. Gao *et al.*, "Retrieval-augmented generation for large language models: A survey," arXiv:2312.10997, 2023.

[8] T. Guo, X. Chen, Y. Wang *et al.*, "Large language model based multi-agents: A survey of progress and challenges," arXiv:2402.01680, 2024.

[9] G. Mialon, C. Fourrier, C. Swift, T. Wolf, Y. LeCun, and T. Scialom, "GAIA: A benchmark for general AI assistants," arXiv:2311.12983, 2023.

[10] M. Mathew, D. Karatzas, and C. V. Jawahar, "DocVQA: A dataset for VQA on document images," in *Proc. IEEE/CVF Winter Conf. Appl. Comput. Vis. (WACV)*, 2021, pp. 510–517.

[11] A. Ramathilagam, T. Vignesh Abranantham, S. Nova, and E. Pandian, "AI-driven conversational agent for enhancing government schemes," in *Proc. Int. Conf. Computational Innovations and Engineering Sustainability (ICCIES)*, 2025, doi: 10.1109/ICCIES63851.2025.11033042.

[12] Reserve Bank of India, "MuleHunter.AI — AI/ML solution for mule account detection," Press Information Bureau, Government of India, 2025.
