"""
build_agent_datasets.py
-----------------------
Builds `dataset/<agent>/train/` and `dataset/<agent>/test/` for every agent in
the YojanaBench pipeline.

YojanaBench itself is a deterministic rule engine with no training step, so
these are task datasets derived from the project's ground truth -- each one is
the input/label pair its agent consumes and emits. They can be used to train a
stand-in model (distillation) or to regression-test a reimplementation.

All splits are deterministic (seed=42) and stratified where a label exists.
Every train and test dataset receives exactly 1,000 labelled rows; rows are
deterministically augmented from the source ground truth when necessary.

Usage:
    python dataset/build_agent_datasets.py
"""
import copy
import csv
import json
import os
import random
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE if os.path.basename(HERE) not in ("dataset", "data") else os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "dataset")
SEED = 42
TRAIN_FRAC = 0.5
TRAIN_TARGET = 1000
TEST_TARGET = 1000
TARGET_PER_AGENT = TRAIN_TARGET + TEST_TARGET

QUESTION_PREFIXES = (
    "Please answer for this case: ",
    "Consider this application: ",
    "Use the scheme rules to answer: ",
    "Answer this beneficiary question: ",
    "For the following applicant: ",
)


# ---------------------------------------------------------------- helpers
def load(rel):
    with open(os.path.join(DATA, rel), encoding="utf-8") as fh:
        return json.load(fh)


def dump_json(obj, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=2, ensure_ascii=False)


def dump_csv(rows, path, cols):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c) for c in cols})


def split_rows(rows, key=None, frac=TRAIN_FRAC, seed=SEED):
    """Deterministic split. If key is given, stratify by that field."""
    rng = random.Random(seed)
    if key:
        groups = {}
        for r in rows:
            groups.setdefault(r.get(key), []).append(r)
        train, test = [], []
        for k in sorted(groups, key=str):
            g = groups[k][:]
            rng.shuffle(g)
            n = max(1, int(round(len(g) * frac)))
            train.extend(g[:n])
            test.extend(g[n:])
        return train, test
    g = rows[:]
    rng.shuffle(g)
    n = max(1, int(round(len(g) * frac)))
    return g[:n], g[n:]


def expand_rows(rows, target, name, split):
    """Deterministically grow/trim a split to exactly `target` rows."""
    if not rows:
        raise ValueError("cannot expand empty dataset for %s/%s" % (name, split))
    if len(rows) >= target:
        return [copy.deepcopy(r) for r in rows[:target]]

    out = []
    for i in range(target):
        row = copy.deepcopy(rows[i % len(rows)])
        row["sample_id"] = "%s-%s-%04d" % (name, split, i + 1)
        cycle = i // len(rows)
        if cycle:
            prefix = QUESTION_PREFIXES[(cycle - 1) % len(QUESTION_PREFIXES)]
            for field in ("question", "query"):
                if isinstance(row.get(field), str) and row[field]:
                    row[field] = prefix + row[field]
                    break
        out.append(row)
    return out


def emit(name, rows, cols, key=None, extra=None):
    """Write 1,000 train + 1,000 test rows under dataset/<name>/."""
    train, test = split_rows(rows, key=key)
    train = expand_rows(train, TRAIN_TARGET, name, "train")
    test = expand_rows(test, TEST_TARGET, name, "test")

    base = os.path.join(OUT, name)
    if os.path.isdir(base):
        shutil.rmtree(base)
    for split, data in (("train", train), ("test", test)):
        payload = dict(extra or {})
        payload.update({"agent": name, "split": split,
                        "num_items": len(data), "items": data})
        dump_json(payload, os.path.join(base, split, "dataset.json"))
        dump_csv(data, os.path.join(base, split, "dataset.csv"), cols)
    print("%-22s train=%3d test=%3d total=%4d"
          % (name, len(train), len(test), len(train) + len(test)))
    return len(train) + len(test)


def flatten_clause(cl, scheme_id):
    return {"scheme_id": scheme_id,
            "clause_id": cl.get("clause_id"),
            "text": cl.get("text", cl.get("clause_text", "")),
            "type": cl.get("type", "")}


# ---------------------------------------------------------------- sources
qa = load("qa/qa_benchmark.json")["items"]
cases = []
for fn in sorted(os.listdir(os.path.join(DATA, "cases"))):
    if fn.endswith(".json"):
        cases.append(load(os.path.join("cases", fn)))
schemes = []
for fn in sorted(os.listdir(os.path.join(DATA, "schemes"))):
    if fn.endswith(".json"):
        schemes.append(load(os.path.join("schemes", fn)))
transactions = load("dbt/transactions.json")["transactions"]
beneficiaries = load("beneficiaries.json")["beneficiaries"]

ben_by_id = {b["beneficiary_id"]: b for b in beneficiaries}
scheme_by_id = {s["scheme_id"]: s for s in schemes}

