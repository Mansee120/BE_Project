/* =====================================================================
   YojanaBench dashboard logic
   Vanilla JS single-page app that talks to the FastAPI backend.
   ===================================================================== */
(function () {
  "use strict";

  // ------------------------------ state ------------------------------------
  const state = {
    schemes: [],            // compact summaries
    fullSchemes: {},        // scheme_id -> full schema
    stats: null,
    cases: [],
    lastBenchmark: null,
    lastAuditPayload: null,
    verifyDemoDocs: [],
    verifyDemoLabel: "",
    verifyDemoPerson: "",
    verifyDemoVariant: "genuine",
  };

  const AGENTS = [
    "Corpus", "Intake", "RAG", "Entitlement",
    "Verification", "Orchestrator", "Evaluation", "Appeal",
  ];

  // Sample data shown on load so the dashboard looks complete while explaining
  // the project offline. Clicking any "Run / Generate / Load" button replaces
  // this preview with live results from the backend.
  const DUMMY = {
    stats: {
      schemes: 35,
      guideline_documents: 35,
      clauses: 325,
      estimated_pages: 29.2,
      qa_pairs: 241,
      qa_edge_cases: 29,
    },
    metrics: {
      verdict_accuracy: 1.0,
      answer_accuracy: 0.20,
      token_f1: 0.26,
      exact_match: 0.0,
      entitlement_error_abs: 0.0,
      document_f1: 1.0,
      calibration_ece: 0.05,
      edge_case_accuracy: 1.0,
      base_case_accuracy: 1.0,
      count: 241,
      category_breakdown: {
        eligibility: { count: 111, verdict_accuracy: 1.0, em: 0.02, f1: 0.29 },
        entitlement: { count: 53, verdict_accuracy: 1.0, em: 0.0, f1: 0.24 },
        documents: { count: 39, verdict_accuracy: null, em: 0.0, f1: 0.31 },
        appeal: { count: 38, verdict_accuracy: null, em: 0.0, f1: 0.21 },
      },
    },
    rows: [
      { id: "YB-IGNOAPS-0001", category: "eligibility",
        question: "Is a 68-year-old BPL widow eligible for IGNOAPS?",
        reference_answer: "Eligible: age >= 60 and BPL household.",
        predicted_answer: "Eligible: age >= 60 and BPL household.",
        edge_case: "", ground_verdict: "eligible", predicted_verdict: "eligible", em: 1, f1: 0.94 },
      { id: "YB-IGNDPS-0002", category: "eligibility",
        question: "Is a person with 45% disability eligible for IGNDPS?",
        reference_answer: "Eligible: severe disability (>= 40%) and age >= 18.",
        predicted_answer: "Eligible: severe disability (>= 40%) and age >= 18.",
        edge_case: "boundary disability", ground_verdict: "eligible", predicted_verdict: "eligible", em: 1, f1: 0.88 },
      { id: "YB-PMKISAN-0003", category: "eligibility",
        question: "Is an income-tax payer farmer eligible for PM-KISAN?",
        reference_answer: "Ineligible: income-tax payers and institutional landholders are excluded.",
        predicted_answer: "Ineligible: income-tax payers and institutional landholders are excluded.",
        edge_case: "exclusion", ground_verdict: "ineligible", predicted_verdict: "ineligible", em: 1, f1: 0.9 },
      { id: "YB-PDS-0004", category: "eligibility",
        question: "Can an APL household get priority rations under NFSA?",
        reference_answer: "Ineligible: priority households must hold PHH/AAY cards.",
        predicted_answer: "Ineligible: priority households must hold PHH/AAY cards.",
        edge_case: "", ground_verdict: "ineligible", predicted_verdict: "ineligible", em: 1, f1: 0.82 },
      { id: "YB-IGNOAPS-0005", category: "eligibility",
        question: "Is a 55-year-old without disability eligible for IGNOAPS?",
        reference_answer: "Ineligible: below the age-60 threshold.",
        predicted_answer: "Ineligible: below the age-60 threshold.",
        edge_case: "near-boundary age", ground_verdict: "ineligible", predicted_verdict: "ineligible", em: 1, f1: 0.86 },
      { id: "YB-PMAYG-0006", category: "eligibility",
        question: "Is a kutcha-house rural household eligible for PMAY-G?",
        reference_answer: "Eligible: houseless or kutcha house, rural, SECC-listed.",
        predicted_answer: "Eligible: houseless or kutcha house, rural, SECC-listed.",
        edge_case: "", ground_verdict: "eligible", predicted_verdict: "eligible", em: 1, f1: 0.91 },
      { id: "YB-IGNOAPS-0007", category: "entitlement",
        question: "What monthly pension does an eligible IGNOAPS beneficiary aged 75 receive?",
        reference_answer: "Rs. 300 per month (central share), enhanced for 80+.",
        predicted_answer: "Rs. 300 per month (central share), enhanced for 80+.",
        edge_case: "", ground_verdict: "eligible", predicted_verdict: "eligible", em: 1, f1: 0.72 },
      { id: "YB-IGNWPS-0008", category: "entitlement",
        question: "What monthly pension does an eligible IGNWPS widow receive?",
        reference_answer: "Rs. 300 per month (central share).",
        predicted_answer: "Rs. 300 per month (central share).",
        edge_case: "", ground_verdict: "eligible", predicted_verdict: "eligible", em: 1, f1: 0.75 },
      { id: "YB-MGNREGA-0009", category: "entitlement",
        question: "How many days of guaranteed wage employment does MGNREGA provide?",
        reference_answer: "100 days per household per financial year.",
        predicted_answer: "100 days per household per financial year.",
        edge_case: "", ground_verdict: "eligible", predicted_verdict: "eligible", em: 1, f1: 0.8 },
      { id: "YB-NSP-0010", category: "entitlement",
        question: "What is the pre-matric scholarship entitlement for a class 9 hosteller?",
        reference_answer: "Monthly maintenance allowance plus books/ad-hoc grant per guidelines.",
        predicted_answer: "Monthly maintenance allowance plus books/ad-hoc grant per guidelines.",
        edge_case: "", ground_verdict: "eligible", predicted_verdict: "eligible", em: 0, f1: 0.68 },
      { id: "YB-IGNDPS-0011", category: "documents",
        question: "Which document is mandatory to claim IGNDPS?",
        reference_answer: "Disability certificate of at least 40 percent.",
        predicted_answer: "Disability certificate of at least 40 percent.",
        edge_case: "", ground_verdict: "needs_info", predicted_verdict: "needs_info", em: 1, f1: 0.77 },
      { id: "YB-PMAYG-0012", category: "documents",
        question: "What proof is required to establish a PMAY-G applicant is houseless?",
        reference_answer: "SECC/housing deprivation proof and Aadhaar.",
        predicted_answer: "SECC/housing deprivation proof and Aadhaar.",
        edge_case: "missing doc", ground_verdict: "needs_info", predicted_verdict: "needs_info", em: 1, f1: 0.7 },
      { id: "YB-PDS-0013", category: "appeal",
        question: "How does a rejected NFSA applicant appeal?",
        reference_answer: "Approach the District Grievance Redressal Officer within 30 days.",
        predicted_answer: "Approach the District Grievance Redressal Officer within 30 days.",
        edge_case: "", ground_verdict: "ineligible", predicted_verdict: "ineligible", em: 0, f1: 0.61 },
      { id: "YB-PMJAY-0014", category: "appeal",
        question: "Where does a PM-JAY rejection get escalated?",
        reference_answer: "State Health Agency grievance cell, then Ayushman Bharat helpline.",
        predicted_answer: "State Health Agency grievance cell, then Ayushman Bharat helpline.",
        edge_case: "", ground_verdict: "ineligible", predicted_verdict: "ineligible", em: 0, f1: 0.64 },
    ],
    report: {
      overall_metrics: [
        { metric: "Items scored", value: 100 },
        { metric: "Verdict accuracy (primary)", value: 1.0 },
        { metric: "Answer accuracy (F1 >= 0.5)", value: 0.2 },
        { metric: "Token F1", value: 0.26 },
        { metric: "Exact Match", value: 0.0 },
        { metric: "Entitlement error (abs)", value: 0.0 },
        { metric: "Entitlement error (rel)", value: 0.0 },
        { metric: "Document F1", value: 1.0 },
        { metric: "Calibration ECE", value: 0.05 },
        { metric: "Edge-case accuracy", value: 1.0 },
        { metric: "Base-case accuracy", value: 1.0 },
      ],
      per_scheme_accuracy: [
        { scheme_id: "IGNOAPS-2023", items: 12, verdict_accuracy: 1.0, mean_token_f1: 0.29, mean_confidence: 0.92 },
        { scheme_id: "IGNDPS-2023", items: 11, verdict_accuracy: 1.0, mean_token_f1: 0.27, mean_confidence: 0.9 },
        { scheme_id: "IGNWPS-2023", items: 10, verdict_accuracy: 1.0, mean_token_f1: 0.28, mean_confidence: 0.91 },
        { scheme_id: "MGNREGA-2023", items: 9, verdict_accuracy: 1.0, mean_token_f1: 0.26, mean_confidence: 0.89 },
        { scheme_id: "NSP-PREMATRIC-2023", items: 11, verdict_accuracy: 1.0, mean_token_f1: 0.24, mean_confidence: 0.88 },
        { scheme_id: "PDS-NFSA-2023", items: 10, verdict_accuracy: 1.0, mean_token_f1: 0.25, mean_confidence: 0.9 },
        { scheme_id: "PMAYG-2023", items: 10, verdict_accuracy: 1.0, mean_token_f1: 0.27, mean_confidence: 0.89 },
        { scheme_id: "PMJAY-2023", items: 9, verdict_accuracy: 1.0, mean_token_f1: 0.23, mean_confidence: 0.87 },
        { scheme_id: "PMKISAN-2023", items: 10, verdict_accuracy: 1.0, mean_token_f1: 0.26, mean_confidence: 0.9 },
        { scheme_id: "PMS-SC-2023", items: 8, verdict_accuracy: 1.0, mean_token_f1: 0.28, mean_confidence: 0.91 },
      ],
      edge_vs_base: [
        { group: "edge_case", items: 54, verdict_accuracy: 1.0, mean_token_f1: 0.25 },
        { group: "base", items: 46, verdict_accuracy: 1.0, mean_token_f1: 0.27 },
      ],
      ablation_comparison: [
        { variant: "full", count: 100, verdict_accuracy: 1.0, verdict_accuracy_delta: 0.0, entitlement_error_abs: 0.0, token_f1: 0.26 },
        { variant: "no_verification", count: 100, verdict_accuracy: 0.939, verdict_accuracy_delta: -6.1, entitlement_error_abs: 0.0, token_f1: 0.25 },
        { variant: "llm_math", count: 100, verdict_accuracy: 1.0, verdict_accuracy_delta: 0.0, entitlement_error_abs: 1799.4, token_f1: 0.26 },
        { variant: "no_counterfactuals", count: 46, verdict_accuracy: 1.0, verdict_accuracy_delta: 0.0, entitlement_error_abs: 0.0, token_f1: 0.27 },
      ],
    },
    leaderboard: {
      entries: [
        { name: "YojanaBench (built-in)", note: "built-in deterministic pipeline", date: "2026-10-10",
          metrics: { verdict_accuracy: 1.0, answer_accuracy: 0.1964, token_f1: 0.2634, entitlement_error_abs: 0.0, document_f1: 1.0, calibration_ece: 0.0463 } },
        { name: "Baseline: always eligible", note: "trivial baseline", date: "2026-10-10",
          metrics: { verdict_accuracy: 0.6122, answer_accuracy: 0.0, token_f1: 0.0, entitlement_error_abs: null, document_f1: 0.0, calibration_ece: 0.0 } },
        { name: "Baseline: always ineligible", note: "trivial baseline", date: "2026-10-10",
          metrics: { verdict_accuracy: 0.3265, answer_accuracy: 0.0, token_f1: 0.0, entitlement_error_abs: null, document_f1: 0.0, calibration_ece: 0.0 } },
      ],
    },
    ablation: {
      comparison: [
        { variant: "full", label: "Full pipeline (all agents)", count: 100, verdict_accuracy: 1.0, verdict_accuracy_delta: 0.0, entitlement_error_abs: 0.0, token_f1: 0.26, calibration_ece: 0.046 },
        { variant: "no_verification", label: "Ablation: no Verification", count: 100, verdict_accuracy: 0.939, verdict_accuracy_delta: -6.1, entitlement_error_abs: 0.0, token_f1: 0.25, calibration_ece: 0.061 },
        { variant: "llm_math", label: "Ablation: LLM-only maths", count: 100, verdict_accuracy: 1.0, verdict_accuracy_delta: 0.0, entitlement_error_abs: 1799.4, token_f1: 0.26, calibration_ece: 0.052 },
        { variant: "no_counterfactuals", label: "Ablation: no counterfactuals", count: 46, verdict_accuracy: 1.0, verdict_accuracy_delta: 0.0, entitlement_error_abs: 0.0, token_f1: 0.27, calibration_ece: 0.043 },
      ],
    },
    audit: {
      case: { case_id: "CASE-0008", scheme_id: "PMAYG-2023",
              scheme_name: "Pradhan Mantri Awaas Yojana - Gramin" },
      verdict: {
        decision: "needs_info",
        human_approval_required: true,
        confidence: 0.62,
        agents_agree: true,
        explanation: "The applicant satisfies the rural and housing-deprivation clauses, but the audit cannot be completed: two mandatory documents are missing. The Verification agent disagreed with a full clearance, so the Orchestrator raised the human-approval gate and returned NEEDS_INFO.",
        computed_entitlement: 120000,
        entitlement_unit: "Rs.",
        entitlement_formula: "unit assistance = Rs. 120000 per eligible household",
        missing_documents: ["MGNREGA Job Card", "Bank account details"],
        evidence_clause_ids: ["PMAYG-EL-01", "PMAYG-EL-02", "PMAYG-DOC-01"],
      },
      evidence: [
        { doc_id: "PMAYG-EL-01", type: "eligibility", text: "PMAYG-EL-01 - Applicant must be a rural household listed under SECC deprived categories." },
        { doc_id: "PMAYG-EL-02", type: "eligibility", text: "PMAYG-EL-02 - Household must be houseless or living in a kutcha house." },
        { doc_id: "PMAYG-ENT-01", type: "entitlement", text: "PMAYG-ENT-01 - Unit assistance of Rs. 120000 payable in instalments." },
        { doc_id: "PMAYG-DOC-01", type: "documents", text: "PMAYG-DOC-01 - MGNREGA job card and bank account details are mandatory." },
      ],
      trace: [
        { agent: "IntakeAgent", detail: "Normalised 8 fields; 2 missing documents", ms: 1.4 },
        { agent: "RAGAgent", detail: "Retrieved 4 evidence clauses", ms: 2.1 },
        { agent: "EntitlementAgent", detail: "Eligibility=needs_info; entitlement=120000", ms: 0.9 },
        { agent: "VerificationAgent", detail: "cross_check=agree; missing_docs=2", ms: 1.1 },
        { agent: "Orchestrator", detail: "Decision=needs_info; confidence=0.62", ms: 0.8 },
        { agent: "AppealAgent", detail: "File the first appeal with the Block Development Officer within 30 days.", ms: 0.6 },
        { agent: "CounterfactualAgent", detail: "Provide these details to reach a decision: SECC listing.", ms: 1.3 },
        { agent: "DocumentGapAgent", detail: "gap=True; verdict_with_docs=eligible", ms: 0.7 },
        { agent: "NotificationAgent", detail: "needs_info; recipient=ramesh@example.in; actionable=True", ms: 0.5 },
      ],
      appeal: {
        applicable: true,
        next_step: "File the first appeal with the Block Development Officer within 30 days.",
        draft_letter: "To,\nThe Block Development Officer,\nPMAY-G Block Office\n\nSubject: Appeal against the NEEDS_INFO decision on application CASE-0008\n\nRespected Sir/Madam,\n\nMy application under Pradhan Mantri Awaas Yojana - Gramin was returned as NEEDS_INFO. I have since arranged the pending documents and request a re-audit. Kindly consider my case at the earliest.\n\nYours faithfully,\nApplicant",
      },
      counterfactual: {
        current_decision: "needs_info",
        feasible: true,
        suggestions: [
          { action: "provide a value for SECC listing", clause_id: "PMAYG-EL-02",
            text: "Household must be houseless or living in a kutcha house.",
            changeable: true, alone_sufficient: true, kind: "field" },
        ],
        missing_info_fields: ["secc_listed"],
        blockers: [],
        summary: "Provide these details to reach a decision: SECC listing.",
      },
      document_gap: {
        has_gap: true,
        verdict_if_docs_complete: "eligible",
        resolution: "Submit all 2 missing mandatory document(s) to become eligible.",
        documents: [
          { name: "MGNREGA Job Card", priority: 1, remaining_after: 1, alone_unblocks: false },
          { name: "Bank account details", priority: 2, remaining_after: 1, alone_unblocks: false },
        ],
      },
      notification: {
        notice_type: "needs_info",
        language: "en",
        recipient: "ramesh@example.in",
        authority_name: "Block Development Officer",
        authority_email: "bdo@example.gov.in",
        subject: "Action needed: complete your PMAY-G application (CASE-0008)",
        body_text: "Dear applicant,\n\nYour PMAY-G application CASE-0008 could not be completed. The following mandatory documents are missing:\n  - MGNREGA Job Card\n  - Bank account details\n\nPlease submit them within 30 days so the audit can be finalised. Once complete, the case is expected to become ELIGIBLE for unit assistance of Rs. 120000.\n\nRegards,\nYojanaBench (on behalf of the Block Development Officer)",
        actionable: true,
      },
    },
  };

  // Applicant form definition (kept generic so every scheme can be audited).
  const FIELDS = [
    { key: "age", label: "Age", type: "number" },
    { key: "gender", label: "Gender", type: "select", options: ["male", "female", "other"] },
    { key: "category", label: "Social category", type: "select", options: ["General", "SC", "ST", "OBC", "EWS"] },
    { key: "annual_income", label: "Annual income (Rs.)", type: "number" },
    { key: "region", label: "Region", type: "select", options: ["rural", "urban"] },
    { key: "state", label: "State", type: "text" },
    { key: "family_size", label: "Family size", type: "number" },
    { key: "card_type", label: "Ration card type", type: "select", options: ["AAY", "PHH", "APL", "None"] },
    { key: "bpl", label: "BPL household", type: "checkbox" },
    { key: "disability_percent", label: "Disability %", type: "number" },
    { key: "is_widow", label: "Widow", type: "checkbox" },
    { key: "is_farmer", label: "Farmer", type: "checkbox" },
    { key: "is_income_tax_payer", label: "Income-tax payer", type: "checkbox" },
    { key: "is_institutional_landholder", label: "Institutional landholder", type: "checkbox" },
    { key: "house_type", label: "House type", type: "select", options: ["houseless", "kutcha", "pucca"] },
    { key: "owns_pucca_house", label: "Owns pucca house", type: "checkbox" },
    { key: "secc_listed", label: "SECC listed", type: "checkbox" },
    { key: "education_level", label: "Education level", type: "select", options: ["11", "12", "UG", "PG", "Diploma", "Professional"] },
    { key: "class_level", label: "Class level", type: "number" },
    { key: "hosteller", label: "Hosteller", type: "checkbox" },
    { key: "email", label: "Email (for notices)", type: "email" },
  ];

  // Verification page reuses the applicant fields but has its own name/email
  // inputs, so the generic email field is left out there.
  const VERIFY_FIELDS = FIELDS.filter((f) => f.key !== "email");

  // ------------------------------ tiny helpers -----------------------------
  const $ = (sel) => document.querySelector(sel);

  function esc(value) {
    return String(value == null ? "" : value)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }

  async function api(path, options) {
    const resp = await fetch(path, options);
    if (!resp.ok) {
      const text = await resp.text();
      throw new Error(text || ("HTTP " + resp.status));
    }
    return resp.json();
  }

  function pct(value) {
    if (value == null) return "n/a";
    return (value * 100).toFixed(1) + "%";
  }

  // ============================== NAVIGATION ===============================
  function showPage(name) {
    document.querySelectorAll(".nav-item").forEach((b) =>
      b.classList.toggle("active", b.dataset.page === name));
    document.querySelectorAll(".page").forEach((p) =>
      p.classList.toggle("active", p.id === "page-" + name));
    const titles = {
      dashboard: ["Dashboard", "India welfare-scheme reasoning benchmark & multi-agent audit pipeline"],
      audit: ["Audit a Case", "Run the full multi-agent pipeline on one application"],
      verify: ["Document Verification", "Score uploaded documents, screen eligibility and issue a grounded government notice"],
      manual: ["Document Verification Accuracy", "Manually enter a document and get an authenticity score with a check-by-check breakdown"],
      benchmark: ["Benchmark", "Score the pipeline against human-verified ground truth"],
      ablations: ["Ablation Study", "Measure what each pipeline component contributes"],
      sandbox: ["Policy Sandbox", "What-if simulator: change a rule threshold, see the cohort-wide impact"],
      schemes: ["Scheme Corpus", "35 high-volume welfare schemes with structured rules"],
      report: ["Report", "Daily scheme report, notice and email to government"],
      data: ["Data Analysis", "Eligibility, payment trace, visualisation and sanction prediction"],
      appeal: ["Appeal Routing", "Grievance hierarchy and draft appeal generation"],
      notices: ["Notices", "Grounded citizen notices, inbox sync and the appeal register"],
      email: ["Email", "Compose and send emails, and configure the mailbox"],
    };
    $("#page-title").textContent = titles[name][0];
    $("#page-subtitle").textContent = titles[name][1];
    if (name === "data") drawDataCharts(reportValues());
  }

  // ============================== DASHBOARD ================================
  function renderStats() {
    const s = state.stats;
    if (!s) return;
    const cards = [
      [s.schemes, "Schemes in corpus"],
      [s.guideline_documents, "Guideline documents"],
      [s.clauses, "Indexed clauses / chunks"],
      [s.estimated_pages + "+", "Estimated PDF pages"],
      [s.qa_pairs, "Human-verified QA pairs"],
      [s.qa_edge_cases, "Counterfactual / edge cases"],
    ];
    $("#stat-grid").innerHTML = cards.map(([num, lbl]) =>
      `<div class="stat"><div class="num">${esc(num)}</div><div class="lbl">${esc(lbl)}</div></div>`
    ).join("");
  }

  function renderPipeline() {
    $("#pipeline-flow").innerHTML = AGENTS.map((a, i) =>
      `<span class="chip"><span class="dot"></span>${esc(a)} <span class="idx">${i + 1}/8</span></span>`
    ).join("");
  }

  function metricCard(label, value, cls) {
    return `<div class="metric"><div class="m-val ${cls || ""}">${esc(value)}</div>
      <div class="m-lbl">${esc(label)}</div></div>`;
  }

  function renderMetrics(container, m) {
    container.innerHTML = [
      metricCard("Verdict accuracy", pct(m.verdict_accuracy), "good"),
      metricCard("Answer accuracy", pct(m.answer_accuracy)),
      metricCard("Token F1", m.token_f1.toFixed(3)),
      metricCard("Exact match", m.exact_match.toFixed(3)),
      metricCard("Entitlement error", m.entitlement_error_abs == null ? "n/a" : m.entitlement_error_abs),
      metricCard("Document F1", pct(m.document_f1)),
      metricCard("Calibration (ECE)", m.calibration_ece.toFixed(3)),
      metricCard("Edge-case accuracy", pct(m.edge_case_accuracy)),
      metricCard("Base-case accuracy", pct(m.base_case_accuracy)),
      metricCard("Items scored", m.count),
    ].join("");
  }

  function renderCategoryChart(container, breakdown) {
    const entries = Object.entries(breakdown);
    container.innerHTML = entries.map(([cat, v]) => {
      const value = v.verdict_accuracy != null ? v.verdict_accuracy : v.f1;
      const w = Math.max(2, Math.round(value * 100));
      return `<div class="bar-row">
        <div class="bar-label">${esc(cat)} (${v.count})</div>
        <div class="bar-track"><div class="bar-fill" style="width:${w}%"></div></div>
        <div class="bar-val">${pct(value)}</div>
      </div>`;
    }).join("");
  }

  // Fill every dashboard page with sample data so the whole app looks complete
  // while it is being demonstrated. Any "Run / Generate / Load" button replaces
  // the preview with live backend results.
  function renderDummyStats() {
    const s = DUMMY.stats;
    const cards = [
      [s.schemes, "Schemes in corpus"],
      [s.guideline_documents, "Guideline documents"],
      [s.clauses, "Indexed clauses / chunks"],
      [s.estimated_pages + "+", "Estimated PDF pages"],
      [s.qa_pairs, "Human-verified QA pairs"],
      [s.qa_edge_cases, "Counterfactual / edge cases"],
    ];
    $("#stat-grid").innerHTML = cards.map(([num, lbl]) =>
      `<div class="stat"><div class="num">${esc(num)}</div><div class="lbl">${esc(lbl)}</div></div>`
    ).join("");
  }

  function renderDummyDashboard() {
    renderDummyStats();

    renderMetrics($("#quick-metrics"), DUMMY.metrics);
    renderCategoryChart($("#category-chart"), DUMMY.metrics.category_breakdown);
    $("#metrics-run-note").textContent = `Sample preview · ${DUMMY.metrics.count} items`;

    $("#report-body").innerHTML = renderReport(DUMMY.report);
    $("#leaderboard-body").innerHTML = renderLeaderboard(DUMMY.leaderboard.entries);

    renderMetrics($("#bench-metrics"), DUMMY.metrics);
    renderCategoryChart($("#bench-category-chart"), DUMMY.metrics.category_breakdown);
    renderBenchRows(DUMMY.rows);
    $("#bench-count").textContent = DUMMY.rows.length + " items shown";

    renderAblation(DUMMY.ablation);

    renderVerdict(DUMMY.audit);
  }

  async function runQuickBenchmark() {
    const btn = $("#btn-quick-benchmark");
    btn.disabled = true; btn.textContent = "Running…";
    try {
      const data = await api("/api/benchmark/run", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({}),
      });
      renderMetrics($("#quick-metrics"), data.metrics);
      renderCategoryChart($("#category-chart"), data.metrics.category_breakdown);
      $("#metrics-run-note").textContent =
        `Scored ${data.metrics.count} items` + (data.llm_used ? " · LLM assisted" : " · deterministic agents");
      state.lastBenchmark = data;
    } catch (err) {
      $("#metrics-run-note").textContent = "Error: " + err.message;
    } finally {
      btn.disabled = false; btn.textContent = "Run full benchmark";
    }
  }

  // ============================== ACCURACY REPORT ==========================
  async function generateReport() {
    const btn = $("#btn-accuracy-report");
    const box = $("#report-body");
    btn.disabled = true; btn.textContent = "Generating…";
    box.innerHTML = `<div class="muted center">Scoring benchmark and building tables…</div>`;
    try {
      const data = await api("/api/report");
      box.innerHTML = renderReport(data);
    } catch (err) {
      box.innerHTML = `<div class="muted center">Error: ${esc(err.message)}</div>`;
    } finally {
      btn.disabled = false; btn.textContent = "Generate report";
    }
  }

  function reportTable(title, cols, rows) {
    const head = cols.map((c) => `<th>${esc(c.label)}</th>`).join("");
    const body = rows.map((r) =>
      `<tr>${cols.map((c) => `<td>${c.render ? c.render(r[c.key], r) : esc(r[c.key])}</td>`).join("")}</tr>`
    ).join("");
    return `<div class="report-block">
      <div class="report-title">${esc(title)}</div>
      <div class="table-wrap"><table class="results-table">
        <thead><tr>${head}</tr></thead><tbody>${body}</tbody>
      </table></div>
    </div>`;
  }

  const num = (v, d) => (v == null ? "n/a" : Number(v).toFixed(d == null ? 4 : d));

  function renderReport(data) {
    const overall = reportTable("Overall metrics", [
      { key: "metric", label: "Metric" },
      { key: "value", label: "Value", render: (v) => (typeof v === "number" ? num(v) : esc(v)) },
    ], data.overall_metrics);

    const perScheme = reportTable("Per-scheme accuracy", [
      { key: "scheme_id", label: "Scheme" },
      { key: "items", label: "Items" },
      { key: "verdict_accuracy", label: "Verdict acc.", render: (v) => pct(v) },
      { key: "mean_token_f1", label: "Mean token F1", render: (v) => num(v, 3) },
      { key: "mean_confidence", label: "Mean conf.", render: (v) => num(v, 3) },
    ], data.per_scheme_accuracy);

    const edge = reportTable("Edge-case vs base-case", [
      { key: "group", label: "Group" },
      { key: "items", label: "Items" },
      { key: "verdict_accuracy", label: "Verdict acc.", render: (v) => pct(v) },
      { key: "mean_token_f1", label: "Mean token F1", render: (v) => num(v, 3) },
    ], data.edge_vs_base);

    const ablation = reportTable("Ablation study", [
      { key: "variant", label: "Variant" },
      { key: "count", label: "Items" },
      { key: "verdict_accuracy", label: "Verdict acc.", render: (v) => pct(v) },
      { key: "verdict_accuracy_delta", label: "Δ vs full", render: (v) => deltaLabel(v) },
      { key: "entitlement_error_abs", label: "Ent. error", render: (v) => num(v, 2) },
      { key: "token_f1", label: "Token F1", render: (v) => num(v, 3) },
    ], data.ablation_comparison);

    return overall + perScheme + edge + ablation;
  }

  // ============================== LEADERBOARD ==============================
  async function loadLeaderboard() {
    const btn = $("#btn-leaderboard");
    const box = $("#leaderboard-body");
    btn.disabled = true; btn.textContent = "Loading…";
    box.innerHTML = `<div class="muted center">Fetching rankings…</div>`;
    try {
      const data = await api("/api/leaderboard");
      box.innerHTML = renderLeaderboard(data.entries || []);
    } catch (err) {
      box.innerHTML = `<div class="muted center">Error: ${esc(err.message)}</div>`;
    } finally {
      btn.disabled = false; btn.textContent = "Load leaderboard";
    }
  }

  function renderLeaderboard(entries) {
    if (!entries.length) return `<div class="muted center">No entries yet.</div>`;
    const rows = entries.map((e, i) => Object.assign({ rank: i + 1 }, e, e.metrics));
    return reportTable("YojanaBench leaderboard", [
      { key: "rank", label: "#", render: (v) => `<strong>${v}</strong>` },
      { key: "name", label: "Model" },
      { key: "verdict_accuracy", label: "Verdict acc.", render: (v) => pct(v) },
      { key: "answer_accuracy", label: "Answer acc.", render: (v) => pct(v) },
      { key: "token_f1", label: "Token F1", render: (v) => num(v, 3) },
      { key: "entitlement_error_abs", label: "Ent. error", render: (v) => num(v, 2) },
      { key: "document_f1", label: "Doc F1", render: (v) => num(v, 3) },
      { key: "calibration_ece", label: "ECE", render: (v) => num(v, 3) },
      { key: "note", label: "Note" },
    ], rows);
  }

  // ============================== AUDIT ====================================
  function renderFieldSet(target, fields, prefix) {
    const seen = new Set();
    const html = fields.filter((f) => {
      if (seen.has(f.key)) return false;
      seen.add(f.key); return true;
    }).map((f) => {
      const id = prefix + f.key;
      if (f.type === "select") {
        return `<label class="field"><span>${esc(f.label)}</span>
          <select id="${id}"><option value=""></option>
          ${f.options.map((o) => `<option value="${esc(o)}">${esc(o)}</option>`).join("")}
          </select></label>`;
      }
      if (f.type === "checkbox") {
        return `<label class="field"><span>${esc(f.label)}</span>
          <input type="checkbox" id="${id}" /></label>`;
      }
      return `<label class="field"><span>${esc(f.label)}</span>
        <input type="${f.type}" id="${id}" /></label>`;
    }).join("");
    target.innerHTML = html;
  }

  function collectFieldSet(prefix, fields) {
    const applicant = {};
    const seen = new Set();
    fields.forEach((f) => {
      if (seen.has(f.key)) return; seen.add(f.key);
      const el = $("#" + prefix + f.key);
      if (!el) return;
      if (el.type === "checkbox") applicant[f.key] = el.checked;
      else if (el.value !== "") applicant[f.key] = el.value;
    });
    return applicant;
  }

  function renderApplicantFields() {
    renderFieldSet($("#applicant-fields"), FIELDS, "f-");
  }

  function setField(key, value) {
    const el = $("#f-" + key);
    if (!el) return;
    if (el.type === "checkbox") el.checked = value === true || value === "true";
    else if (value != null) el.value = value;
  }

  function clearFields() {
    const seen = new Set();
    FIELDS.forEach((f) => {
      if (seen.has(f.key)) return; seen.add(f.key);
      const el = $("#f-" + f.key);
      if (!el) return;
      if (el.type === "checkbox") el.checked = false; else el.value = "";
    });
  }

  function collectApplicant() {
    return collectFieldSet("f-", FIELDS);
  }

  function renderDocChecklist(scheme) {
    const box = $("#doc-checklist");
    if (!scheme) { box.innerHTML = `<span class="muted">Select a scheme first</span>`; return; }
    box.innerHTML = scheme.required_documents.map((d) =>
      `<label><input type="checkbox" class="doc-check" value="${esc(d.name)}" checked />
        ${esc(d.name)} ${d.mandatory ? "" : "<span class='muted'>(optional)</span>"}</label>`
    ).join("");
  }

  function collectSubmittedDocs() {
    return Array.from(document.querySelectorAll(".doc-check"))
      .filter((c) => c.checked).map((c) => c.value);
  }

  function setSubmittedDocs(list) {
    const norm = (list || []).map((s) => s.toLowerCase());
    document.querySelectorAll(".doc-check").forEach((c) => {
      c.checked = norm.includes(c.value.toLowerCase());
    });
  }

  async function loadSampleCases() {
    const data = await api("/api/cases");
    state.cases = data.cases;
    $("#sample-case").innerHTML = `<option value="">— choose a demo case —</option>` +
      state.cases.map((c, i) => `<option value="${i}">${esc(c.case_id)} · ${esc(c.label)}</option>`).join("");
  }

  function applySampleCase(index) {
    const c = state.cases[index];
    if (!c) return;
    $("#audit-scheme").value = c.scheme_id;
    onSchemeChange();
    clearFields();
    Object.entries(c.applicant).forEach(([k, v]) => setField(k, v));
    setSubmittedDocs(c.submitted_documents);
  }

  function onSchemeChange() {
    const sid = $("#audit-scheme").value;
    renderDocChecklist(state.fullSchemes[sid]);
  }

  async function runAudit() {
    const schemeId = $("#audit-scheme").value;
    if (!schemeId) { alert("Please choose a scheme."); return; }
    const btn = $("#btn-audit");
    btn.disabled = true; btn.textContent = "Auditing…";
    try {
      const payload = {
        scheme_id: schemeId,
        applicant: collectApplicant(),
        submitted_documents: collectSubmittedDocs(),
        use_llm: $("#audit-use-llm").checked,
      };
      const result = await api("/api/audit", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      state.lastAuditPayload = payload;
      renderVerdict(result);
    } catch (err) {
      $("#audit-result").innerHTML = `<div class="empty-state"><div class="empty-icon">!</div>
        <p>Audit failed: ${esc(err.message)}</p></div>`;
    } finally {
      btn.disabled = false; btn.textContent = "Run audit";
    }
  }

  function confClass(c) { return c >= 0.75 ? "" : (c >= 0.55 ? "low" : "vlow"); }

  function renderVerdict(result) {
    const v = result.verdict;
    const scheme = state.fullSchemes[result.case.scheme_id] || {};
    const decision = v.decision;

    let html = `<div class="verdict-head">
      <div><div class="verdict-title">${esc(scheme.name || result.case.scheme_name)}</div>
      <span class="muted">${esc(result.case.scheme_id)} · case ${esc(result.case.case_id)}</span></div>
      <span class="badge badge-${esc(decision)}">${esc(decision.replace("_", " "))}</span>
    </div>`;

    if (v.human_approval_required) {
      html += `<div class="flag red" style="margin-top:10px">⚠ Human-approval gate: this verdict requires officer review before action.</div>`;
    }

    // Confidence
    html += `<div class="conf-wrap">
      <div class="conf-row"><span>Confidence</span><span>${(v.confidence * 100).toFixed(0)}%
        · agents ${v.agents_agree ? "agree" : "disagree"}</span></div>
      <div class="conf-track"><div class="conf-fill ${confClass(v.confidence)}" style="width:${v.confidence * 100}%"></div></div>
    </div>`;

    // Explanation
    html += `<div class="section-label">Explanation</div>
      <p style="font-size:13px;line-height:1.65;white-space:pre-wrap">${esc(v.explanation)}</p>`;

    // Entitlement
    if (v.computed_entitlement != null) {
      html += `<div class="section-label">Computed entitlement</div>
        <div class="ent-box"><div class="ent-val">${esc(v.computed_entitlement)} ${esc(v.entitlement_unit || "")}</div>
        <div class="ent-formula">${esc(v.entitlement_formula || "")}</div></div>`;
    }

    // Missing documents
    if (v.missing_documents && v.missing_documents.length) {
      html += `<div class="section-label">Missing documents (${v.missing_documents.length})</div>
        <div class="flags">${v.missing_documents.map((d) => `<div class="flag red">${esc(d)}</div>`).join("")}</div>`;
    }

    // Fake / tampered-document alerts
    const integ = (result.verification && result.verification.integrity_flags) || [];
    if (integ.length) {
      html += `<div class="section-label">Document-integrity alerts (${integ.length})</div>
        <div class="flags">${integ.map((f) =>
          `<div class="flag ${f.severity === "high" ? "red" : ""}">
            <b>${esc(f.severity.toUpperCase())}</b> — ${esc(f.detail)}</div>`).join("")}</div>`;
    }

    // Evidence
    html += `<div class="section-label">Evidence citations (${result.evidence.length})</div>
      <ul class="evidence-list">${result.evidence.map((e) =>
        `<li><span class="cid">${esc(e.doc_id)}</span>${esc(e.text)}
          <span class="ctype">${esc(e.type)}</span></li>`).join("")}</ul>`;

    // Agent trace
    html += `<div class="section-label">Agent trace</div><ul class="trace">
      ${result.trace.map((t) => `<li><span class="t-dot"></span>
        <div><div class="t-agent">${esc(t.agent)}</div><div class="muted">${esc(t.detail)}</div></div>
        <span class="t-ms">${t.ms} ms</span></li>`).join("")}</ul>`;

    // Appeal
    if (result.appeal && result.appeal.applicable) {
      html += `<div class="section-label">Appeal routing</div>
        <div class="appeal-box"><h5>Appeal required</h5>
        <div class="next">${esc(result.appeal.next_step)}</div>
        <pre class="letter">${esc(result.appeal.draft_letter)}</pre></div>`;
    }

    // Counterfactual advisor — "how to qualify"
    const cf = result.counterfactual;
    if (cf && cf.current_decision !== "eligible") {
      html += `<div class="section-label">Counterfactual advisor — how to qualify</div>`;
      const blocked = !cf.feasible && cf.blockers && cf.blockers.length;
      html += `<div class="flag ${blocked ? "red" : "green"}">${esc(cf.summary)}</div>`;
      const sugg = (cf.suggestions || []).filter((s) => s.kind !== "missing_info");
      if (sugg.length) {
        html += `<ul class="cf-list">` + sugg.map((s) =>
          `<li class="${s.changeable ? "" : "cf-blocked"}">
            <span class="cf-act">${esc(s.action)}</span>
            ${s.alone_sufficient ? '<span class="cf-badge ok">sufficient alone</span>' : ""}
            ${s.changeable ? "" : '<span class="cf-badge no">cannot change</span>'}
            <div class="muted">[${esc(s.clause_id)}] ${esc(s.text)}</div>
          </li>`).join("") + `</ul>`;
      }
      if ((cf.missing_info_fields || []).length) {
        html += `<div class="muted" style="margin-top:8px">Missing information:
          ${cf.missing_info_fields.map(esc).join(", ")}</div>`;
      }
    }

    // Document-gap analysis
    const dg = result.document_gap;
    if (dg && dg.has_gap) {
      const cls = dg.verdict_if_docs_complete === "eligible" ? "green" : "amber";
      html += `<div class="section-label">Document-gap analysis</div>
        <div class="flag ${cls}">${esc(dg.resolution)}</div>`;
      if (dg.documents && dg.documents.length) {
        html += `<ul class="cf-list">` + dg.documents.map((d) =>
          `<li><span class="cf-act">${esc(d.name)}</span>
            ${d.alone_unblocks
              ? '<span class="cf-badge ok">final gap</span>'
              : `<span class="cf-badge">${d.remaining_after} still missing</span>`}
          </li>`).join("") + `</ul>`;
      }
    }

    // Citizen notice (email automation layer)
    const n = result.notification;
    if (n) {
      const badgeCls = { eligible: "badge-eligible", ineligible: "badge-ineligible",
                         needs_info: "badge-needs_info" }[n.notice_type] || "badge-needs_info";
      const hasTo = !!(n.recipient && n.recipient.indexOf("@") !== -1);
      html += `<div class="section-label">Citizen notice — email automation</div>
        <div class="notice-box">
          <div class="notice-head">
            <span class="badge ${badgeCls}">${esc(String(n.notice_type).replace("_", " "))}</span>
            <span class="muted">${esc(n.language || "en")} · to: ${esc(n.recipient || "no email on file")}
              ${n.actionable ? " · actionable" : ""}</span>
          </div>
          <div class="notice-subject">${esc(n.subject)}</div>
          <pre class="letter">${esc(n.body_text)}</pre>
          <div class="notice-actions">
            <label class="switch"><input type="checkbox" id="notify-auth" ${n.authority_email ? "" : "disabled"} />
              cc authority${n.authority_name ? " (" + esc(n.authority_name) + ")" : ""}</label>
            <button class="btn btn-primary" id="btn-send-notice" ${hasTo ? "" : "disabled"}>Send notice</button>
          </div>
          <div id="notice-status" class="muted"></div>
        </div>`;
    }

    $("#audit-result").innerHTML = html;
    const sendBtn = $("#btn-send-notice");
    if (sendBtn) sendBtn.addEventListener("click", sendNotice);
  }

  async function sendNotice() {
    if (!state.lastAuditPayload) return;
    const btn = $("#btn-send-notice");
    const status = $("#notice-status");
    if (!btn || !status) return;
    btn.disabled = true; btn.textContent = "Sending…";
    try {
      const payload = Object.assign({}, state.lastAuditPayload, {
        send: true,
        notify_authority: $("#notify-auth") ? $("#notify-auth").checked : false,
      });
      const data = await api("/api/notify", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const d = data.delivery || {};
      if (d.sent) status.textContent = "Sent to " + d.to + ".";
      else if (d.outbox_path && d.error) status.textContent =
        "Live send failed (" + d.error + "). Saved to " + d.outbox_path + ".";
      else if (d.outbox_path) status.textContent =
        "Outbox (dry-run): written to " + d.outbox_path + " — set YOJANA_SMTP_* to deliver live.";
      else status.textContent = "Not sent: " + (d.error || "unknown error");
    } catch (err) {
      status.textContent = "Send failed: " + err.message;
    } finally {
      btn.disabled = false; btn.textContent = "Send notice";
    }
  }

  // ============================== NOTICES / EMAIL ==========================
  async function updateNotifyStatus() {
    try {
      const d = await api("/api/notifications/status");
      const pill = $("#notify-layer-status");
      if (!pill) return;
      const live = d.smtp === "configured";
      pill.textContent = live ? "SMTP live" : "Outbox (dry-run)";
      pill.className = "pill " + (live ? "pill-ok" : "pill-muted");
    } catch (_) { /* ignore */ }
  }

  async function updateMessageStatus() {
    try {
      const d = await api("/api/messages/status");
      const pill = $("#message-layer-status");
      if (!pill) return;
      const live = d.mode === "live";
      pill.textContent = live ? "SMS live" : "SMS outbox (dry-run)";
      pill.className = "pill " + (live ? "pill-ok" : "pill-muted");
    } catch (_) { /* ignore */ }
  }

  function onNoticeChannelChange() {
    const channel = ($("#notice-channel") || {}).value || "email";
    const emailField = $("#notice-email-field");
    const phoneField = $("#notice-phone-field");
    if (emailField) emailField.style.display = channel === "sms" ? "none" : "";
    if (phoneField) phoneField.style.display = channel === "sms" ? "" : "none";
  }

  async function sendCaseNotice() {
    const btn = $("#btn-notice-send");
    const status = $("#notice-send-status");
    if (!btn || !status) return;
    const schemeId = ($("#notice-scheme") || {}).value;
    const channel = ($("#notice-channel") || {}).value || "email";
    const name = ($("#notice-name") || {}).value.trim();
    const email = ($("#notice-email") || {}).value.trim();
    const phone = ($("#notice-phone") || {}).value.trim();
    if (!schemeId) { status.textContent = "Pick a scheme first."; return; }
    if (channel === "sms" && !phone) { status.textContent = "Enter a mobile number."; return; }
    if (channel === "email" && !email) { status.textContent = "Enter an email address."; return; }
    btn.disabled = true; btn.textContent = "Sending…";
    status.textContent = "";
    try {
      const applicant = { email: email, phone: phone };
      if (name) applicant.full_name = name;
      const data = await api("/api/notify", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          scheme_id: schemeId, applicant: applicant, submitted_documents: [],
          send: true, channel: channel, to: email, phone: phone, case_id: null,
          notify_authority: $("#notice-notify-auth") ? $("#notice-notify-auth").checked : false,
        }),
      });
      const d = data.delivery || {};
      const to = channel === "sms" ? phone : email;
      if (d.sent) status.textContent = "Sent to " + to + " via " + channel + ".";
      else if (d.outbox_path && d.error) status.textContent =
        "Live send failed (" + d.error + "). Saved to " + d.outbox_path + ".";
      else if (d.outbox_path) status.textContent =
        channel + " outbox (dry-run): " + d.outbox_path;
      else status.textContent = "Not sent: " + (d.error || "unknown error");
    } catch (err) {
      status.textContent = "Send failed: " + err.message;
    } finally {
      btn.disabled = false; btn.textContent = "Send notice";
    }
  }

  async function loadAppealRegister() {
    const body = $("#appeal-rows");
    if (!body) return;
    try {
      const d = await api("/api/appeals");
      const rows = d.appeals || [];
      body.innerHTML = rows.length ? rows.map((a) => `<tr>
        <td><strong>${esc(a.case_id)}</strong></td>
        <td>${esc(a.attempt)}</td>
        <td>L${esc(a.level)}</td>
        <td class="pred-tag pred-${esc(a.decision)}">${esc(a.decision)}</td>
        <td>${esc(String(a.date || "").replace("T", " "))}</td>
      </tr>`).join("") : `<tr><td colspan="5" class="muted center">No appeals recorded yet.</td></tr>`;
    } catch (err) {
      body.innerHTML = `<tr><td colspan="5" class="muted center">Error: ${esc(err.message)}</td></tr>`;
    }
  }

  async function loadEmailSettings() {
    try {
      const d = await api("/api/email/settings");
      const s = d.settings || {};
      $("#set-smtp-host").value = s.SMTP_HOST || "";
      $("#set-smtp-port").value = s.SMTP_PORT == null ? "" : s.SMTP_PORT;
      $("#set-smtp-user").value = s.SMTP_USER || "";
      $("#set-smtp-pass").value = s.SMTP_PASSWORD || "";
      $("#set-smtp-name").value = s.SMTP_FROM_NAME || "";
      $("#set-authority").value = s.AUTHORITY_EMAIL_DEFAULT || "";
      $("#set-smtp-ssl").checked = !!s.SMTP_USE_SSL;
      $("#set-imap-host").value = s.IMAP_HOST || "";
      $("#set-imap-port").value = s.IMAP_PORT == null ? "" : s.IMAP_PORT;
      $("#set-imap-user").value = s.IMAP_USER || "";
      $("#set-imap-pass").value = s.IMAP_PASSWORD || "";
    } catch (_) { /* ignore */ }
  }

  function collectEmailSettings() {
    const num = (sel) => { const v = $(sel).value.trim(); return v === "" ? null : Number(v); };
    return {
      SMTP_HOST: $("#set-smtp-host").value.trim(),
      SMTP_PORT: num("#set-smtp-port"),
      SMTP_USER: $("#set-smtp-user").value.trim(),
      SMTP_PASSWORD: $("#set-smtp-pass").value,
      SMTP_FROM_NAME: $("#set-smtp-name").value.trim(),
      SMTP_USE_SSL: $("#set-smtp-ssl").checked,
      AUTHORITY_EMAIL_DEFAULT: $("#set-authority").value.trim(),
      IMAP_HOST: $("#set-imap-host").value.trim(),
      IMAP_PORT: num("#set-imap-port"),
      IMAP_USER: $("#set-imap-user").value.trim(),
      IMAP_PASSWORD: $("#set-imap-pass").value,
    };
  }

  async function saveEmailSettings() {
    const btn = $("#btn-email-save");
    const note = $("#email-test-note");
    btn.disabled = true; btn.textContent = "Saving…";
    try {
      const d = await api("/api/email/settings", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify(collectEmailSettings()),
      });
      const s = d.settings || {};
      $("#set-smtp-pass").value = s.SMTP_PASSWORD || "";
      $("#set-imap-pass").value = s.IMAP_PASSWORD || "";
      updateNotifyStatus();
      note.textContent = "Settings saved. Click “Test connection” to verify.";
    } catch (err) {
      note.textContent = "Save failed: " + err.message;
    } finally {
      btn.disabled = false; btn.textContent = "Save settings";
    }
  }

  async function testEmailConnection() {
    const btn = $("#btn-email-test");
    const pill = $("#email-test-status");
    const note = $("#email-test-note");
    btn.disabled = true; btn.textContent = "Testing…";
    try {
      const r = await api("/api/email/test", { method: "POST" });
      if (r.ok) {
        pill.textContent = "SMTP OK"; pill.className = "pill pill-ok";
        note.textContent = r.message || "Authenticated.";
      } else if (r.mode === "outbox") {
        pill.textContent = "outbox (dry-run)"; pill.className = "pill pill-muted";
        note.textContent = r.error || "";
      } else {
        pill.textContent = "failed"; pill.className = "pill pill-off";
        note.textContent = "Login failed: " + (r.error || "unknown error");
      }
    } catch (err) {
      pill.textContent = "failed"; pill.className = "pill pill-off";
      note.textContent = "Test failed: " + err.message;
    } finally {
      btn.disabled = false; btn.textContent = "Test connection";
    }
  }

  async function draftManualEmail() {
    const btn = $("#btn-mail-draft");
    const status = $("#mail-status");
    btn.disabled = true; btn.textContent = "Drafting…";
    try {
      const data = await api("/api/email/draft", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          instruction: $("#mail-instruction").value,
          recipient_name: $("#mail-name").value,
          scheme_id: $("#mail-scheme").value || null,
          tone: $("#mail-tone").value,
          language: $("#mail-lang").value,
        }),
      });
      if (!data.subject && !data.body_text) {
        status.textContent = "Write an instruction first, then generate.";
      } else {
        $("#mail-subject").value = data.subject || "";
        $("#mail-body").value = data.body_text || "";
        status.textContent = data.generated
          ? "Drafted by AI (" + (data.model || "local model") + "). Review, then send."
          : "AI offline — used a clean template. Review, then send.";
      }
    } catch (err) {
      status.textContent = "Draft failed: " + err.message;
    } finally {
      btn.disabled = false; btn.textContent = "Generate with AI";
    }
  }

  async function sendManualEmail() {
    const btn = $("#btn-mail-send");
    const status = $("#mail-status");
    const to = $("#mail-to").value.trim();
    if (!to) { status.textContent = "Enter a recipient email first."; return; }
    btn.disabled = true; btn.textContent = "Sending…";
    try {
      const data = await api("/api/email/send", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          to: to,
          subject: $("#mail-subject").value,
          body_text: $("#mail-body").value,
          scheme_id: $("#mail-scheme").value || null,
          notify_authority: $("#mail-notify-auth").checked,
        }),
      });
      const d = data.delivery || {};
      if (d.sent) status.textContent = "Sent to " + d.to + ".";
      else if (d.outbox_path && d.error) status.textContent =
        "Live send failed (" + d.error + "). Saved to " + d.outbox_path + ".";
      else if (d.outbox_path) status.textContent =
        "Outbox (dry-run): written to " + d.outbox_path + " — set YOJANA_SMTP_* to deliver live.";
      else status.textContent = "Not sent: " + (d.error || "unknown error");
    } catch (err) {
      status.textContent = "Send failed: " + err.message;
    } finally {
      btn.disabled = false; btn.textContent = "Send email";
    }
  }

  async function syncReplies() {
    const btn = $("#btn-sync-replies");
    const box = $("#replies-body");
    if (!btn || !box) return;
    btn.disabled = true; btn.textContent = "Syncing…";
    try {
      const d = await api("/api/replies/sync", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ since_hours: 72, auto_send: false }),
      });
      if (!d.replies_found) {
        box.innerHTML = `<div class="flag">No inbox replies found in the last 72h.
          (IMAP disabled — configure YOJANA_IMAP_* to read a real mailbox.)</div>`;
      } else {
        box.innerHTML = d.processed.map((p) => {
          const matched = (p.matched_documents || []).length;
          return `<div class="flag ${matched ? "green" : ""}">
            <b>${esc(p.case_id || p.from)}</b> — ${matched} document(s) matched
            ${p.new_verdict ? " · new verdict: <b>" + esc(p.new_verdict) + "</b>" : ""}
            ${p.error ? " · " + esc(p.error) : ""}</div>`;
        }).join("");
      }
    } catch (err) {
      box.innerHTML = `<div class="flag red">Sync failed: ${esc(err.message)}</div>`;
    } finally {
      btn.disabled = false; btn.textContent = "Sync inbox replies";
    }
  }

  // ============================== BENCHMARK ================================
  async function runBenchmarkPage() {
    const btn = $("#btn-run-benchmark");
    btn.disabled = true; btn.textContent = "Running…";
    try {
      const payload = {
        scheme_id: $("#bench-scheme").value || null,
        category: $("#bench-category").value || null,
        use_llm: false,
      };
      const data = await api("/api/benchmark/run", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      renderMetrics($("#bench-metrics"), data.metrics);
      renderCategoryChart($("#bench-category-chart"), data.metrics.category_breakdown);
      renderBenchRows(data.rows);
      $("#bench-count").textContent = data.rows.length + " items scored";
    } catch (err) {
      $("#bench-count").textContent = "Error: " + err.message;
    } finally {
      btn.disabled = false; btn.textContent = "Run benchmark";
    }
  }

  function renderBenchRows(rows) {
    $("#bench-rows").innerHTML = rows.map((r) => {
      const pv = r.predicted_verdict || "—";
      return `<tr>
        <td><strong>${esc(r.id)}</strong></td>
        <td>${esc(r.category)}</td>
        <td class="qa">
          <div>${esc(r.question)}</div>
          <div class="muted" style="margin-top:5px"><b>ref:</b> ${esc(r.reference_answer)}</div>
          <div class="muted" style="margin-top:3px"><b>pred:</b> ${esc(r.predicted_answer)}</div>
          ${r.edge_case ? `<div class="muted" style="margin-top:3px">edge: ${esc(r.edge_case)}</div>` : ""}
        </td>
        <td class="pred-tag pred-${esc(r.ground_verdict)}">${esc(r.ground_verdict || "—")}</td>
        <td class="pred-tag pred-${esc(pv)}">${esc(pv)}</td>
        <td>${r.em}</td>
        <td>${r.f1.toFixed(2)}</td>
      </tr>`;
    }).join("") || `<tr><td colspan="7" class="muted center">No items match the filters.</td></tr>`;
  }

  // ============================== ABLATIONS ================================
  async function runAblation() {
    const btn = $("#btn-run-ablation");
    btn.disabled = true; btn.textContent = "Running…";
    try {
      const data = await api("/api/ablation/run", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ use_llm: false }),
      });
      renderAblation(data);
    } catch (err) {
      $("#ablation-rows").innerHTML =
        `<tr><td colspan="7" class="muted center">Error: ${esc(err.message)}</td></tr>`;
    } finally {
      btn.disabled = false; btn.textContent = "Run ablation study";
    }
  }

  function deltaLabel(pp) {
    if (pp == null) return "—";
    const sign = pp > 0 ? "+" : "";
    const cls = pp < 0 ? "pred-ineligible" : (pp > 0 ? "pred-eligible" : "muted");
    return `<span class="${cls}">${sign}${pp.toFixed(1)} pp</span>`;
  }

  function renderAblation(data) {
    $("#ablation-rows").innerHTML = data.comparison.map((r) =>
      `<tr>
        <td><strong>${esc(r.label)}</strong></td>
        <td>${r.count}</td>
        <td>${pct(r.verdict_accuracy)}</td>
        <td>${deltaLabel(r.verdict_accuracy_delta)}</td>
        <td>${r.entitlement_error_abs == null ? "n/a" : r.entitlement_error_abs}</td>
        <td>${r.token_f1.toFixed(3)}</td>
        <td>${r.calibration_ece.toFixed(3)}</td>
      </tr>`).join("");

    // Bar chart of verdict accuracy per variant
    $("#ablation-chart").innerHTML = data.comparison.map((r) => {
      const val = r.verdict_accuracy || 0;
      const w = Math.max(2, Math.round(val * 100));
      const accent = r.variant === "full" ? "" : "accent";
      return `<div class="bar-row">
        <div class="bar-label">${esc(r.variant)}</div>
        <div class="bar-track"><div class="bar-fill ${accent}" style="width:${w}%"></div></div>
        <div class="bar-val">${pct(val)}</div>
      </div>`;
    }).join("");
  }

  // ============================== POLICY SANDBOX ===========================
  async function loadSandboxFields() {
    const sid = $("#sandbox-scheme").value;
    const fieldSel = $("#sandbox-field");
    const docSel = $("#sandbox-document");
    const rulesBox = $("#sandbox-rules");
    if (!sid) {
      fieldSel.innerHTML = `<option value="">Choose a scheme first…</option>`;
      if (fieldSel === null) { /* noop */ }
      return;
    }
    renderSandboxDocuments(sid);
    try {
      const data = await api("/api/sandbox/fields?scheme_id=" + encodeURIComponent(sid));
      if (!data.fields.length) {
        fieldSel.innerHTML = `<option value="">No patchable rules</option>`;
        $("#sandbox-rules").textContent = "This scheme has no comparison rules the sandbox can change.";
        return;
      }
      fieldSel.innerHTML = data.fields.map((f) =>
        `<option value="${esc(f.field)}" data-current="${esc(f.current_value)}"
                 data-numeric="${f.is_numeric}">${esc(f.field)} (now: ${esc(f.current_value)})</option>`
      ).join("");
      const first = data.fields[0];
      $("#sandbox-rules").textContent = "Rules mentioning " + first.field + ": " +
        first.thresholds.map((t) => t.operator + " " + t.value).join(", ");
      $("#sandbox-value").value = first.current_value;
    } catch (err) {
      fieldSel.innerHTML = `<option value="">Error loading fields</option>`;
      $("#sandbox-rules").textContent = "Error: " + err.message;
    }
  }

  function renderSandboxDocuments(sid) {
    const full = state.fullSchemes[sid] || {};
    const docs = full.required_documents || [];
    const docSel = $("#sandbox-document");
    if (!docs.length) {
      docSel.innerHTML = `<option value="">No documents on file</option>`;
      return;
    }
    docSel.innerHTML = docs.map((d) =>
      `<option value="${esc(d.name)}">${esc(d.name)}${d.mandatory ? "" : " (optional)"}</option>`
    ).join("");
  }

  function onSandboxModeChange() {
    const mode = $("#sandbox-mode").value;
    $("#sandbox-rule-controls").style.display = mode === "rule" ? "" : "none";
    $("#sandbox-doc-controls").style.display = mode === "document" ? "" : "none";
    $("#sandbox-rules").textContent = mode === "document"
      ? "Simulate a fake or omitted document across the whole cohort and see how many cases the integrity checker catches."
      : "";
    if (mode === "rule") onSandboxFieldChange();
  }

  function onSandboxFieldChange() {
    const opt = $("#sandbox-field").selectedOptions[0];
    if (!opt || !opt.value) return;
    $("#sandbox-value").value = opt.dataset.current;
    $("#sandbox-rules").textContent = "Change the threshold and press Simulate. " +
      "Current value: " + opt.dataset.current;
  }

  async function runSandbox() {
    const btn = $("#btn-run-sandbox");
    const sid = $("#sandbox-scheme").value;
    const field = $("#sandbox-field").value;
    const raw = $("#sandbox-value").value;
    if (!sid || !field || raw === "") {
      $("#sandbox-rules").textContent = "Pick a scheme, a rule field and enter a new value.";
      return;
    }
    const numeric = $("#sandbox-field").selectedOptions[0].dataset.numeric === "true";
    const new_value = numeric ? Number(raw) : raw;
    btn.disabled = true; btn.textContent = "Simulating…";
    try {
      const data = await api("/api/sandbox/simulate", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mode: "rule", scheme_id: sid, field, new_value }),
      });
      renderSandbox(data);
    } catch (err) {
      $("#sandbox-rules").textContent = "Error: " + err.message;
    } finally {
      btn.disabled = false; btn.textContent = "Simulate";
    }
  }

  async function runSandboxDoc() {
    const btn = $("#btn-run-sandbox-doc");
    const sid = $("#sandbox-scheme").value;
    const document = $("#sandbox-document").value;
    const action = $("#sandbox-action").value;
    if (!sid || !document) {
      $("#sandbox-rules").textContent = "Pick a scheme and a document to tamper with.";
      return;
    }
    btn.disabled = true; btn.textContent = "Simulating…";
    try {
      const data = await api("/api/sandbox/simulate", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mode: "document", scheme_id: sid, document, action }),
      });
      renderSandbox(data);
    } catch (err) {
      $("#sandbox-rules").textContent = "Error: " + err.message;
    } finally {
      btn.disabled = false; btn.textContent = "Simulate fraud";
    }
  }

  function renderSandbox(d) {
    $("#sandbox-result").style.display = "";
    $("#sandbox-flips-card").style.display = "";
    if (d.mode === "document") return renderSandboxDocument(d);
    $("#sandbox-meta").textContent =
      d.scheme_id + " · rule " + d.field + " → " + d.new_value + " · cohort " + d.cohort_size;
    const deltaCls = d.budget_delta > 0 ? "warn" : (d.budget_delta < 0 ? "good" : "");
    const sign = d.budget_delta > 0 ? "+" : "";
    const pctPart = d.budget_delta_pct == null ? "" : " (" + sign + d.budget_delta_pct + "%)";
    $("#sandbox-metrics").innerHTML = [
      `<div class="metric"><div class="m-val">${d.cohort_size}</div><div class="m-lbl">Applicants simulated</div></div>`,
      `<div class="metric"><div class="m-val good">+${d.newly_eligible}</div><div class="m-lbl">Newly eligible</div></div>`,
      `<div class="metric"><div class="m-val warn">−${d.newly_ineligible}</div><div class="m-lbl">Newly ineligible</div></div>`,
      `<div class="metric"><div class="m-val">₹${d.before.budget_total.toLocaleString("en-IN")} → ₹${d.after.budget_total.toLocaleString("en-IN")}</div><div class="m-lbl">Cohort payout</div></div>`,
      `<div class="metric"><div class="m-val ${deltaCls}">${sign}₹${d.budget_delta.toLocaleString("en-IN")}${pctPart}</div><div class="m-lbl">Budget impact</div></div>`,
    ].join("");
    $("#sandbox-count").textContent = d.affected_count + " of " + d.cohort_size + " changed";
    $("#sandbox-thead").innerHTML = `<tr>
      <th>ID</th><th>Case</th><th>Verdict before</th><th>Verdict after</th>
      <th>₹ before</th><th>₹ after</th></tr>`;
    const flipHtml = Object.keys(d.flips).length
      ? Object.entries(d.flips).map(([k, v]) => v + "× " + k).join(" · ")
      : "No verdict flips — entitlement amounts may still differ.";
    $("#sandbox-rows").innerHTML = (d.affected.length
      ? d.affected.map((r) => `<tr>
          <td><strong>${esc(r.item_id)}</strong></td>
          <td>${esc(r.label)}</td>
          <td><span class="pred-tag pred-${esc(r.before)}">${esc(r.before)}</span></td>
          <td><span class="pred-tag pred-${esc(r.after)}">${esc(r.after)}</span></td>
          <td>₹${esc(r.entitlement_before)}</td>
          <td>₹${esc(r.entitlement_after)}</td>
        </tr>`).join("")
      : `<tr><td colspan="6" class="muted center">No applicant is affected by this change.</td></tr>`)
      + `<tr><td colspan="6" class="muted"><b>Transitions:</b> ${esc(flipHtml)}</td></tr>`;
  }

  function renderSandboxDocument(d) {
    const actionLabel = d.action === "omit" ? "omitted" : "forged";
    $("#sandbox-meta").textContent =
      d.scheme_id + " · " + d.document + " " + actionLabel + " · cohort " + d.cohort_size;
    const deltaCls = d.budget_delta > 0 ? "warn" : (d.budget_delta < 0 ? "good" : "");
    const sign = d.budget_delta > 0 ? "+" : "";
    $("#sandbox-metrics").innerHTML = [
      `<div class="metric"><div class="m-val">${d.cohort_size}</div><div class="m-lbl">Applicants simulated</div></div>`,
      `<div class="metric"><div class="m-val good">${d.before.flagged ?? 0} → ${d.after.flagged}</div><div class="m-lbl">Cases flagged</div></div>`,
      `<div class="metric"><div class="m-val ${d.affected_count ? "warn" : "good"}">${d.affected_count}</div><div class="m-lbl">Fraud caught</div></div>`,
      `<div class="metric"><div class="m-val good">+${d.newly_eligible}</div><div class="m-lbl">Newly eligible</div></div>`,
      `<div class="metric"><div class="m-val ${deltaCls}">${sign}₹${d.budget_delta.toLocaleString("en-IN")}</div><div class="m-lbl">Budget impact</div></div>`,
    ].join("");
    const detectedHtml = Object.keys(d.flags_detected).length
      ? Object.entries(d.flags_detected).map(([k, v]) => v + "× " + k).join(" · ")
      : "none";
    $("#sandbox-rules").textContent = (d.strategy ? d.strategy + ". " : "")
      + (d.affected_count
        ? "Integrity checks caught: " + detectedHtml
        : "No cohort member is caught by this tamper — the documents are internally consistent.");
    $("#sandbox-count").textContent = d.affected_count + " of " + d.cohort_size + " caught";
    $("#sandbox-thead").innerHTML = `<tr>
      <th>ID</th><th>Case</th><th>Verdict before</th><th>Verdict after</th>
      <th>Fraud checks triggered</th></tr>`;
    const detailRows = d.affected.length
      ? d.affected.map((r) => `<tr>
          <td><strong>${esc(r.item_id)}</strong></td>
          <td>${esc(r.label)}</td>
          <td><span class="pred-tag pred-${esc(r.before)}">${esc(r.before)}</span></td>
          <td><span class="pred-tag pred-${esc(r.after)}">${esc(r.after)}</span></td>
          <td>${r.new_flags.map((c) => `<span class="fact">${esc(c)}</span>`).join(" ") || "—"}</td>
        </tr>`).join("")
      : `<tr><td colspan="5" class="muted center">No case is caught by this tamper.</td></tr>`;
    $("#sandbox-rows").innerHTML = detailRows
      + `<tr><td colspan="5" class="muted"><b>Checks triggered:</b> ${esc(detectedHtml)}</td></tr>`;
  }

  // ============================== SCHEMES ==================================
  function openDocumentVerify(schemeId, docName) {
    showPage("verify");
    const schemeSel = $("#verify-scheme");
    if (schemeSel && schemeId) schemeSel.value = schemeId;
    onVerifySchemeChange();
    const rows = Array.from(document.querySelectorAll(".verify-doc-row"));
    let target = rows.find((row) =>
      row.querySelector(".verify-doc-type").value === docName) || rows[0];
    if (target) {
      const typeSel = target.querySelector(".verify-doc-type");
      const hasDoc = Array.from(typeSel.options).some((o) => o.value === docName);
      if (hasDoc) typeSel.value = docName;
      target.querySelector(".verify-doc-file").focus();
    }
    const status = $("#verify-error");
    if (status) status.textContent = "Verify this document: " + docName;
  }

  function renderSchemeGrid() {
    const grid = $("#scheme-grid");
    grid.innerHTML = state.schemes.map((s) => {
      const full = state.fullSchemes[s.scheme_id] || {};
      const elig = (full.eligibility_clauses || []).map((c) => `<li><b>${esc(c.clause_id)}</b> — ${esc(c.text)}</li>`).join("");
      const ent = (full.entitlement_rules || []).map((c) => `<li><b>${esc(c.rule_id)}</b> — ${esc(c.text)}</li>`).join("");
      const docs = (full.required_documents || []).map((d) =>
        `<li class="doc-verify-row">
          <span>${esc(d.name)}${d.mandatory ? "" : " (optional)"}</span>
          <button type="button" class="doc-eligible-verify" data-scheme="${esc(s.scheme_id)}" data-doc="${esc(d.name)}">Eligibility verify</button>
        </li>`).join("");
      const apl = (full.appeal_hierarchy || []).map((a) => `<li>L${a.level}: ${esc(a.authority)} — ${esc(a.deadline_days)} days</li>`).join("");
      return `<div class="scheme-card">
        <div class="scheme-top">
          <span class="badge-cat">${esc(s.category)}</span>
          <h5>${esc(s.name)}</h5>
          <div class="sid">${esc(s.scheme_id)} · ${esc(s.level)} · ${esc(s.state)}</div>
        </div>
        <div class="scheme-body">
          <p>${esc(s.summary)}</p>
          <div class="scheme-facts">
            <span class="fact">${s.n_eligibility} eligibility</span>
            <span class="fact">${s.n_entitlement} entitlement</span>
            <span class="fact">${s.n_documents} documents</span>
            <span class="fact">${s.n_appeal_levels} appeal levels</span>
          </div>
          <details class="scheme-det"><summary>Eligibility criteria</summary><ul>${elig}</ul></details>
          <details class="scheme-det"><summary>Entitlement rules</summary><ul>${ent}</ul></details>
          <details class="scheme-det"><summary>Required documents</summary><ul>${docs}</ul></details>
          <details class="scheme-det"><summary>Appeal hierarchy</summary><ul>${apl}</ul></details>
        </div>
      </div>`;
    }).join("");
    grid.onclick = (e) => {
      const btn = e.target.closest(".doc-eligible-verify");
      if (!btn) return;
      openDocumentVerify(btn.dataset.scheme, btn.dataset.doc);
    };
  }

  // ============================== REPORT / DATA ANALYSIS ====================
  function reportNum(sel) {
    const el = $(sel);
    const v = el ? Number(el.value || 0) : 0;
    return Number.isFinite(v) && v > 0 ? v : 0;
  }

  function pctValue(part, total) {
    return total > 0 ? (part / total) * 100 : 0;
  }

  function fmtPct(value) {
    return (Number(value) || 0).toFixed(1) + "%";
  }

  function fmtMoney(value) {
    return new Intl.NumberFormat("en-IN", {
      style: "currency", currency: "INR", maximumFractionDigits: 0,
    }).format(Number(value) || 0);
  }

  function reportSchemeName(schemeId) {
    const s = state.schemes.find((x) => x.scheme_id === schemeId);
    return s ? s.name : schemeId;
  }

  function reportValues() {
    const total = reportNum("#report-total");
    const eligible = reportNum("#report-eligible");
    const notEligible = reportNum("#report-not-eligible");
    const received = reportNum("#report-received");
    const traced = reportNum("#report-traced");
    const sanctioned = reportNum("#report-sanctioned");
    const amountPer = reportNum("#report-amount-per");
    const lastYearEligible = reportNum("#report-last-year-eligible");
    const lastYearSanctioned = reportNum("#report-last-year-sanctioned");
    const schemeEl = $("#report-scheme");
    const schemeId = schemeEl ? schemeEl.value : "";
    const dateEl = $("#report-date");
    const date = dateEl && dateEl.value ? dateEl.value : new Date().toISOString().slice(0, 10);
    return {
      total, eligible, notEligible, received, traced, sanctioned, amountPer,
      lastYearEligible, lastYearSanctioned, schemeId, date,
      otherCount: Math.max(0, total - eligible - notEligible),
      eligiblePct: pctValue(eligible, total),
      notEligiblePct: pctValue(notEligible, total),
      receivedPct: pctValue(received, total),
      receivedPctOfEligible: pctValue(received, eligible),
      tracedPctOfReceived: pctValue(traced, received),
      tracedPctOfTotal: pctValue(traced, total),
      moneyReceivedEstimate: sanctioned * pctValue(received, total) / 100,
      moneyRemaining: Math.max(0, sanctioned * (1 - pctValue(received, total) / 100)),
      remainingPct: Math.max(0, 100 - pctValue(received, total)),
      projectedSanction: eligible * amountPer,
      lastYearScaledSanction: lastYearSanctioned * pctValue(eligible, total) / lastYearEligible,
    };
  }

  function dataBar(label, value, color, suffix) {
    const v = Math.max(0, Math.min(100, Number(value) || 0));
    return `<div class="bar-row">
      <div class="bar-label">${esc(label)}</div>
      <div class="bar-track"><div class="bar-fill" style="width:${v}%;background:${color || "var(--accent)"}"></div></div>
      <div class="bar-val">${(Number(value) || 0).toFixed(1)}${esc(suffix || "%")}</div>
    </div>`;
  }

  function moneyBar(label, value, total, color) {
    return `<div class="bar-row">
      <div class="bar-label">${esc(label)}</div>
      <div class="bar-track"><div class="bar-fill" style="width:${Math.max(0, Math.min(100, pctValue(value, total)))}%;background:${color || "var(--accent)"}"></div></div>
      <div class="bar-val">${esc(fmtMoney(value))}</div>
    </div>`;
  }

  function fmtMoneyShort(value) {
    const n = Number(value) || 0;
    const v = Math.abs(n);
    const strip = (s) => s.replace(/\.0$/, "");
    if (v >= 1e7) return "₹" + strip((n / 1e7).toFixed(1)) + " Cr";
    if (v >= 1e5) return "₹" + strip((n / 1e5).toFixed(1)) + " L";
    if (v >= 1e3) return "₹" + strip((n / 1e3).toFixed(1)) + "K";
    return "₹" + Math.round(n);
  }

  function chartCtx(canvas) {
    if (!canvas) return null;
    const w = canvas.clientWidth || (canvas.parentElement && canvas.parentElement.clientWidth) || 520;
    if (!w || w < 40) return null;
    const h = Number(canvas.getAttribute("height")) || 260;
    const dpr = window.devicePixelRatio || 1;
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    canvas.style.height = h + "px";
    const ctx = canvas.getContext("2d");
    if (!ctx) return null;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);
    const dark = document.documentElement.getAttribute("data-theme") === "dark";
    const ink = dark
      ? { grid: "#2b4266", gridStrong: "#5b7fae", label: "#9db1d0", value: "#e8effc", title: "#f5c542" }
      : { grid: "#d9e2ee", gridStrong: "#9fb3c8", label: "#66788f", value: "#33475f", title: "#0a2a4d" };
    return { ctx: ctx, w: w, h: h, ink: ink };
  }

  function niceMax(v) {
    if (!(v > 0)) return 1;
    const pow = Math.pow(10, Math.floor(Math.log10(v)));
    const n = v / pow;
    const nice = n <= 1 ? 1 : n <= 2 ? 2 : n <= 5 ? 5 : 10;
    return nice * pow;
  }

  function wrapChartLabel(label) {
    const words = String(label).split(/\s+/).filter(Boolean);
    const lines = [];
    let cur = "";
    words.forEach((w) => {
      if ((cur + " " + w).trim().length > 12 && cur) {
        lines.push(cur);
        cur = w;
      } else {
        cur = (cur + " " + w).trim();
      }
    });
    if (cur) lines.push(cur);
    if (lines.length > 2) {
      lines.length = 2;
      lines[1] = lines[1].replace(/…?$/, "…");
    }
    return lines.length ? lines : [String(label)];
  }

  function drawBarChart(canvas, bars, formatValue) {
    const c = chartCtx(canvas);
    if (!c) return false;
    const ctx = c.ctx;
    const data = bars.filter(Boolean);
    const maxVal = niceMax(Math.max.apply(null, data.map((b) => Number(b.value) || 0).concat([0])));
    const padL = 58, padR = 14, padT = 30, padB = 50;
    const iw = c.w - padL - padR, ih = c.h - padT - padB;
    const font = "'Segoe UI', Arial, sans-serif";
    ctx.font = "bold 11px " + font;
    ctx.fillStyle = c.ink.title;
    ctx.textAlign = "left";
    ctx.textBaseline = "alphabetic";
    ctx.fillText("Amount (₹)", padL, 16);
    ctx.font = "11px " + font;
    for (let i = 0; i <= 4; i++) {
      const y = padT + ih - (ih * i) / 4;
      ctx.strokeStyle = i === 0 ? c.ink.gridStrong : c.ink.grid;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(padL, y);
      ctx.lineTo(padL + iw, y);
      ctx.stroke();
      ctx.fillStyle = c.ink.label;
      ctx.textAlign = "right";
      ctx.textBaseline = "middle";
      ctx.fillText(fmtMoneyShort((maxVal * i) / 4), padL - 8, y);
    }
    const slot = iw / Math.max(1, data.length);
    data.forEach((b, i) => {
      const v = Math.max(0, Number(b.value) || 0);
      const bh = maxVal > 0 ? (v / maxVal) * ih : 0;
      const bw = Math.min(64, slot * 0.55);
      const x = padL + slot * i + (slot - bw) / 2;
      const y = padT + ih - bh;
      ctx.fillStyle = b.color;
      if (ctx.roundRect) {
        ctx.beginPath();
        ctx.roundRect(x, y, bw, bh, [5, 5, 0, 0]);
        ctx.fill();
      } else {
        ctx.fillRect(x, y, bw, bh);
      }
      ctx.fillStyle = c.ink.value;
      ctx.textAlign = "center";
      ctx.textBaseline = "bottom";
      ctx.font = "bold 11px " + font;
      ctx.fillText(b.display || formatValue(v), x + bw / 2, y - 4);
      ctx.fillStyle = c.ink.label;
      ctx.font = "11px " + font;
      ctx.textBaseline = "top";
      wrapChartLabel(b.label).forEach((ln, li) => {
        ctx.fillText(ln, x + bw / 2, padT + ih + 7 + li * 13);
      });
    });
    return true;
  }

  function drawDonut(canvas, slices, centerTop, centerBottom) {
    const c = chartCtx(canvas);
    if (!c) return false;
    const ctx = c.ctx;
    const total = slices.reduce((s, x) => s + Math.max(0, Number(x.value) || 0), 0);
    const cx = c.w / 2, cy = c.h / 2;
    const radius = Math.min(c.w, c.h) / 2 - 14;
    const thick = 46;
    ctx.lineWidth = thick;
    if (!(total > 0)) {
      ctx.strokeStyle = c.ink.grid;
      ctx.beginPath();
      ctx.arc(cx, cy, radius - thick / 2, 0, Math.PI * 2);
      ctx.stroke();
    } else {
      let a = -Math.PI / 2;
      slices.forEach((s) => {
        const v = Math.max(0, Number(s.value) || 0);
        if (!(v > 0)) return;
        const sweep = (v / total) * Math.PI * 2;
        ctx.strokeStyle = s.color;
        ctx.beginPath();
        ctx.arc(cx, cy, radius - thick / 2, a, a + sweep);
        ctx.stroke();
        if (sweep > 0.22) {
          const mid = a + sweep / 2;
          const lx = cx + Math.cos(mid) * (radius - thick / 2);
          const ly = cy + Math.sin(mid) * (radius - thick / 2);
          ctx.fillStyle = "#fff";
          ctx.font = "bold 12px 'Segoe UI', Arial, sans-serif";
          ctx.textAlign = "center";
          ctx.textBaseline = "middle";
          ctx.fillText(Math.round((v / total) * 100) + "%", lx, ly);
        }
        a += sweep;
      });
    }
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillStyle = c.ink.title;
    ctx.font = "bold 22px Georgia, serif";
    ctx.fillText(centerTop || "", cx, cy - 9);
    ctx.fillStyle = c.ink.label;
    ctx.font = "11px 'Segoe UI', Arial, sans-serif";
    ctx.fillText(centerBottom || "", cx, cy + 14);
    return true;
  }

  function drawStackedBar(canvas, segments, total) {
    const c = chartCtx(canvas);
    if (!c) return false;
    const ctx = c.ctx;
    const padL = 8, padR = 8, barY = 30, barH = 34;
    const bw = c.w - padL - padR;
    const tot = Math.max(0, Number(total) || 0);
    ctx.fillStyle = c.ink.grid;
    ctx.fillRect(padL, barY, bw, barH);
    if (tot > 0) {
      let x = padL;
      segments.forEach((s) => {
        const v = Math.max(0, Number(s.value) || 0);
        const wSeg = (v / tot) * bw;
        if (wSeg > 0) {
          ctx.fillStyle = s.color;
          ctx.fillRect(x, barY, Math.max(0, wSeg - 2), barH);
          if (wSeg > 46) {
            ctx.fillStyle = "#fff";
            ctx.font = "bold 11px 'Segoe UI', Arial, sans-serif";
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.fillText(s.display || "", x + wSeg / 2, barY + barH / 2);
          }
        }
        x += wSeg;
      });
    }
    ctx.font = "11px 'Segoe UI', Arial, sans-serif";
    ctx.fillStyle = c.ink.label;
    ctx.textAlign = "left";
    ctx.textBaseline = "top";
    ctx.fillText("Sanctioned: " + fmtMoneyShort(tot), padL, barY + barH + 10);
    return true;
  }

  function chartLegend(items) {
    return items.map((it) =>
      `<span class="chart-legend-item"><span class="chart-swatch" style="background:${it.color}"></span>${esc(it.label)}: <b>${esc(it.display)}</b></span>`
    ).join("");
  }

  function analysisChartData(r) {
    const people = [
      { label: "Eligible", value: r.eligible, color: "#15803d", display: r.eligible + " (" + fmtPct(r.eligiblePct) + ")" },
      { label: "Not eligible", value: r.notEligible, color: "#b91c1c", display: r.notEligible + " (" + fmtPct(r.notEligiblePct) + ")" },
      { label: "Other / needs info", value: r.otherCount, color: "#d97706", display: r.otherCount + " (" + fmtPct(pctValue(r.otherCount, r.total)) + ")" },
    ];
    const money = [
      { label: "Received (est.)", value: r.moneyReceivedEstimate, color: "#15803d", display: fmtMoney(r.moneyReceivedEstimate) },
      { label: "Remaining", value: r.moneyRemaining, color: "#d97706", display: fmtMoney(r.moneyRemaining) },
      { label: "Projected sanction", value: r.projectedSanction, color: "#0a2a4d", display: fmtMoney(r.projectedSanction) },
    ];
    const predict = [];
    if (r.lastYearSanctioned > 0) {
      predict.push({ label: "Last year", value: r.lastYearSanctioned, color: "#2f6db3", display: fmtMoney(r.lastYearSanctioned) });
    }
    predict.push({ label: "Sanctioned (now)", value: r.sanctioned, color: "#0a2a4d", display: fmtMoney(r.sanctioned) });
    predict.push({ label: "Projected", value: r.projectedSanction, color: "#15803d", display: fmtMoney(r.projectedSanction) });
    if (r.lastYearSanctioned > 0 && r.lastYearEligible > 0) {
      predict.push({ label: "Last-year scaled", value: r.lastYearScaledSanction, color: "#d97706", display: fmtMoney(r.lastYearScaledSanction) });
    }
    return { people: people, money: money, predict: predict };
  }

  function drawDataCharts(r) {
    const data = analysisChartData(r);
    const okPeople = drawDonut($("#chart-people"), data.people, String(r.total || 0), "applicants");
    const okMoney = drawBarChart($("#chart-money"), data.money, fmtMoneyShort);
    const okFlow = drawStackedBar($("#chart-money-flow"), [
      { value: r.moneyReceivedEstimate, color: "#15803d", display: fmtPct(pctValue(r.moneyReceivedEstimate, r.sanctioned)) },
      { value: r.moneyRemaining, color: "#d97706", display: fmtPct(pctValue(r.moneyRemaining, r.sanctioned)) },
    ], r.sanctioned);
    const okPredict = drawBarChart($("#chart-predict"), data.predict, fmtMoneyShort);
    return okPeople && okMoney && okFlow && okPredict;
  }

  function analysisDocxPayload() {
    const r = reportValues();
    drawDataCharts(r);
    const data = analysisChartData(r);
    const flowLegend = [
      { label: "Estimated received", display: fmtMoney(r.moneyReceivedEstimate) + " (" + fmtPct(pctValue(r.moneyReceivedEstimate, r.sanctioned)) + ")" },
      { label: "Remaining", display: fmtMoney(r.moneyRemaining) + " (" + fmtPct(pctValue(r.moneyRemaining, r.sanctioned)) + ")" },
      { label: "Money sanctioned (total)", display: fmtMoney(r.sanctioned) },
    ];
    const meta = [
      ["chart-people", "Figure 1 — People breakdown (donut chart)",
        "Share of applicants by verdict; total applicants in the centre, % on each slice.",
        data.people],
      ["chart-money", "Figure 2 — Money breakdown (bar chart)",
        "Estimated received, remaining and projected sanction. Y-axis: amount (₹).",
        data.money],
      ["chart-money-flow", "Figure 3 — Sanction split (stacked bar)",
        "Sanctioned money split into estimated received and remaining.",
        flowLegend],
      ["chart-predict", "Figure 4 — Prediction & last-year comparison (bar chart)",
        "Last-year sanctioned, current sanctioned, projected and last-year scaled prediction. Y-axis: amount (₹).",
        data.predict],
    ];
    const charts = meta.map((m) => {
      const cv = document.getElementById(m[0]);
      return {
        title: m[1],
        caption: m[2],
        image_data_url: cv && cv.width ? cv.toDataURL("image/png") : "",
        legend: m[3].map((it) => ({ label: it.label, display: it.display })),
      };
    });
    return {
      date: r.date,
      scheme_id: r.schemeId || null,
      scheme_name: reportSchemeName(r.schemeId),
      values: {
        total: r.total, eligible: r.eligible, not_eligible: r.notEligible,
        other: r.otherCount, received: r.received, traced: r.traced,
        eligible_pct: r.eligiblePct, not_eligible_pct: r.notEligiblePct,
        other_pct: pctValue(r.otherCount, r.total),
        received_pct: r.receivedPct,
        traced_pct_of_received: r.tracedPctOfReceived,
        sanctioned: r.sanctioned,
        money_received_estimate: r.moneyReceivedEstimate,
        money_remaining: r.moneyRemaining,
        remaining_pct: r.remainingPct,
        projected_sanction: r.projectedSanction,
        amount_per: r.amountPer,
        last_year_eligible: r.lastYearEligible,
        last_year_sanctioned: r.lastYearSanctioned,
        last_year_scaled_sanction: r.lastYearEligible > 0 && r.lastYearSanctioned > 0
          ? r.lastYearScaledSanction : null,
      },
      charts: charts,
    };
  }

  async function downloadDataDocx() {
    const status = $("#data-email-status");
    const btn = $("#btn-data-docx");
    if (btn) { btn.disabled = true; btn.textContent = "Preparing…"; }
    try {
      const resp = await fetch("/api/data-analysis/docx", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify(analysisDocxPayload()),
      });
      if (!resp.ok) {
        let msg = "DOCX failed (" + resp.status + ")";
        try {
          const d = await resp.json();
          if (typeof d.detail === "string") msg = d.detail;
        } catch (e) { void e; }
        throw new Error(msg);
      }
      const blob = await resp.blob();
      let name = "data-analysis.docx";
      const cd = resp.headers.get("Content-Disposition") || "";
      const match = cd.match(/filename="([^"]+)"/);
      if (match) name = match[1];
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = name;
      a.click();
      URL.revokeObjectURL(url);
      if (status) status.textContent = "DOCX downloaded: " + name;
    } catch (err) {
      if (status) status.textContent = "DOCX failed: " + err.message;
    } finally {
      if (btn) { btn.disabled = false; btn.textContent = "Download DOCX"; }
    }
  }

  async function emailDataDocx() {
    const status = $("#data-email-status");
    const toEl = $("#data-email");
    const to = toEl ? toEl.value.trim() : "";
    if (!to) {
      if (status) status.textContent = "Enter a recipient email above, then click Email DOCX.";
      if (toEl) toEl.focus();
      return;
    }
    const btn = $("#btn-data-email-docx");
    if (btn) { btn.disabled = true; btn.textContent = "Sending…"; }
    try {
      const payload = analysisDocxPayload();
      payload.to = to;
      payload.subject = "YojanaBench Data Analysis — " + (payload.date || "report");
      const data = await api("/api/data-analysis/email-docx", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const d = data.delivery || {};
      const file = data.filename || "DOCX";
      if (d.sent) status.textContent = "Email sent to " + (d.to || to) + " with " + file + " attached.";
      else if (d.outbox_path) status.textContent = "Outbox (dry-run): " + d.outbox_path + " — " + file + " is attached inside the .eml.";
      else status.textContent = "Not sent: " + (d.error || "unknown error");
    } catch (err) {
      if (status) status.textContent = "Email failed: " + err.message;
    } finally {
      if (btn) { btn.disabled = false; btn.textContent = "Email DOCX"; }
    }
  }

  function reportText(r) {
    const lines = [
      "Daily Scheme Report",
      "Date: " + r.date,
      "Scheme: " + reportSchemeName(r.schemeId),
      "Total applicants: " + r.total,
      "Eligible: " + r.eligible + " (" + fmtPct(r.eligiblePct) + ")",
      "Not eligible: " + r.notEligible + " (" + fmtPct(r.notEligiblePct) + ")",
      "Other / needs info: " + r.otherCount + " (" + fmtPct(pctValue(r.otherCount, r.total)) + ")",
      "Received money: " + r.received + " (" + fmtPct(r.receivedPct) + " of total; " + fmtPct(r.receivedPctOfEligible) + " of eligible)",
      "Money traced: " + r.traced + " (" + fmtPct(r.tracedPctOfReceived) + " of received; " + fmtPct(r.tracedPctOfTotal) + " of total)",
      "Money sanctioned: " + fmtMoney(r.sanctioned),
      "Estimated money received: " + fmtMoney(r.moneyReceivedEstimate),
      "Money remaining / undistributed: " + fmtMoney(r.moneyRemaining) + " (" + fmtPct(r.remainingPct) + ")",
      "Projected sanction (eligible x amount per beneficiary): " + fmtMoney(r.projectedSanction),
    ];
    return lines.join("\n");
  }

  function analysisText(r) {
    const otherPct = pctValue(r.otherCount, r.total);
    const lines = [
      "DATA ANALYSIS",
      "Eligible percentage: " + fmtPct(r.eligiblePct),
      "Not eligible percentage: " + fmtPct(r.notEligiblePct),
      "Other / needs info percentage: " + fmtPct(otherPct),
      "Eligible count: " + r.eligible,
      "Not eligible count: " + r.notEligible,
      "Other / needs info count: " + r.otherCount,
      "Received money percentage (of total): " + fmtPct(r.receivedPct),
      "Received money percentage (of eligible): " + fmtPct(r.receivedPctOfEligible),
      "Money traced percentage (of received): " + fmtPct(r.tracedPctOfReceived),
      "Money traced percentage (of total): " + fmtPct(r.tracedPctOfTotal),
      "Money sanctioned: " + fmtMoney(r.sanctioned),
      "Estimated money received: " + fmtMoney(r.moneyReceivedEstimate),
      "Money remaining / undistributed: " + fmtMoney(r.moneyRemaining),
      "Remaining percentage: " + fmtPct(r.remainingPct),
      "Projected sanction: " + fmtMoney(r.projectedSanction),
      "Projected sanction formula: eligible × amount per beneficiary",
      "Amount per beneficiary: " + fmtMoney(r.amountPer),
      "Last year eligible percentage: " + fmtPct(r.lastYearEligible),
      "Last year sanctioned: " + fmtMoney(r.lastYearSanctioned),
    ];
    if (r.lastYearEligible > 0 && r.lastYearSanctioned > 0) {
      lines.push("Last-year scaled prediction: " + fmtMoney(r.lastYearScaledSanction));
      lines.push("Last-year scaled formula: last-year sanctioned × current eligible% ÷ last-year eligible%");
    }
    return lines.join("\n");
  }

  function loadDummyReport() {
    const setVal = (id, value) => {
      const el = document.getElementById(id);
      if (el) el.value = value;
    };
    const dateEl = $("#report-date");
    if (dateEl && !dateEl.value) dateEl.value = new Date().toISOString().slice(0, 10);
    const schemeEl = $("#report-scheme");
    if (schemeEl && !schemeEl.value && schemeEl.options.length) schemeEl.value = schemeEl.options[0].value;
    setVal("report-total", "100");
    setVal("report-eligible", "23");
    setVal("report-not-eligible", "77");
    setVal("report-received", "23");
    setVal("report-traced", "18");
    setVal("report-sanctioned", "5000000");
    setVal("report-amount-per", "50000");
    setVal("report-last-year-eligible", "20");
    setVal("report-last-year-sanctioned", "4500000");
    const subject = $("#report-subject");
    const body = $("#daily-report-body");
    if (subject) subject.value = "";
    if (body) body.value = "";
    renderDailyReport();
    renderDataAnalysis();
  }

  function renderDailyReport() {
    const r = reportValues();
    $("#report-output").innerHTML = `
      <div class="card-head"><h4>Daily report</h4><span class="muted">${esc(r.date)}</span></div>
      <p><b>${esc(reportSchemeName(r.schemeId))}</b></p>
      <div class="stat-grid">
        <div class="stat"><div class="num">${r.total}</div><div class="lbl">Total</div></div>
        <div class="stat"><div class="num">${r.eligible} · ${fmtPct(r.eligiblePct)}</div><div class="lbl">Eligible</div></div>
        <div class="stat"><div class="num">${r.notEligible} · ${fmtPct(r.notEligiblePct)}</div><div class="lbl">Not eligible</div></div>
        <div class="stat"><div class="num">${r.received} · ${fmtPct(r.receivedPct)}</div><div class="lbl">Received money</div></div>
        <div class="stat"><div class="num">${r.traced} · ${fmtPct(r.tracedPctOfReceived)}</div><div class="lbl">Traced (of received)</div></div>
        <div class="stat"><div class="num">${esc(fmtMoney(r.sanctioned))}</div><div class="lbl">Sanctioned</div></div>
      </div>
      <pre class="letter">${esc(reportText(r))}</pre>`;
    const subject = $("#report-subject");
    const body = $("#daily-report-body");
    if (subject && !subject.value) subject.value = "Daily scheme report + data analysis - " + r.date + " - " + reportSchemeName(r.schemeId);
    if (body) body.value = reportText(r) + "\n\n" + analysisText(r);
    renderDataAnalysis();
  }

  function renderDataAnalysis() {
    const r = reportValues();
    const peopleTotal = r.total || 1;
    const moneyTotal = r.sanctioned || 1;
    const stats = [
      [fmtPct(r.eligiblePct), "Eligible"],
      [fmtPct(r.notEligiblePct), "Not eligible"],
      [fmtPct(pctValue(r.otherCount, r.total)), "Other / needs info"],
      [fmtPct(r.receivedPct), "Received money"],
      [fmtPct(r.tracedPctOfReceived), "Traced (of received)"],
      [fmtPct(100 - r.remainingPct), "Estimated paid out"],
    ];
    $("#data-stat-grid").innerHTML = stats.map(([num, lbl]) =>
      `<div class="stat"><div class="num">${esc(num)}</div><div class="lbl">${esc(lbl)}</div></div>`).join("");

    $("#data-people-chart").innerHTML = chartLegend([
      { label: "Eligible", color: "#15803d", display: r.eligible + " · " + fmtPct(r.eligiblePct) },
      { label: "Not eligible", color: "#b91c1c", display: r.notEligible + " · " + fmtPct(r.notEligiblePct) },
      { label: "Other / needs info", color: "#d97706", display: r.otherCount + " · " + fmtPct(pctValue(r.otherCount, r.total)) },
      { label: "Received money", color: "#b95e04", display: fmtPct(r.receivedPct) },
      { label: "Money traced", color: "#2f6db3", display: fmtPct(r.tracedPctOfTotal) },
    ]);

    $("#data-money-chart").innerHTML = chartLegend([
      { label: "Estimated received", color: "#15803d", display: fmtMoney(r.moneyReceivedEstimate) },
      { label: "Remaining", color: "#d97706", display: fmtMoney(r.moneyRemaining) },
      { label: "Projected sanction", color: "#0a2a4d", display: fmtMoney(r.projectedSanction) },
    ]);

    $("#data-money").innerHTML = `
      <div class="metric"><div class="m-val">${esc(fmtMoney(r.sanctioned))}</div><div class="m-lbl">Money sanctioned</div></div>
      <div class="metric"><div class="m-val">${esc(fmtMoney(r.moneyReceivedEstimate))}</div><div class="m-lbl">Estimated money received</div></div>
      <div class="metric"><div class="m-val">${esc(fmtMoney(r.moneyRemaining))}</div><div class="m-lbl">Other money remaining / undistributed</div></div>
      <div class="metric"><div class="m-val">${fmtPct(r.remainingPct)}</div><div class="m-lbl">Remaining percentage</div></div>
      <p class="muted">Received percentage ${fmtPct(r.receivedPct)}; remaining percentage ${fmtPct(r.remainingPct)}. Remaining amount = sanctioned − sanctioned × received%.</p>`;

    const predictions = [
      `<p><b>Projected sanction:</b> ${esc(fmtMoney(r.projectedSanction))}</p>
       <p class="muted">Formula: eligible people (${r.eligible}) × amount per beneficiary (${esc(fmtMoney(r.amountPer))}).</p>`,
      r.lastYearEligible > 0 && r.lastYearSanctioned > 0
        ? `<p><b>Last-year scaled prediction:</b> ${esc(fmtMoney(r.lastYearScaledSanction))}</p>
           <p class="muted">Formula: last year sanctioned × current eligible% ÷ last year eligible%.</p>
           <p><b>Last year eligible:</b> ${fmtPct(r.lastYearEligible)}</p>
           <p><b>Last year sanctioned:</b> ${esc(fmtMoney(r.lastYearSanctioned))}</p>
           <p><b>Current eligible:</b> ${fmtPct(r.eligiblePct)}</p>`
        : `<p class="muted">Enter last-year eligible % and last-year sanctioned amount for last-year comparison.</p>
           <p><b>Last year eligible:</b> ${fmtPct(r.lastYearEligible)}</p>
           <p><b>Last year sanctioned:</b> ${esc(fmtMoney(r.lastYearSanctioned))}</p>`,
    ];
    $("#data-predict").innerHTML = predictions.join("");
    drawDataCharts(r);
  }

  function downloadReportCsv() {
    const r = reportValues();
    const rows = [
      ["field", "value"],
      ["date", r.date],
      ["scheme", reportSchemeName(r.schemeId)],
      ["total", r.total],
      ["eligible", r.eligible],
      ["not_eligible", r.notEligible],
      ["other", r.otherCount],
      ["received", r.received],
      ["traced", r.traced],
      ["eligible_pct", r.eligiblePct.toFixed(2)],
      ["not_eligible_pct", r.notEligiblePct.toFixed(2)],
      ["received_pct", r.receivedPct.toFixed(2)],
      ["traced_pct_of_received", r.tracedPctOfReceived.toFixed(2)],
      ["sanctioned", r.sanctioned],
      ["money_received_estimate", r.moneyReceivedEstimate.toFixed(2)],
      ["money_remaining", r.moneyRemaining.toFixed(2)],
      ["remaining_pct", r.remainingPct.toFixed(2)],
      ["projected_sanction", r.projectedSanction.toFixed(2)],
      ["last_year_eligible_pct", r.lastYearEligible],
      ["last_year_sanctioned", r.lastYearSanctioned],
    ];
    const csv = rows.map((row) => row.map((x) => `"${String(x).replace(/"/g, '""')}"`).join(",")).join("\n");
    const blob = new Blob([csv], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "daily-scheme-report-" + r.date + ".csv";
    a.click();
    URL.revokeObjectURL(url);
  }

  async function sendReportEmail() {
    const status = $("#report-delivery-status");
    const to = $("#report-email").value.trim();
    if (!to) { status.textContent = "Enter a recipient email first."; return; }
    if (!$("#daily-report-body").value.trim()) renderDailyReport();
    let bodyText = $("#daily-report-body").value;
    if (!bodyText.includes("DATA ANALYSIS")) bodyText += "\n\n" + analysisText(reportValues());
    const btn = $("#btn-report-email");
    btn.disabled = true; btn.textContent = "Sending…";
    try {
      const data = await api("/api/email/send", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          to: to,
          subject: $("#report-subject").value || "Daily scheme report + data analysis",
          body_text: bodyText,
          scheme_id: reportValues().schemeId || null,
          notify_authority: false,
        }),
      });
      const d = data.delivery || {};
      if (d.sent) status.textContent = "Email sent to " + (d.to || to) + ".";
      else if (d.outbox_path) status.textContent = "Outbox (dry-run): " + d.outbox_path;
      else status.textContent = "Not sent: " + (d.error || "unknown error");
    } catch (err) {
      status.textContent = "Send failed: " + err.message;
    } finally {
      btn.disabled = false; btn.textContent = "Send email";
    }
  }

  async function sendReportNotice() {
    const status = $("#report-delivery-status");
    const schemeId = reportValues().schemeId;
    const email = $("#report-email").value.trim();
    const name = $("#report-name").value.trim();
    if (!schemeId) { status.textContent = "Pick a scheme first."; return; }
    if (!email) { status.textContent = "Enter a recipient email first."; return; }
    const btn = $("#btn-report-notice");
    btn.disabled = true; btn.textContent = "Sending…";
    try {
      const data = await api("/api/notify", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          scheme_id: schemeId,
          applicant: { email: email, full_name: name || "Government" },
          submitted_documents: [], send: true, channel: "email", to: email,
          case_id: null, notify_authority: false,
        }),
      });
      const d = data.delivery || {};
      if (d.sent) status.textContent = "Notice sent to " + email + ".";
      else if (d.outbox_path) status.textContent = "Notice outbox (dry-run): " + d.outbox_path;
      else status.textContent = "Notice not sent: " + (d.error || "unknown error");
    } catch (err) {
      status.textContent = "Notice failed: " + err.message;
    } finally {
      btn.disabled = false; btn.textContent = "Send notice";
    }
  }

  // ============================== APPEAL ===================================
  function renderAppealHierarchy() {
    const sid = $("#appeal-scheme").value;
    const full = state.fullSchemes[sid];
    const box = $("#appeal-hierarchy");
    if (!full) { box.innerHTML = `<span class="muted">Choose a scheme.</span>`; return; }
    box.innerHTML = full.appeal_hierarchy.map((a) =>
      `<div class="hier-step">
        <div class="hier-level">${a.level}</div>
        <div class="hier-body"><div class="auth">${esc(a.authority)}</div>
        <div class="desc">${esc(a.description)}</div></div>
        <div class="hier-days">${esc(a.deadline_days)} days</div>
      </div>`).join("");
  }

  // ========================= DOCUMENT VERIFICATION ========================
  const VERIFY_STATUS_COLOR = {
    genuine: "var(--green)",
    suspicious: "var(--amber)",
    fake: "var(--red)",
  };

  function verifyDocTypeOptions(scheme) {
    const names = ((scheme && scheme.required_documents) || []).map((d) => d.name);
    const opts = names.map((n) =>
      `<option value="${esc(n)}">${esc(n)}</option>`).join("");
    return opts + `<option value="Other supporting document">Other supporting document</option>`;
  }

  function requiredVerifyDocs() {
    const scheme = state.fullSchemes[$("#verify-scheme").value];
    return (scheme && scheme.required_documents) || [];
  }

  function isMandatoryDocType(docType) {
    const match = requiredVerifyDocs().find((d) => d.name === docType);
    return !!(match && match.mandatory);
  }

  function attachedVerifyTypes() {
    const types = new Set(state.verifyDemoDocs.map((d) => d.doc_type));
    document.querySelectorAll(".verify-doc-row").forEach((row) => {
      const file = row.querySelector(".verify-doc-file").files[0];
      if (file) types.add(row.querySelector(".verify-doc-type").value);
    });
    return types;
  }

  function renderRequiredVerifyDocs() {
    const docs = requiredVerifyDocs();
    const box = $("#verify-required-docs");
    if (!docs.length) {
      box.innerHTML = `<span class="muted">This scheme lists no specific documents.</span>`;
      return;
    }
    const attached = attachedVerifyTypes();
    const mandatory = docs.filter((d) => d.mandatory);
    const pending = mandatory.filter((d) => !attached.has(d.name));
    const list = docs.map((d) => {
      const isAttached = attached.has(d.name);
      return `<div class="req-doc ${d.mandatory ? "mandatory" : "optional"} ${isAttached ? "attached" : ""}">
        <span class="req-name">${esc(d.name)}</span>
        <span class="req-tag">${d.mandatory ? "Mandatory" : "Optional"}</span>
        <span class="req-state">${isAttached ? "Attached" : "Pending"}</span>
      </div>`;
    }).join("");
    const summary = pending.length
      ? `<div class="req-summary">${mandatory.length} mandatory document(s) required
          — ${pending.length} still pending: ${pending.map((d) => esc(d.name)).join(", ")}.</div>`
      : `<div class="req-summary pass">All mandatory documents are attached.</div>`;
    box.innerHTML = list + summary;
  }

  function rebuildVerifyRows() {
    $("#verify-doc-rows").innerHTML = "";
    requiredVerifyDocs().forEach((d) => addVerifyDocRow(d.name));
    addVerifyDocRow("Other supporting document");
    renderRequiredVerifyDocs();
  }

  function onVerifySchemeChange() {
    state.verifyDemoDocs = [];
    state.verifyDemoLabel = "";
    state.verifyDemoPerson = "";
    $("#verify-error").textContent = "";
    rebuildVerifyRows();
    renderVerifyDemo();
  }

  function addVerifyDocRow(presetType) {
    const scheme = state.fullSchemes[$("#verify-scheme").value];
    const mandatory = isMandatoryDocType(presetType);
    const row = document.createElement("div");
    row.className = "verify-doc-row" + (mandatory ? " required" : "");
    row.innerHTML = `
      <div class="verify-doc-meta">
        <select class="verify-doc-type">${verifyDocTypeOptions(scheme)}</select>
        <span class="req-tag inline">${mandatory ? "Required" : "Optional"}</span>
      </div>
      <input type="file" class="verify-doc-file"
             accept=".pdf,.docx,.txt,.csv,.png,.jpg,.jpeg,.webp" />
      <button type="button" class="verify-doc-remove" title="Remove">×</button>`;
    if (presetType) row.querySelector(".verify-doc-type").value = presetType;
    row.querySelector(".verify-doc-type").addEventListener("change", () => {
      updateDocRowLabels();
      renderRequiredVerifyDocs();
    });
    row.querySelector(".verify-doc-file").addEventListener("change",
      renderRequiredVerifyDocs);
    row.querySelector(".verify-doc-remove").addEventListener("click", () => {
      row.remove();
      renderRequiredVerifyDocs();
    });
    $("#verify-doc-rows").appendChild(row);
    updateDocRowLabels();
  }

  function updateDocRowLabels() {
    document.querySelectorAll(".verify-doc-row").forEach((row) => {
      const type = row.querySelector(".verify-doc-type").value;
      const mandatory = isMandatoryDocType(type);
      row.classList.toggle("required", mandatory);
      const tag = row.querySelector(".req-tag.inline");
      if (tag) {
        tag.textContent = mandatory ? "Required" : "Optional";
        tag.classList.toggle("mandatory", mandatory);
      }
    });
  }

  function renderVerifyDemo() {
    const box = $("#verify-demo");
    const docs = state.verifyDemoDocs;
    if (!docs.length) {
      box.classList.add("hidden");
      box.innerHTML = "";
      return;
    }
    const name = state.verifyDemoPerson || $("#verify-name").value || "Demo citizen";
    box.classList.remove("hidden");
    box.innerHTML = `
      <div class="demo-head">
        <div>
          <b>Demo record: ${esc(name)}</b>
          <span class="demo-tag ${esc(state.verifyDemoVariant)}">${esc(state.verifyDemoVariant)}</span>
          <div class="muted">${esc(state.verifyDemoLabel || "Dummy test record")}.
            ${docs.length} generated document(s). This is test data, not a real
            person or certificate.</div>
        </div>
        <button class="btn btn-ghost btn-sm" id="btn-verify-demo-clear" type="button">
          Clear demo data
        </button>
      </div>
      <div class="demo-docs">
        ${docs.map((d, i) => `
          <details class="demo-doc"${state.verifyDemoVariant === "fake" && i === 0 ? " open" : ""}>
            <summary>
              <span><b>${esc(d.filename)}</b>
                <span class="muted">· ${esc(d.doc_type)}${d.mandatory ? " · mandatory" : ""}</span></span>
              <span class="demo-view">View dummy document</span>
            </summary>
            <pre>${esc(d.preview)}</pre>
          </details>`).join("")}
      </div>`;
    $("#btn-verify-demo-clear").addEventListener("click", clearVerifyDemo);
  }

  function clearVerifyDemo() {
    state.verifyDemoDocs = [];
    state.verifyDemoLabel = "";
    state.verifyDemoPerson = "";
    state.verifyDemoVariant = "genuine";
    document.querySelectorAll(".demo-record").forEach((b) => {
      b.classList.toggle("active", b.dataset.variant === "genuine");
    });
    $("#verify-name").value = "";
    $("#verify-email").value = "";
    $("#verify-phone").value = "";
    VERIFY_FIELDS.forEach((f) => {
      const el = $("#v-" + f.key);
      if (!el) return;
      if (el.type === "checkbox") el.checked = false; else el.value = "";
    });
    renderVerifyDemo();
    renderRequiredVerifyDocs();
  }

  async function loadVerifyDemo() {
    const schemeId = $("#verify-scheme").value;
    const variant = state.verifyDemoVariant || "genuine";
    const err = $("#verify-error");
    if (!schemeId) { err.textContent = "Choose a scheme first."; return; }
    const cards = Array.from(document.querySelectorAll(".demo-record"));
    cards.forEach((b) => { b.disabled = true; });
    try {
      const data = await api("/api/verify-documents/demo?scheme_id=" +
        encodeURIComponent(schemeId) + "&variant=" + encodeURIComponent(variant));
      state.verifyDemoLabel = data.label || "";
      state.verifyDemoPerson = data.full_name || "";
      $("#verify-name").value = data.full_name || "";
      $("#verify-email").value = data.email || "";
      $("#verify-phone").value = data.phone || "";
      VERIFY_FIELDS.forEach((f) => {
        const el = $("#v-" + f.key);
        if (!el) return;
        if (el.type === "checkbox") el.checked = false; else el.value = "";
      });
      Object.entries(data.applicant || {}).forEach(([key, value]) => {
        const el = $("#v-" + key);
        if (!el) return;
        if (el.type === "checkbox") el.checked = value === true;
        else if (value != null && typeof value !== "object") el.value = value;
      });
      state.verifyDemoDocs = (data.documents || []).map((d) => ({
        filename: d.filename,
        doc_type: d.doc_type,
        content_b64: d.content_b64,
        preview: d.preview,
        mandatory: d.mandatory,
      }));
      err.textContent = "";
      renderVerifyDemo();
      renderRequiredVerifyDocs();
    } catch (ex) {
      let message = String(ex.message || ex);
      try { message = JSON.parse(message).detail || message; } catch (_) {}
      err.textContent = message;
    } finally {
      cards.forEach((b) => { b.disabled = false; });
    }
  }

  function initVerifyPage() {
    renderFieldSet($("#verify-fields"), VERIFY_FIELDS, "v-");
    $("#verify-scheme").addEventListener("change", onVerifySchemeChange);
    $("#btn-add-verify-doc").addEventListener("click", () => addVerifyDocRow());
    $("#btn-verify-docs").addEventListener("click", runVerifyDocuments);
    document.querySelectorAll(".demo-record").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.verifyDemoVariant = btn.dataset.variant || "genuine";
        document.querySelectorAll(".demo-record").forEach((b) => {
          b.classList.toggle("active", b === btn);
        });
        loadVerifyDemo();
      });
    });
    rebuildVerifyRows();
    renderVerifyDemo();
  }

  function fileToBase64(file) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => {
        const result = String(reader.result || "");
        resolve(result.includes(",") ? result.split(",", 2)[1] : result);
      };
      reader.onerror = () => reject(reader.error || new Error("File read failed"));
      reader.readAsDataURL(file);
    });
  }

  async function runVerifyDocuments() {
    const schemeId = $("#verify-scheme").value;
    const fullName = $("#verify-name").value.trim();
    const email = $("#verify-email").value.trim();
    const err = $("#verify-error");
    err.textContent = "";
    if (!schemeId) { err.textContent = "Choose a scheme first."; return; }
    if (!fullName) { err.textContent = "Enter the citizen's full name."; return; }

    const rows = Array.from(document.querySelectorAll(".verify-doc-row"));
    const picked = rows.map((row) => ({
      row,
      file: row.querySelector(".verify-doc-file").files[0],
      docType: row.querySelector(".verify-doc-type").value,
    })).filter((x) => x.file);
    const pickedTypes = new Set(picked.map((x) => x.docType));
    const demoDocs = state.verifyDemoDocs
      .filter((d) => !pickedTypes.has(d.doc_type))
      .map((d) => ({
        filename: d.filename,
        doc_type: d.doc_type,
        content_b64: d.content_b64,
      }));
    if (!picked.length && !demoDocs.length) {
      err.textContent = "Attach at least one document to verify, or click “Load demo case”.";
      return;
    }
    const oversize = picked.find((x) => x.file.size > 6 * 1024 * 1024);
    if (oversize) {
      err.textContent = `"${oversize.file.name}" is larger than 6 MB.`;
      return;
    }

    const btn = $("#btn-verify-docs");
    btn.disabled = true;
    const oldLabel = btn.textContent;
    btn.textContent = "Verifying documents…";
    try {
      const uploaded = await Promise.all(picked.map(async (x) => ({
        filename: x.file.name,
        doc_type: x.docType,
        content_b64: await fileToBase64(x.file),
      })));
      const documents = demoDocs.concat(uploaded);
      const payload = {
        scheme_id: schemeId,
        full_name: fullName,
        email,
        phone: $("#verify-phone").value.trim(),
        applicant: collectFieldSet("v-", VERIFY_FIELDS),
        documents,
        send_notice: $("#verify-send-notice").checked,
      };
      const result = await api("/api/verify-documents", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      renderVerifyResult(result);
      const resultCard = $("#verify-result");
      if (resultCard) resultCard.scrollIntoView({ behavior: "smooth", block: "start" });
    } catch (ex) {
      let message = String(ex.message || ex);
      try {
        const parsed = JSON.parse(message);
        message = parsed.detail || message;
      } catch (_) { /* not JSON */ }
      err.textContent = message;
    } finally {
      btn.disabled = false;
      btn.textContent = oldLabel;
    }
  }

  function decisionClass(decision) {
    if (decision === "eligible") return "eligible";
    if (decision === "ineligible") return "ineligible";
    return "needs-info";
  }

  function renderVerifyResult(data) {
    const r = data.report;
    const audit = data.audit || {};
    const v = audit.verdict || {};
    const color = VERIFY_STATUS_COLOR[r.status] || "var(--navy)";
    const degree = Math.max(0, Math.min(100, r.overall_score)) * 3.6;
    const statusText = {
      genuine: "Documents look genuine",
      suspicious: "Manual review required",
      fake: "Fake / could not be authenticated",
    }[r.status] || r.status;

    const docCards = r.documents.map((d) => {
      const dcolor = VERIFY_STATUS_COLOR[d.status] || "var(--navy)";
      const checks = d.checks.map((c) => {
        const icon = c.status === "pass" ? "✓"
          : c.status === "fail" ? "✕" : "•";
        return `<li class="check ${esc(c.status)}"><span class="check-icon">${icon}</span>
          <span><b>${esc(c.label)}</b><br><span class="muted">${esc(c.detail)}</span></span></li>`;
      }).join("");
      const excerpt = d.text_excerpt
        ? `<details class="doc-det"><summary>Extracted text preview</summary>
             <pre>${esc(d.text_excerpt)}</pre></details>` : "";
      const note = d.note
        ? `<div class="flag red">${esc(d.note)}</div>` : "";
      return `<div class="doc-report">
        <div class="doc-report-head">
          <div><div class="doc-name">${esc(d.filename)}</div>
            <div class="muted">${esc(d.doc_type || "Document")} · ${esc(d.kind)}
              · ${(d.size_bytes / 1024).toFixed(1)} KB</div></div>
          <div class="doc-score ${esc(d.status)}">${d.score}%</div>
        </div>
        <div class="score-bar"><span style="width:${Math.max(2, d.score)}%;
          background:${dcolor}"></span></div>
        <div class="doc-status ${esc(d.status)}">${esc(d.status_label)}</div>
        ${note}
        <ul class="check-list">${checks}</ul>
        ${excerpt}
      </div>`;
    }).join("");

    const missing = (audit.missing_documents || []).map((m) =>
      `<li>${esc(m)}</li>`).join("");
    const flags = (audit.integrity_flags || []).map((f) =>
      `<div class="flag ${f.severity === "high" ? "red" : ""}">
        [${esc(f.severity)}] ${esc(f.detail)}</div>`).join("");

    let noticeHtml = `<div class="verify-ok">No government notice was issued —
      no fake document was detected and the applicant is eligible.</div>`;
    if (data.notice) {
      const del = data.delivery;
      let deliveryText = "Notice generated (email delivery was not requested).";
      let deliveryClass = "";
      if (del) {
        if (del.sent) {
          deliveryText = `Notice emailed to ${del.to}.`;
          deliveryClass = "pass";
        } else if (del.error) {
          deliveryText = `Notice generated but not delivered: ${del.error}`;
          deliveryClass = "fail";
        } else if (del.dry_run && del.outbox_path) {
          deliveryText = `SMTP is not configured; notice saved to the dry-run outbox (${del.outbox_path}).`;
          deliveryClass = "neutral";
        }
      }
      noticeHtml = `<div class="notice-box verify-notice">
        <div class="notice-head">
          <div><b>${esc(data.notice.subject)}</b>
            <div class="muted">To: ${esc(data.notice.recipient || "—")}
              · Authority: ${esc(data.notice.authority)}</div></div>
          <span class="pill ${data.notice.fake ? "pill-off" : "pill-warn"}">
            ${data.notice.fake ? "Fake document" : "Not eligible"}</span>
        </div>
        <div class="delivery-line ${deliveryClass}">${esc(deliveryText)}</div>
        <pre class="letter">${esc(data.notice.body_text)}</pre>
      </div>`;
    }

    $("#verify-result").innerHTML = `
      <div class="verify-hero">
        <div class="score-ring" style="background:conic-gradient(${color} ${degree}deg, var(--line) 0)">
          <div class="score-inner"><span>${r.overall_score}</span><small>%</small></div>
        </div>
        <div class="verify-hero-text">
          <div class="muted">Citizen: ${esc((data.citizen && data.citizen.full_name) || $("#verify-name").value || "—")}
            ${state.verifyDemoLabel ? `· ${esc(state.verifyDemoLabel)}` : ""}</div>
          <h3>${esc(data.scheme.name)}</h3>
          <div class="verify-status ${esc(r.status)}">${esc(statusText)}</div>
          <div class="muted">${r.document_count} document(s) checked ·
            ${r.fake_count} fake · ${r.suspicious_count} suspicious
            ${r.integrity_penalty ? ` · ${r.integrity_penalty} pt consistency penalty` : ""}</div>
        </div>
      </div>

      <div class="section-label">Eligibility verdict</div>
      <div class="verdict-card ${decisionClass(v.decision)}">
        <span class="badge-${decisionClass(v.decision)}">${esc((v.decision || "unknown").toUpperCase())}</span>
        <p>${esc(v.explanation || "No explanation returned.")}</p>
        ${missing ? `<div class="section-label">Missing documents</div><ul>${missing}</ul>` : ""}
        ${flags ? `<div class="flags" style="margin-top:8px">${flags}</div>` : ""}
      </div>

      <div class="section-label">Document-by-document results</div>
      ${docCards}

      <div class="section-label">Government notice</div>
      ${noticeHtml}`;
  }

  // ==================== MANUAL DOCUMENT VERIFICATION ======================
  function initManualPage() {
    $("#btn-manual-verify").addEventListener("click", runManualVerify);
  }

  async function runManualVerify() {
    const err = $("#manual-error");
    err.textContent = "";
    const payload = {
      full_name: $("#manual-name").value.trim(),
      doc_type: $("#manual-doc-type").value,
      issuer: $("#manual-issuer").value.trim(),
      doc_number: $("#manual-doc-number").value.trim(),
      issue_date: $("#manual-issue-date").value,
      content_text: $("#manual-text").value.trim(),
    };
    if (!payload.content_text && !payload.issuer) {
      err.textContent = "Enter the document text or at least the issuing authority.";
      return;
    }

    const btn = $("#btn-manual-verify");
    btn.disabled = true;
    const oldLabel = btn.textContent;
    btn.textContent = "Checking document…";
    try {
      const report = await api("/api/verify-manual-document", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      renderManualResult(report);
      const card = $("#manual-result");
      if (card) card.scrollIntoView({ behavior: "smooth", block: "start" });
    } catch (ex) {
      let message = String(ex.message || ex);
      try { message = JSON.parse(message).detail || message; } catch (_) {}
      err.textContent = message;
    } finally {
      btn.disabled = false;
      btn.textContent = oldLabel;
    }
  }

  function renderManualResult(report) {
    const color = VERIFY_STATUS_COLOR[report.status] || "var(--navy)";
    const degree = Math.max(0, Math.min(100, report.score)) * 3.6;
    const statusText = {
      genuine: "Document looks genuine",
      suspicious: "Manual review required",
      fake: "Fake / could not be authenticated",
    }[report.status] || report.status;
    const meta = report.metadata || {};

    const checks = report.checks.map((c) => {
      const icon = c.status === "pass" ? "✓"
        : c.status === "fail" ? "✕" : "•";
      return `<li class="check ${esc(c.status)}"><span class="check-icon">${icon}</span>
        <span><b>${esc(c.label)}</b><br><span class="muted">${esc(c.detail)}</span></span></li>`;
    }).join("");

    const metaLines = [
      ["Document type", report.doc_type || "—"],
      ["Issuing authority", meta.issuer || "—"],
      ["Reference number", meta.doc_number || "—"],
      ["Issue date", meta.issue_date || "—"],
    ].map(([k, v]) => `<div class="meta-line"><span>${esc(k)}</span>
      <b>${esc(v)}</b></div>`).join("");

    const excerpt = report.text_excerpt
      ? `<details class="doc-det"><summary>Entered text preview</summary>
           <pre>${esc(report.text_excerpt)}</pre></details>` : "";

    $("#manual-result").innerHTML = `
      <div class="verify-hero">
        <div class="score-ring" style="background:conic-gradient(${color} ${degree}deg, var(--line) 0)">
          <div class="score-inner"><span>${report.score}</span><small>%</small></div>
        </div>
        <div class="verify-hero-text">
          <div class="muted">${esc(report.doc_type || "Document")} · manual entry</div>
          <h3>Document Verification Accuracy</h3>
          <div class="verify-status ${esc(report.status)}">${esc(statusText)}</div>
          <div class="muted">${report.checks.length} check(s) · ${report.size_bytes} characters entered</div>
        </div>
      </div>

      <div class="section-label">Entered details</div>
      <div class="verify-meta-grid">${metaLines}</div>

      <div class="section-label">Check breakdown</div>
      <div class="doc-report">
        <div class="doc-report-head">
          <div><div class="doc-name">${esc(report.filename)}</div>
            <div class="muted">${esc(report.doc_type || "Document")} · manual</div></div>
          <div class="doc-score ${esc(report.status)}">${report.score}%</div>
        </div>
        <div class="score-bar"><span style="width:${Math.max(2, report.score)}%;
          background:${color}"></span></div>
        <div class="doc-status ${esc(report.status)}">${esc(report.status_label)}</div>
        <ul class="check-list">${checks}</ul>
        ${excerpt}
      </div>`;
  }

  // ============================== BOOTSTRAP ================================
  async function loadFullSchemes() {
    await Promise.all(state.schemes.map(async (s) => {
      state.fullSchemes[s.scheme_id] = await api("/api/schemes/" + s.scheme_id);
    }));
  }

  function fillSchemeSelects() {
    const options = state.schemes.map((s) =>
      `<option value="${esc(s.scheme_id)}">${esc(s.name)}</option>`).join("");
    $("#audit-scheme").innerHTML = options;
    $("#verify-scheme").innerHTML = options;
    $("#bench-scheme").innerHTML = `<option value="">All schemes</option>` + options;
    $("#appeal-scheme").innerHTML = options;
    $("#mail-scheme").innerHTML = `<option value="">No scheme</option>` + options;
    $("#notice-scheme").innerHTML = options;
    $("#sandbox-scheme").innerHTML = options;
    $("#report-scheme").innerHTML = options;
  }

  async function updateLlmPill() {
    try {
      const data = await api("/api/health");
      const ok = data.llm && data.llm.available;
      const pill = $("#llm-pill");
      pill.textContent = ok ? "LLM: Ollama ready" : "LLM: offline (deterministic mode)";
      pill.className = "pill " + (ok ? "pill-ok" : "pill-off");
    } catch (_) { /* ignore */ }
  }

  async function init() {
    renderApplicantFields();
    renderPipeline();
    renderDummyDashboard();
    // navigation
    document.querySelectorAll(".nav-item").forEach((b) =>
      b.addEventListener("click", () => {
        if (!b.dataset.page) return;
        showPage(b.dataset.page);
        if (b.dataset.page === "data") renderDataAnalysis();
      }));
    $("#btn-refresh").addEventListener("click", () => refreshAll());
    $("#btn-quick-benchmark").addEventListener("click", runQuickBenchmark);
    $("#btn-accuracy-report").addEventListener("click", generateReport);
    $("#btn-leaderboard").addEventListener("click", loadLeaderboard);
    $("#btn-open-verify").addEventListener("click", () => showPage("verify"));
    $("#btn-audit").addEventListener("click", runAudit);
    $("#audit-scheme").addEventListener("change", onSchemeChange);
    $("#sample-case").addEventListener("change", (e) => {
      if (e.target.value !== "") applySampleCase(Number(e.target.value));
    });
    $("#btn-run-benchmark").addEventListener("click", runBenchmarkPage);
    $("#btn-run-ablation").addEventListener("click", runAblation);
    $("#sandbox-scheme").addEventListener("change", loadSandboxFields);
    $("#sandbox-mode").addEventListener("change", onSandboxModeChange);
    $("#sandbox-field").addEventListener("change", onSandboxFieldChange);
    $("#btn-run-sandbox").addEventListener("click", runSandbox);
    $("#btn-run-sandbox-doc").addEventListener("click", runSandboxDoc);
    $("#appeal-scheme").addEventListener("change", renderAppealHierarchy);
    $("#btn-sync-replies").addEventListener("click", syncReplies);
    const vbSynchronise = $("#vb-synchronise");
    if (vbSynchronise) vbSynchronise.addEventListener("click", syncReplies);
    $("#btn-load-appeals").addEventListener("click", loadAppealRegister);
    $("#notice-channel").addEventListener("change", onNoticeChannelChange);
    $("#btn-notice-send").addEventListener("click", sendCaseNotice);
    $("#btn-mail-draft").addEventListener("click", draftManualEmail);
    $("#btn-mail-send").addEventListener("click", sendManualEmail);
    $("#btn-email-save").addEventListener("click", saveEmailSettings);
    $("#btn-email-test").addEventListener("click", testEmailConnection);
    $("#btn-report-generate").addEventListener("click", renderDailyReport);
    $("#btn-report-dummy").addEventListener("click", loadDummyReport);
    $("#btn-report-download").addEventListener("click", downloadReportCsv);
    $("#btn-report-analysis").addEventListener("click", () => { renderDataAnalysis(); showPage("data"); });
    $("#btn-data-refresh").addEventListener("click", renderDataAnalysis);
    const btnDataDocx = $("#btn-data-docx");
    if (btnDataDocx) btnDataDocx.addEventListener("click", downloadDataDocx);
    const btnDataEmail = $("#btn-data-email-docx");
    if (btnDataEmail) btnDataEmail.addEventListener("click", emailDataDocx);
    let dataResizeTimer = null;
    window.addEventListener("resize", () => {
      clearTimeout(dataResizeTimer);
      dataResizeTimer = setTimeout(() => {
        const page = $("#page-data");
        if (page && page.classList.contains("active")) drawDataCharts(reportValues());
      }, 150);
    });
    $("#btn-report-email").addEventListener("click", sendReportEmail);
    $("#btn-report-notice").addEventListener("click", sendReportNotice);
    const reportDate = $("#report-date");
    if (reportDate && !reportDate.value) reportDate.value = new Date().toISOString().slice(0, 10);
    [
      "report-total", "report-eligible", "report-not-eligible", "report-received",
      "report-traced", "report-sanctioned", "report-amount-per", "report-last-year-eligible",
      "report-last-year-sanctioned", "report-scheme", "report-date",
    ].forEach((id) => {
      const el = document.getElementById(id);
      if (el) el.addEventListener("input", renderDataAnalysis);
      if (el) el.addEventListener("change", renderDataAnalysis);
    });

    try {
      state.stats = await api("/api/stats");
      const schemeData = await api("/api/schemes");
      state.schemes = schemeData.schemes;
      renderStats();
      fillSchemeSelects();
      await loadFullSchemes();
      initVerifyPage();
      initManualPage();
      renderSchemeGrid();
      await loadSandboxFields();
      await loadSampleCases();
      onSchemeChange();
      renderAppealHierarchy();
      updateLlmPill();
      updateNotifyStatus();
      updateMessageStatus();
      onNoticeChannelChange();
      loadAppealRegister();
      loadEmailSettings();
    } catch (err) {
      renderDummyStats();
      $("#metrics-run-note").textContent = "Sample preview (backend offline)";
    }
  }

  async function refreshAll() {
    updateLlmPill();
    state.stats = await api("/api/stats");
    renderStats();
  }

  /* ---------------------- login gate ---------------------- */
  const TOKEN_KEY = "yb_token";
  let booted = false;
  let currentUser = null;
  let pendingPhoto = null;

  function setText(sel, value) {
    const el = $(sel);
    if (el) el.textContent = value;
  }

  function photoKey(username) {
    return "yb_profile_photo_" + username;
  }

  function storedPhoto() {
    try {
      return currentUser ? localStorage.getItem(photoKey(currentUser.username)) : null;
    } catch (e) {
      return null;
    }
  }

  function applyPhoto() {
    const src = pendingPhoto !== null ? pendingPhoto || null : storedPhoto();
    const chipImg = $("#dash-photo");
    if (chipImg) { chipImg.hidden = !src; chipImg.src = src || ""; }
    const modalImg = $("#prof-photo-img");
    if (modalImg) { modalImg.hidden = !src; modalImg.src = src || ""; }
    const ini = $("#prof-avatar-initials");
    if (ini) ini.style.visibility = src ? "hidden" : "visible";
  }

  function showGate() {
    $("#auth-gate").classList.remove("hidden");
    currentUser = null;
    pendingPhoto = null;
    setText("#dash-user", "Citizen Welfare Audit Portal");
    setText("#dash-role", "Click YojanaBench to open profile");
    setText("#dash-avatar", "YB");
    applyPhoto();
  }

  function hideGate(user) {
    $("#auth-gate").classList.add("hidden");
    currentUser = user;
    const name = (user && (user.name || user.username)) || "User";
    const role = (user && user.role) || "";
    setText("#dash-user", name);
    setText("#dash-role", role ? role + " · Click to edit profile" : "Click YojanaBench to open profile");
    setText("#dash-avatar", String(name).trim().charAt(0).toUpperCase() || "YB");
    applyPhoto();
  }

  function openProfileModal() {
    if (!currentUser) return;
    const nameEl = $("#prof-name");
    if (nameEl) nameEl.value = currentUser.name || "";
    const emailEl = $("#prof-email");
    if (emailEl) emailEl.value = currentUser.email || "";
    const phoneEl = $("#prof-phone");
    if (phoneEl) phoneEl.value = currentUser.phone || "";
    setText("#prof-username", currentUser.username || "—");
    setText("#prof-role-val", currentUser.role || "—");
    setText("#prof-beneficiary", currentUser.beneficiary_id || "—");
    setText("#prof-avatar-initials",
      String(currentUser.name || currentUser.username || "U").trim().charAt(0).toUpperCase() || "U");
    const cur = $("#prof-cur-pass");
    const nxt = $("#prof-new-pass");
    const err = $("#prof-error");
    if (cur) cur.value = "";
    if (nxt) nxt.value = "";
    if (err) err.textContent = "";
    const okMsg = $("#prof-success");
    if (okMsg) okMsg.hidden = true;
    pendingPhoto = null;
    applyPhoto();
    const modal = $("#profile-modal");
    if (modal) modal.hidden = false;
    if (nameEl) nameEl.focus();
  }

  function closeProfileModal() {
    const modal = $("#profile-modal");
    if (modal) modal.hidden = true;
    pendingPhoto = null;
    applyPhoto();
  }

  function onPhotoChosen(file) {
    if (!file) return;
    const reader = new FileReader();
    reader.onload = function () {
      const img = new Image();
      img.onload = function () {
        const size = 160;
        const canvas = document.createElement("canvas");
        canvas.width = size;
        canvas.height = size;
        const ctx = canvas.getContext("2d");
        const side = Math.min(img.width, img.height);
        ctx.drawImage(img, (img.width - side) / 2, (img.height - side) / 2, side, side, 0, 0, size, size);
        pendingPhoto = canvas.toDataURL("image/jpeg", 0.85);
        applyPhoto();
      };
      img.src = reader.result;
    };
    reader.readAsDataURL(file);
  }

  async function authJson(path, options) {
    const token = localStorage.getItem(TOKEN_KEY) || "";
    const opts = Object.assign({}, options || {});
    opts.headers = Object.assign(
      { "Content-Type": "application/json", Authorization: "Bearer " + token },
      (options && options.headers) || {});
    const resp = await fetch(path, opts);
    let data = {};
    try { data = await resp.json(); } catch (e) { data = {}; }
    if (!resp.ok) {
      const msg = data && typeof data.detail === "string"
        ? data.detail : "Request failed (" + resp.status + ")";
      throw new Error(msg);
    }
    return data;
  }

  async function saveProfile() {
    if (!currentUser) return;
    const err = $("#prof-error");
    if (err) err.textContent = "";
    const name = ($("#prof-name") || {}).value ? $("#prof-name").value.trim() : "";
    const email = ($("#prof-email") || {}).value ? $("#prof-email").value.trim() : "";
    const phone = ($("#prof-phone") || {}).value ? $("#prof-phone").value.trim() : "";
    const curPass = ($("#prof-cur-pass") || {}).value || "";
    const newPass = ($("#prof-new-pass") || {}).value || "";
    if (!name) { err.textContent = "Full name cannot be empty."; return; }
    if (email && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) {
      err.textContent = "Enter a valid email address."; return;
    }
    if (phone && phone.replace(/\D/g, "").length < 10) {
      err.textContent = "Enter a valid mobile number (at least 10 digits)."; return;
    }
    if (newPass) {
      if (!curPass) { err.textContent = "Enter your current password to set a new one."; return; }
      if (newPass.length < 6) { err.textContent = "New password must be at least 6 characters."; return; }
    }
    const btn = $("#btn-save-profile");
    if (btn) { btn.disabled = true; btn.textContent = "Saving…"; }
    try {
      const data = await authJson("/api/auth/me", {
        method: "PUT",
        body: JSON.stringify({ name: name, email: email, phone: phone }),
      });
      if (data.user) currentUser = data.user;
      if (data.token) localStorage.setItem(TOKEN_KEY, data.token);
      if (newPass) {
        const pdata = await authJson("/api/auth/change-password", {
          method: "POST",
          body: JSON.stringify({ current_password: curPass, new_password: newPass }),
        });
        if (pdata.user) currentUser = pdata.user;
        if (pdata.token) localStorage.setItem(TOKEN_KEY, pdata.token);
      }
      if (pendingPhoto !== null) {
        try {
          if (pendingPhoto) localStorage.setItem(photoKey(currentUser.username), pendingPhoto);
          else localStorage.removeItem(photoKey(currentUser.username));
        } catch (e) { void e; }
        pendingPhoto = null;
      }
      hideGate(currentUser);
      const okMsg = $("#prof-success");
      if (okMsg) {
        okMsg.hidden = false;
        setTimeout(function () { okMsg.hidden = true; closeProfileModal(); }, 900);
      } else {
        closeProfileModal();
      }
    } catch (e) {
      err.textContent = e.message;
    } finally {
      if (btn) { btn.disabled = false; btn.textContent = "Save profile"; }
    }
  }

  function initOnce() {
    if (booted) return;
    booted = true;
    init();
  }

  async function gateLogin() {
    const username = $("#gate-user").value.trim();
    const password = $("#gate-pass").value;
    $("#gate-error").textContent = "";
    if (!username || !password) {
      $("#gate-error").textContent = "Enter username and password.";
      return;
    }
    try {
      const resp = await fetch("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
      });
      if (!resp.ok) throw new Error("Invalid username or password");
      const data = await resp.json();
      localStorage.setItem(TOKEN_KEY, data.token);
      sessionStorage.setItem("yb_dash_auth", "1");
      hideGate(data.user);
      initOnce();
    } catch (err) {
      $("#gate-error").textContent = err.message;
    }
  }

  async function boot() {
    $("#gate-login").addEventListener("click", gateLogin);
    $("#gate-pass").addEventListener("keydown", (e) => { if (e.key === "Enter") gateLogin(); });
    $("#btn-dash-logout").addEventListener("click", () => {
      localStorage.removeItem(TOKEN_KEY);
      sessionStorage.removeItem("yb_dash_auth");
      location.reload();
    });
    const brandBtn = $("#btn-brand-profile");
    if (brandBtn) brandBtn.addEventListener("click", openProfileModal);
    window.addEventListener("yb-theme-changed", () => {
      const page = $("#page-data");
      if (page && page.classList.contains("active")) drawDataCharts(reportValues());
    });
    const saveBtn = $("#btn-save-profile");
    if (saveBtn) saveBtn.addEventListener("click", saveProfile);
    const cancelBtn = $("#btn-cancel-profile");
    if (cancelBtn) cancelBtn.addEventListener("click", closeProfileModal);
    const closeBtn = $("#btn-close-profile");
    if (closeBtn) closeBtn.addEventListener("click", closeProfileModal);
    const photoInput = $("#prof-photo-input");
    if (photoInput) photoInput.addEventListener("change", () => {
      onPhotoChosen(photoInput.files && photoInput.files[0]);
      photoInput.value = "";
    });
    const removeBtn = $("#btn-remove-photo");
    if (removeBtn) removeBtn.addEventListener("click", () => {
      pendingPhoto = "";
      applyPhoto();
    });
    const backdrop = $("#profile-modal");
    if (backdrop) backdrop.addEventListener("click", (e) => {
      if (e.target === backdrop) closeProfileModal();
    });
    document.addEventListener("keydown", (e) => {
      const modal = $("#profile-modal");
      const modalOpen = modal && !modal.hidden;
      if (e.key === "Escape") { closeProfileModal(); }
      if (e.key === "Enter" && modalOpen && e.target && e.target.tagName === "INPUT") {
        e.preventDefault();
        saveProfile();
      }
    });
    const token = localStorage.getItem(TOKEN_KEY);
    const sameTab = sessionStorage.getItem("yb_dash_auth") === "1";
    if (!token || !sameTab) { showGate(); return; }
    try {
      const resp = await fetch("/api/auth/me", { headers: { Authorization: "Bearer " + token } });
      if (!resp.ok) throw new Error("session expired");
      const user = await resp.json();
      hideGate(user);
      initOnce();
    } catch (_) {
      localStorage.removeItem(TOKEN_KEY);
      sessionStorage.removeItem("yb_dash_auth");
      showGate();
    }
  }

  document.addEventListener("DOMContentLoaded", boot);
})();