TOTAL = 0

# ============================================================ decision path

# 1. Corpus -- scheme documents to index (clause / rule / doc / appeal).
corpus_rows = []
for s in schemes:
    sid = s["scheme_id"]
    corpus_rows.append({
        "scheme_id": sid,
        "name": s["name"],
        "category": s["category"],
        "num_clauses": len(s.get("eligibility_clauses", [])),
        "num_rules": len(s.get("entitlement_rules", [])),
        "num_documents": len(s.get("required_documents", [])),
        "num_appeal_levels": len(s.get("appeal_hierarchy", [])),
        "summary": s["summary"],
    })
TOTAL += emit("corpus", corpus_rows,
              ["scheme_id", "name", "category", "num_clauses",
               "num_rules", "num_documents", "num_appeal_levels", "summary"],
              key="category")

# clause-level corpus (the actual retrieval index units)
clause_rows = []
for s in schemes:
    for cl in s.get("eligibility_clauses", []):
        clause_rows.append(flatten_clause(cl, s["scheme_id"]))
TOTAL += emit("corpus_clauses", clause_rows,
              ["scheme_id", "clause_id", "type", "text"], key="scheme_id")

# 2. Intake -- normalise the applicant profile + resolve scheme + doc gate.
intake_rows = []
for it in qa:
    intake_rows.append({
        "id": it["id"],
        "question": it["question"],
        "applicant": json.dumps(it.get("applicant", {}), ensure_ascii=False),
        "scheme_id": it["scheme_id"],
        "submitted_documents": ";".join(it.get("submitted_documents") or []),
        "expected_category": it["category"],
    })
for c in cases:
    intake_rows.append({
        "id": c["case_id"],
        "question": c.get("label", ""),
        "applicant": json.dumps(c.get("applicant", {}), ensure_ascii=False),
        "scheme_id": c["scheme_id"],
        "submitted_documents": ";".join(c.get("submitted_documents") or []),
        "expected_category": "case",
    })
TOTAL += emit("intake", intake_rows,
              ["id", "scheme_id", "applicant", "submitted_documents",
               "question", "expected_category"], key="expected_category")

# 3. Retrieval -- query -> relevant clause ids (BM25/TF-IDF ground truth).
retrieval_rows = []
for it in qa:
    retrieval_rows.append({
        "id": it["id"],
        "scheme_id": it["scheme_id"],
        "query": it["question"],
        "relevant_clause_ids": ";".join(it.get("evidence_clause_ids") or []),
        "num_relevant": len(it.get("evidence_clause_ids") or []),
    })
TOTAL += emit("retrieval", retrieval_rows,
              ["id", "scheme_id", "query", "relevant_clause_ids",
               "num_relevant"], key="scheme_id")

# 4. Entitlement -- verdict + amount decision ground truth.
ent_rows = [it for it in qa if it.get("verdict") is not None]
ent_pub = [{
    "id": it["id"], "scheme_id": it["scheme_id"], "category": it["category"],
    "question": it["question"],
    "applicant": json.dumps(it.get("applicant", {}), ensure_ascii=False),
    "verdict": it.get("verdict"),
    "entitlement_value": it.get("entitlement_value"),
    "entitlement_unit": it.get("entitlement_unit"),
    "evidence_clause_ids": ";".join(it.get("evidence_clause_ids") or []),
    "edge_case": bool(it.get("edge_case")),
} for it in ent_rows]
TOTAL += emit("entitlement", ent_pub,
              ["id", "scheme_id", "category", "question", "applicant",
               "verdict", "entitlement_value", "entitlement_unit",
               "evidence_clause_ids", "edge_case"], key="verdict")

# 5. Verification -- same cases, labelled for independent re-derivation.
ver_pub = [dict(r, expected_agreement=True) for r in ent_pub]
TOTAL += emit("verification", ver_pub,
              ["id", "scheme_id", "category", "verdict", "entitlement_value",
               "evidence_clause_ids", "expected_agreement"], key="verdict")

# 6. Orchestrator -- fused verdict + evidence + confidence inputs.
orch_rows = [{
    "id": it["id"], "scheme_id": it["scheme_id"], "category": it["category"],
    "question": it["question"], "verdict": it.get("verdict"),
    "evidence_clause_ids": ";".join(it.get("evidence_clause_ids") or []),
    "has_entitlement": it.get("entitlement_value") is not None,
    "edge_case": bool(it.get("edge_case")),
    "counterfactual": bool(it.get("counterfactual_of")),
} for it in qa]
TOTAL += emit("orchestrator", orch_rows,
              ["id", "scheme_id", "category", "question", "verdict",
               "evidence_clause_ids", "has_entitlement", "edge_case",
               "counterfactual"], key="category")

# 7. Evaluation -- scorer gold rows (prediction vs reference).
ev_rows = [{
    "id": it["id"], "category": it["category"],
    "reference_answer": it["reference_answer"],
    "verdict_reference": it.get("verdict"),
    "entitlement_reference": it.get("entitlement_value"),
    "scorable_verdict": it.get("verdict") in
        ("eligible", "ineligible", "needs_info"),
} for it in qa]
TOTAL += emit("evaluation", ev_rows,
              ["id", "category", "reference_answer", "verdict_reference",
               "entitlement_reference", "scorable_verdict"], key="category")

# 8. Appeal -- appeal routing + deadline ground truth.
appeal_rows = []
for it in qa:
    if it["category"] == "appeal":
        s = scheme_by_id.get(it["scheme_id"], {})
        hier = s.get("appeal_hierarchy", [])
        appeal_rows.append({
            "id": it["id"], "scheme_id": it["scheme_id"],
            "question": it["question"],
            "reference_answer": it["reference_answer"],
            "num_levels": len(hier),
            "levels": ";".join(
                str(l.get("level", l.get("authority", ""))) for l in hier),
        })
TOTAL += emit("appeal", appeal_rows,
              ["id", "scheme_id", "question", "reference_answer",
               "num_levels", "levels"], key=None)

# 9. Counterfactual -- minimal-fix advice ground truth.
cf_rows = [{
    "id": it["id"], "scheme_id": it["scheme_id"],
    "counterfactual_of": it.get("counterfactual_of"),
    "question": it["question"],
    "applicant": json.dumps(it.get("applicant", {}), ensure_ascii=False),
    "verdict": it.get("verdict"),
    "reference_answer": it["reference_answer"],
} for it in qa if it.get("counterfactual_of") or it.get("edge_case")]
TOTAL += emit("counterfactual", cf_rows,
              ["id", "scheme_id", "counterfactual_of", "question",
               "applicant", "verdict", "reference_answer"], key="verdict")

# 10. Document-gap -- missing-document analysis ground truth.
doc_rows = [{
    "id": it["id"], "scheme_id": it["scheme_id"],
    "question": it["question"],
    "submitted_documents": ";".join(it.get("submitted_documents") or []),
    "required_documents": ";".join(
        d.get("name", str(d)) for d in
        scheme_by_id.get(it["scheme_id"], {}).get("required_documents", [])),
    "verdict": it.get("verdict"),
    "reference_answer": it["reference_answer"],
} for it in qa if it["category"] == "documents"]
TOTAL += emit("document_gap", doc_rows,
              ["id", "scheme_id", "question", "submitted_documents",
               "required_documents", "verdict", "reference_answer"],
              key="verdict")

# 11. Notification -- authority routing + notice ground truth.
notif_rows = []
for s in schemes:
    for lvl in s.get("appeal_hierarchy", []):
        notif_rows.append({
            "scheme_id": s["scheme_id"],
            "level": lvl.get("level", ""),
            "authority": lvl.get("authority", lvl.get("office", "")),
            "deadline_days": lvl.get("deadline_days", lvl.get("deadline", "")),
        })
TOTAL += emit("notification", notif_rows,
              ["scheme_id", "level", "authority", "deadline_days"],
              key="scheme_id")

# ============================================================ money trace

# expected verdict derived from the transaction status
STATUS_TO_VERDICT = {
    "credited": "received", "partial": "partial", "diverted": "diverted",
    "failed": "failed", "not_found": "not_found",
}


def enriched(tx):
    ben = ben_by_id.get(tx.get("beneficiary_id"), {})
    return {
        "utr": tx.get("utr"),
        "scheme_id": tx.get("scheme_id"),
        "beneficiary_id": tx.get("beneficiary_id"),
        "beneficiary_name": tx.get("beneficiary_name"),
        "aadhaar_last4": tx.get("aadhaar_last4"),
        "sanctioned_amount": tx.get("sanctioned_amount"),
        "credited_amount": tx.get("credited_amount"),
        "bank_name": tx.get("bank_name"),
        "expected_account_last4": tx.get("expected_account_last4"),
        "credited_to_account_last4": tx.get("credited_to_account_last4"),
        "credited_to_name": tx.get("credited_to_name"),
        "registry_account_last4": ben.get("account_last4"),
        "registry_name": ben.get("name"),
        "credit_date": tx.get("credit_date"),
        "status": tx.get("status"),
        "remarks": tx.get("remarks", ""),
        "expected_verdict": STATUS_TO_VERDICT.get(
            tx.get("status"), "needs_info"),
    }


def expand_transactions(base_rows, target=TARGET_PER_AGENT):
    """Create a deterministic ledger with unique UTRs for both splits."""
    out = []
    for i in range(target):
        tx = copy.deepcopy(base_rows[i % len(base_rows)])
        tx["source_utr"] = tx.get("utr")
        tx["utr"] = "UTR2026S%06d" % (i + 1)
        out.append(enriched(tx))
    return out


enriched_tx = expand_transactions(transactions)
tx_cols = list(enriched_tx[0].keys())

# 12. Trace intake -- complaint -> resolved beneficiary.
TOTAL += emit("trace_intake", enriched_tx, tx_cols, key="status")

# 13. DBT lookup -- UTR / beneficiary+scheme -> disbursement row.
TOTAL += emit("dbt_lookup",
              [{k: r[k] for k in
                ("utr", "beneficiary_id", "scheme_id", "sanctioned_amount",
                 "credited_amount", "status", "credit_date")}
               for r in enriched_tx],
              ["utr", "beneficiary_id", "scheme_id", "sanctioned_amount",
               "credited_amount", "status", "credit_date"], key="status")

# 14. Credit check -- account / name match flags.
credit_rows = []
for r in enriched_tx:
    acct_match = (r["expected_account_last4"] ==
                  r["credited_to_account_last4"])
    name_match = (str(r.get("registry_name", "")).lower() ==
                  str(r.get("credited_to_name", "")).lower())
    credit_rows.append(dict(r, account_match=acct_match,
                            name_match=name_match,
                            entity_payee=not name_match and not acct_match))
TOTAL += emit("credit_check", credit_rows,
              ["utr", "expected_account_last4", "credited_to_account_last4",
               "registry_account_last4", "credited_to_name", "registry_name",
               "account_match", "name_match", "entity_payee", "status"],
              key="status")

# 15. Reconciliation -- shortfall + credited ratio.
rec_rows = []
for r in enriched_tx:
    san, cre = r["sanctioned_amount"] or 0, r["credited_amount"] or 0
    rec_rows.append(dict(r, shortfall=max(0, san - cre),
                         credited_ratio=(round(cre / san, 4) if san else 0)))
TOTAL += emit("reconciliation", rec_rows,
              ["utr", "sanctioned_amount", "credited_amount", "shortfall",
               "credited_ratio", "status", "expected_verdict"], key="status")

# 16. Fraud -- diversion, duplicate UTR, mule-ring flags.
from collections import Counter
ben_credit_counts = Counter(
    r["credited_to_account_last4"] for r in enriched_tx
    if r["credited_to_account_last4"] and
    r["credited_to_account_last4"] != r["expected_account_last4"])
utr_counts = Counter(r["utr"] for r in enriched_tx)
fraud_rows = []
for r in enriched_tx:
    acc = r["credited_to_account_last4"]
    fraud_rows.append(dict(
        r,
        is_diversion=(r["expected_verdict"] == "diverted"),
        is_duplicate_utr=(utr_counts[r["utr"]] > 1),
        is_mule_ring=(ben_credit_counts.get(acc, 0) >= 3),
        mule_beneficiary_count=ben_credit_counts.get(acc, 0),
    ))
TOTAL += emit("fraud", fraud_rows,
              ["utr", "beneficiary_id", "expected_account_last4",
               "credited_to_account_last4", "is_diversion",
               "is_duplicate_utr", "is_mule_ring", "mule_beneficiary_count",
               "status", "expected_verdict"], key="status")

# 17. Trace orchestrator -- fused verdict + confidence inputs.
TOTAL += emit("trace_orchestrator", enriched_tx, tx_cols, key="expected_verdict")

# 18. Notice -- escalation routing by verdict class.
NOTICE_ROUTE = {
    "received": ("Scheme Nodal Officer", 30),
    "not_credited": ("Scheme Nodal Officer / Branch Manager", 30),
    "partial": ("Scheme Nodal Officer", 30),
    "diverted": ("District Grievance Cell + Bank Fraud Desk", 15),
    "failed": ("Bank Fraud Desk", 15),
    "multiple": ("District Grievance Cell", 15),
    "not_found": ("Scheme Nodal Officer", 30),
    "needs_info": ("Scheme Nodal Officer", 30),
}
notice_rows = []
for r in enriched_tx:
    auth, days = NOTICE_ROUTE.get(r["expected_verdict"], ("Scheme Nodal Officer", 30))
    notice_rows.append({
        "utr": r["utr"], "scheme_id": r["scheme_id"],
        "beneficiary_name": r["beneficiary_name"],
        "expected_verdict": r["expected_verdict"],
        "routed_authority": auth, "deadline_days": days,
    })
TOTAL += emit("notice", notice_rows,
              ["utr", "scheme_id", "beneficiary_name", "expected_verdict",
               "routed_authority", "deadline_days"], key="expected_verdict")

print("\nTOTAL labelled rows written: %d" % TOTAL)
print("datasets: %d x %d rows" % (TOTAL // TARGET_PER_AGENT, TARGET_PER_AGENT))
