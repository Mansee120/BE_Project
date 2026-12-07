import glob
import html
import json
import os
import urllib.parse
from collections import Counter

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    LongTable, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "Dataset_Used.pdf")
COPY = os.path.join(ROOT, "publish research paper", "Dataset_Used.pdf")

NAVY = colors.HexColor("#12355b")
ACCENT = colors.HexColor("#b42318")
INK = colors.HexColor("#1f2937")
MUTED = colors.HexColor("#5b6575")
LINE = colors.HexColor("#cbd5e1")
ALT = colors.HexColor("#f3f6fa")
NOTE = colors.HexColor("#fff7e6")
WHITE = colors.white

styles = getSampleStyleSheet()
TITLE = ParagraphStyle("Title", parent=styles["Title"], fontName="Helvetica-Bold",
                       fontSize=20, leading=24, textColor=NAVY, alignment=TA_CENTER,
                       spaceAfter=4)
SUBTITLE = ParagraphStyle("Subtitle", parent=styles["Normal"], fontName="Helvetica",
                          fontSize=10.5, leading=14, textColor=MUTED,
                          alignment=TA_CENTER, spaceAfter=2)
META = ParagraphStyle("Meta", parent=styles["Normal"], fontName="Helvetica",
                      fontSize=8.5, leading=11, textColor=MUTED,
                      alignment=TA_CENTER, spaceAfter=10)
H1 = ParagraphStyle("H1", parent=styles["Heading1"], fontName="Helvetica-Bold",
                    fontSize=13.5, leading=17, textColor=NAVY,
                    spaceBefore=12, spaceAfter=6)
H2 = ParagraphStyle("H2", parent=styles["Heading2"], fontName="Helvetica-Bold",
                    fontSize=10.8, leading=14, textColor=ACCENT,
                    spaceBefore=8, spaceAfter=4)
BODY = ParagraphStyle("Body", parent=styles["BodyText"], fontName="Helvetica",
                      fontSize=9.5, leading=13.2, textColor=INK,
                      alignment=TA_JUSTIFY, spaceAfter=5)
BULLET = ParagraphStyle("Bullet", parent=BODY, alignment=TA_LEFT, spaceAfter=2)
CELL = ParagraphStyle("Cell", parent=styles["Normal"], fontName="Helvetica",
                      fontSize=7.6, leading=9.6, textColor=INK)
CELLB = ParagraphStyle("CellB", parent=CELL, fontName="Helvetica-Bold")
HEAD = ParagraphStyle("Head", parent=CELL, fontName="Helvetica-Bold",
                      textColor=WHITE, fontSize=7.7, leading=9.6)
SMALL = ParagraphStyle("Small", parent=BODY, fontSize=8.2, leading=10.8,
                       textColor=MUTED)
NOTE_BODY = ParagraphStyle("NoteBody", parent=BODY, fontSize=8.6, leading=11.5,
                           textColor=INK)


def esc(text):
    return html.escape(str(text), quote=False)


def esc_attr(text):
    return html.escape(str(text), quote=True)


def link(text, url, style=CELL):
    return Paragraph(
        '<link href="%s" color="#0b57d0">%s</link>' % (esc_attr(url), esc(text)),
        style,
    )


def scholar(query):
    return "https://scholar.google.com/scholar?q=" + urllib.parse.quote_plus(query)


def pib(query):
    return "https://www.google.com/search?q=" + urllib.parse.quote_plus(
        "site:pib.gov.in " + query
    )


def myscheme(name):
    return "https://www.myscheme.gov.in/search?q=" + urllib.parse.quote_plus(name)


OFFICIAL = {
    "PDS-NFSA-2023": ("nfsa.gov.in", "https://nfsa.gov.in/"),
    "PMKISAN-2023": ("pmkisan.gov.in", "https://pmkisan.gov.in/"),
    "PMS-SC-2023": ("scholarships.gov.in", "https://scholarships.gov.in/"),
    "NSP-PREMATRIC-2023": ("scholarships.gov.in", "https://scholarships.gov.in/"),
    "MGNREGA-2023": ("nrega.nic.in", "https://nrega.nic.in/"),
    "PMUY-2023": ("pmuy.gov.in", "https://www.pmuy.gov.in/"),
    "PMSBY-2023": ("jansuraksha.gov.in", "https://www.jansuraksha.gov.in/"),
    "PMJJBY-2023": ("jansuraksha.gov.in", "https://www.jansuraksha.gov.in/"),
    "APY-2023": ("pfrda.org.in", "https://www.pfrda.org.in/"),
    "PMMVY-2023": ("pmmvy.wcd.gov.in", "https://pmmvy.wcd.gov.in/"),
    "PMJDY-2023": ("pmjdy.gov.in", "https://pmjdy.gov.in/"),
    "PMFBY-2023": ("pmfby.gov.in", "https://pmfby.gov.in/"),
    "KCC-2023": ("nabard.org", "https://www.nabard.org/"),
    "PMKUSUM-2023": ("pmkusum.mnre.gov.in", "https://pmkusum.mnre.gov.in/"),
    "PMAYU-2023": ("pmaymis.gov.in", "https://pmaymis.gov.in/"),
    "SBMG-2023": ("swachhbharatmission.ddws.gov.in", "https://swachhbharatmission.ddws.gov.in/"),
    "JJM-2023": ("jaljeevanmission.gov.in", "https://jaljeevanmission.gov.in/"),
    "MDM-2023": ("pmposhan.education.gov.in", "https://pmposhan.education.gov.in/"),
    "SVA-2023": ("pmsvanidhi.mohua.gov.in", "https://pmsvanidhi.mohua.gov.in/"),
    "MUDRA-2023": ("mudra.org.in", "https://www.mudra.org.in/"),
    "SUI-2023": ("standupmitra.in", "https://www.standupmitra.in/"),
    "PMVK-2023": ("pmvishwakarma.gov.in", "https://pmvishwakarma.gov.in/"),
    "ESRAM-2023": ("eshram.gov.in", "https://eshram.gov.in/"),
    "PMKMY-2023": ("pmkmy.gov.in", "https://pmkmy.gov.in/"),
    "PMFME-2023": ("pmfme.mofpi.gov.in", "https://pmfme.mofpi.gov.in/"),
}


def load_data():
    schemes = []
    for path in glob.glob(os.path.join(ROOT, "data", "schemes", "*.json")):
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        schemes.append(d)
    schemes.sort(key=lambda d: (d.get("category", ""), d.get("name", "")))
    with open(os.path.join(ROOT, "data", "qa", "qa_benchmark.json"), encoding="utf-8") as f:
        qa = json.load(f)["items"]
    cases = len(glob.glob(os.path.join(ROOT, "data", "cases", "*.json")))
    guidelines = len(glob.glob(os.path.join(ROOT, "data", "guidelines", "*.txt")))
    agent_dirs = sorted({
        os.path.basename(os.path.dirname(os.path.dirname(p)))
        for p in glob.glob(os.path.join(ROOT, "dataset", "*", "*", "dataset.json"))
    })
    return schemes, qa, cases, guidelines, agent_dirs


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.4)
    canvas.line(2.0 * cm, 1.35 * cm, A4[0] - 2.0 * cm, 1.35 * cm)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(2.0 * cm, 0.85 * cm, "YojanaBench - Dataset Used and Project Objective")
    canvas.drawRightString(A4[0] - 2.0 * cm, 0.85 * cm, "Page %d" % doc.page)
    canvas.restoreState()


def note_box(text):
    table = Table([[Paragraph(text, NOTE_BODY)]], colWidths=[17.0 * cm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NOTE),
        ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#f0c36d")),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return table


def build():
    schemes, qa, cases, guidelines, agent_dirs = load_data()
    cats = Counter(s.get("category", "") for s in schemes)
    clauses = sum(len(s.get("eligibility_clauses", [])) for s in schemes)
    rules = sum(len(s.get("entitlement_rules", [])) for s in schemes)
    docs = sum(len(s.get("required_documents", [])) for s in schemes)
    appeals = sum(len(s.get("appeal_hierarchy", [])) for s in schemes)
    qa_cats = Counter(i.get("category", "") for i in qa)
    edge = sum(1 for i in qa if i.get("edge_case"))
    counterfactual = sum(1 for i in qa if i.get("counterfactual_of"))

    story = []
    story.append(Paragraph("Dataset Used and Project Objective", TITLE))
    story.append(Paragraph(
        "YojanaBench: An Open Benchmark for Auditable Welfare-Scheme Decision Reasoning",
        SUBTITLE,
    ))
    story.append(Paragraph(
        "B.E. Project - Department of Artificial Intelligence and Machine Learning<br/>"
        "Alard College of Engineering and Management, Pune, Maharashtra, India",
        META,
    ))

    story.append(Paragraph("1. Project Objective", H1))
    story.append(Paragraph(
        "The objective of YojanaBench is to make welfare-scheme decisions reproducible, "
        "auditable and traceable. The system converts Indian welfare-scheme rules into a "
        "clause-addressable knowledge base, decides eligibility and entitlement, checks "
        "document sufficiency, routes appeals, and traces post-disbursement DBT grievances. "
        "Every decision is supported by evidence clause identifiers, and a separate "
        "verification path re-derives the result so that the final answer is checked rather "
        "than merely asserted.",
        BODY,
    ))
    objectives = [
        "<b>Rule grounding:</b> encode scheme eligibility, entitlement, document and appeal rules as structured clauses with stable identifiers.",
        "<b>Auditable decisions:</b> produce a verdict, the benefit amount and the exact clauses that justify the outcome.",
        "<b>Independent verification:</b> re-derive the decision through a separate code path and compare the results.",
        "<b>Benchmarking:</b> provide question-answer items with verdict ground truth, evidence clauses, edge cases and counterfactuals.",
        "<b>Money-trace audit:</b> follow a DBT payment after disbursement and detect non-credit, shortfall, diversion, failure and mule-account patterns.",
        "<b>Offline reproducibility:</b> keep the decision path deterministic and independent of any language model; a language model may only rephrase.",
        "<b>Evaluation:</b> measure verdict accuracy, answer quality, entitlement error, document F1 and calibration with a shared scorer.",
    ]
    for item in objectives:
        story.append(Paragraph("&#8226;&nbsp;" + item, BULLET))

    story.append(Paragraph("2. Dataset at a Glance", H1))
    story.append(Paragraph(
        "The counts below are taken from the packaged dataset in <b>YojanaBench/data</b> and "
        "<b>YojanaBench/dataset</b>. They describe the current repository snapshot.",
        BODY,
    ))
    summary_rows = [
        [Paragraph("Component", HEAD), Paragraph("Packaged count", HEAD), Paragraph("What it contains", HEAD)],
        [Paragraph("Scheme schemas", CELLB), Paragraph("%d JSON files" % len(schemes), CELL),
         Paragraph("Machine-readable eligibility, entitlement, document and appeal rules.", CELL)],
        [Paragraph("Eligibility clauses", CELLB), Paragraph(str(clauses), CELL),
         Paragraph("Individual conditions with clause identifiers, field, operator and value.", CELL)],
        [Paragraph("Entitlement rules", CELLB), Paragraph(str(rules), CELL),
         Paragraph("Benefit computation rules linked to eligibility clauses.", CELL)],
        [Paragraph("Required-document entries", CELLB), Paragraph(str(docs), CELL),
         Paragraph("Mandatory and supporting documents listed per scheme.", CELL)],
        [Paragraph("Appeal levels", CELLB), Paragraph(str(appeals), CELL),
         Paragraph("Authority, escalation level and deadline for each scheme.", CELL)],
        [Paragraph("Guideline documents", CELLB), Paragraph(str(guidelines), CELL),
         Paragraph("Clause-tagged text documents used for retrieval and evidence.", CELL)],
        [Paragraph("QA benchmark", CELLB), Paragraph("%d items" % len(qa), CELL),
         Paragraph("Eligibility %d, entitlement %d, documents %d, appeal %d." % (
             qa_cats.get("eligibility", 0), qa_cats.get("entitlement", 0),
             qa_cats.get("documents", 0), qa_cats.get("appeal", 0)), CELL)],
        [Paragraph("Edge and counterfactual items", CELLB),
         Paragraph("%d edge, %d counterfactual" % (edge, counterfactual), CELL),
         Paragraph("Boundary, exclusion, missing-document and overlapping-scheme cases.", CELL)],
        [Paragraph("Demo applications", CELLB), Paragraph("%d cases" % cases, CELL),
         Paragraph("Applicant profiles used by the end-to-end audit demo.", CELL)],
        [Paragraph("DBT ledger", CELLB), Paragraph("20 transactions, 12 beneficiaries", CELL),
         Paragraph("Illustrative disbursement records for the money-trace module.", CELL)],
        [Paragraph("Agent task datasets", CELLB),
         Paragraph("%d task folders, 38,000 rows" % len(agent_dirs), CELL),
         Paragraph("Each folder has 1,000 training and 1,000 held-out test rows.", CELL)],
        [Paragraph("Scheme categories", CELLB), Paragraph(str(len(cats)), CELL),
         Paragraph(", ".join(sorted(cats)), CELL)],
    ]
    summary = LongTable(summary_rows, colWidths=[4.0 * cm, 4.0 * cm, 9.0 * cm], repeatRows=1)
    summary.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("GRID", (0, 0), (-1, -1), 0.35, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, ALT]),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(summary)
    story.append(Spacer(1, 5))

    story.append(Paragraph("3. Dataset Access and Source Platforms", H1))
    story.append(Paragraph(
        "The project dataset is available in the repository. The official platforms below "
        "were used to verify scheme rules and public DBT terminology. Every link is clickable.",
        BODY,
    ))
    access_rows = [
        [Paragraph("Resource", HEAD), Paragraph("Link", HEAD)],
        [Paragraph("Packaged project data", CELLB),
         link("github.com/Mansee120/BE_Project/tree/main/YojanaBench/data",
              "https://github.com/Mansee120/BE_Project/tree/main/YojanaBench/data")],
        [Paragraph("Dataset documentation", CELLB),
         link("github.com/Mansee120/BE_Project/blob/main/YojanaBench/docs/DATASET_README.md",
              "https://github.com/Mansee120/BE_Project/blob/main/YojanaBench/docs/DATASET_README.md")],
        [Paragraph("Primary scheme source", CELLB),
         link("myscheme.gov.in - official scheme discovery portal", "https://www.myscheme.gov.in/")],
        [Paragraph("Open government data", CELLB),
         link("data.gov.in - Government of India open data platform", "https://www.data.gov.in/")],
        [Paragraph("DBT programme information", CELLB),
         link("dbtbharat.gov.in - Direct Benefit Transfer portal", "https://dbtbharat.gov.in/")],
        [Paragraph("Scheme notifications", CELLB),
         link("pib.gov.in - Press Information Bureau", "https://pib.gov.in/")],
        [Paragraph("Project repository", CELLB),
         link("github.com/Mansee120/BE_Project", "https://github.com/Mansee120/BE_Project")],
        [Paragraph("Project paper", CELLB),
         Paragraph("YojanaBench/publish research paper/YojanaBench_ieee.pdf (9 pages)", CELL)],
    ]
    access = LongTable(access_rows, colWidths=[5.2 * cm, 11.8 * cm], repeatRows=1)
    access.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("GRID", (0, 0), (-1, -1), 0.35, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, ALT]),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(access)
    story.append(Spacer(1, 5))
    story.append(note_box(
        "<b>Provenance note.</b> YojanaBench is a project-built benchmark, not a scraped "
        "copy of a Kaggle dataset. The scheme facts and eligibility conditions were compiled "
        "from official Government of India and Government of Maharashtra sources, principally "
        "myScheme.gov.in and the concerned ministry or department portals. The packaged JSON, "
        "QA items and agent-level training/test files are the project's own derived artefacts. "
        "Amounts in the benchmark are simplified and illustrative; verify current rates against "
        "the official scheme notification."
    ))
    story.append(Paragraph("3.1 Related Public Datasets (Kaggle and Open Data)", H2))
    story.append(Paragraph(
        "The following public datasets are useful for comparison, supplementary scheme "
        "metadata and related-work discussion. They are not the origin of the YojanaBench "
        "benchmark; the project dataset itself is the GitHub link in the table above.",
        BODY,
    ))
    related_rows = [
        [Paragraph("Dataset", HEAD), Paragraph("Platform", HEAD),
         Paragraph("Link", HEAD), Paragraph("What it provides", HEAD)],
        [Paragraph("Indian Government Welfare Schemes (4,702 records)", CELLB),
         Paragraph("Kaggle", CELL),
         link("kaggle.com/datasets/premsargara/indian-government-beneficiary-schemes",
              "https://www.kaggle.com/datasets/premsargara/indian-government-beneficiary-schemes/data"),
         Paragraph("AI-ready scheme metadata from central and state government sources.", CELL)],
        [Paragraph("Indian Government Schemes (MyScheme scrape)", CELLB),
         Paragraph("Kaggle", CELL),
         link("kaggle.com/datasets/jainamgada45/indian-government-schemes",
              "https://www.kaggle.com/datasets/jainamgada45/indian-government-schemes/data"),
         Paragraph("Scheme details collected from the official myScheme portal in 2025.", CELL)],
        [Paragraph("Indian Government Schemes Data - July 2026", CELLB),
         Paragraph("Kaggle", CELL),
         link("kaggle.com/datasets/ojaashampiholi/indian-government-schemes-data",
              "https://www.kaggle.com/datasets/ojaashampiholi/indian-government-schemes-data"),
         Paragraph("Central and state scheme records with categories and departments.", CELL)],
        [Paragraph("Indian Government Schemes (Nitisha)", CELLB),
         Paragraph("Kaggle", CELL),
         link("kaggle.com/datasets/nitishabharathi/indian-government-schemes",
              "https://www.kaggle.com/datasets/nitishabharathi/indian-government-schemes"),
         Paragraph("Descriptions of schemes introduced by the Indian Government.", CELL)],
        [Paragraph("Open Government Data Platform India", CELLB),
         Paragraph("data.gov.in", CELL),
         link("data.gov.in - Government of India open data", "https://www.data.gov.in/"),
         Paragraph("Official government datasets and catalogue resources.", CELL)],
        [Paragraph("myScheme - Scheme Discovery Portal", CELLB),
         Paragraph("Government of India", CELL),
         link("myscheme.gov.in - official scheme discovery portal", "https://www.myscheme.gov.in/"),
         Paragraph("Primary official source for scheme eligibility and benefits.", CELL)],
    ]
    related = LongTable(related_rows, colWidths=[5.2 * cm, 2.6 * cm, 5.0 * cm, 4.2 * cm],
                        repeatRows=1)
    related.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("GRID", (0, 0), (-1, -1), 0.35, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, ALT]),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(related)
    story.append(Spacer(1, 5))

    story.append(Paragraph("4. Scheme-wise Official Sources", H1))
    story.append(Paragraph(
        "The table lists every scheme in the packaged snapshot. Where a dedicated official "
        "portal is available, it is linked directly; otherwise the link opens the official "
        "myScheme search for that scheme.",
        BODY,
    ))
    scheme_rows = [[
        Paragraph("#", HEAD),
        Paragraph("Scheme (ID)", HEAD),
        Paragraph("Category", HEAD),
        Paragraph("Level", HEAD),
        Paragraph("Official source", HEAD),
    ]]
    for idx, s in enumerate(schemes, 1):
        sid = s.get("scheme_id", "")
        if sid in OFFICIAL:
            label, url = OFFICIAL[sid]
        else:
            label, url = "myScheme search", myscheme(s.get("name", sid))
        scheme_rows.append([
            Paragraph(str(idx), CELL),
            Paragraph("<b>%s</b><br/>%s" % (esc(s.get("name", "")), esc(sid)), CELL),
            Paragraph(esc(s.get("category", "")), CELL),
            Paragraph(esc(s.get("level", "")), CELL),
            link(label, url),
        ])
    scheme_table = LongTable(
        scheme_rows, colWidths=[0.8 * cm, 5.2 * cm, 2.0 * cm, 1.3 * cm, 7.7 * cm],
        repeatRows=1,
    )
    scheme_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("GRID", (0, 0), (-1, -1), 0.3, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, ALT]),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    story.append(scheme_table)
    story.append(Spacer(1, 5))

    story.append(Paragraph("5. How the Dataset Was Prepared", H1))
    prep = [
        "<b>Scheme selection:</b> high-volume central welfare programmes across 20 categories, with Maharashtra represented as the state-level case.",
        "<b>Rule extraction:</b> official scheme pages and guideline text were converted into eligibility clauses, entitlement rules, required documents and appeal levels, each with a stable identifier.",
        "<b>Question-answer benchmark:</b> items cover eligibility, entitlement, documents and appeal; the set includes boundary, exclusion, missing-document, overlapping-scheme and counterfactual cases.",
        "<b>Applicant cases:</b> realistic profiles record age, gender, category, income, residence, family size and submitted documents for end-to-end testing.",
        "<b>Agent datasets:</b> each of the 19 agent tasks is packaged with deterministic 1,000-row training and 1,000-row test splits, stratified by label where a label exists.",
        "<b>DBT ledger:</b> 20 transactions across 12 beneficiaries cover correct credit, non-credit, partial payment, failed or reverted credit, third-party diversion and a shared-account mule pattern.",
        "<b>Validation:</b> every reported test case comes from the project's own benchmark; no external test set is used.",
    ]
    for item in prep:
        story.append(Paragraph("&#8226;&nbsp;" + item, BULLET))

    story.append(Paragraph("6. Research Paper and Reference Links", H1))
    story.append(Paragraph(
        "The project paper is stored at <b>YojanaBench/publish research paper/YojanaBench_ieee.pdf</b> "
        "(9 pages, IEEE format). The source is <b>YojanaBench/paper/YojanaBench_ieee.md</b>. "
        "The table below gives clickable links for the 20 references cited in that paper.",
        BODY,
    ))
    refs = [
        ("Vaishnav and Nathan (2024), Need of retrieval augmented generation for conversational assistants for government social welfare scheme popularization", scholar('"Need of retrieval augmented generation for conversational assistants for government social welfare scheme popularization"'), "Google Scholar"),
        ("Vaishnavi and Paramarthalingam (2024), AI-driven chatbot for government scheme accessibility in India using hybrid RAG with LLMs", scholar('"AI-driven chatbot for government scheme accessibility in India using hybrid retrieval-augmented generation"'), "Google Scholar"),
        ("Karunamurthy and Barath (2026), AI-driven welfare scheme recommendation using random forest and RAG", scholar('"AI-driven welfare scheme recommendation using random forest and RAG"'), "Google Scholar"),
        ("Bilal and Gopakumar (2026), AgriGov: A structured multilingual dataset curation for Indian government schemes for farmers", "https://arxiv.org/abs/2606.08272", "arXiv:2606.08272"),
        ("Ministry of Agriculture and Farmers Welfare (2024), AI chatbot for PM-KISAN", pib("PM-KISAN AI chatbot 2024"), "PIB search"),
        ("Chaitra et al. (2025), First impressions from comparing form-based and conversational interfaces for public service access in India", scholar('"First impressions from comparing form-based and conversational interfaces for public service access in India"'), "Google Scholar"),
        ("Jurayj, Holzenberger and Van Durme (2026), Language models and logic programs for trustworthy tax reasoning", "https://arxiv.org/abs/2508.21051", "arXiv:2508.21051"),
        ("Sadowski and Chudziak (2025), On verifiable legal reasoning: A multi-agent framework with formalized knowledge representations", "https://arxiv.org/abs/2509.00710", "arXiv:2509.00710"),
        ("Mialon et al. (2023), GAIA: A benchmark for general AI assistants", "https://arxiv.org/abs/2311.12983", "arXiv:2311.12983"),
        ("Mathew, Karatzas and Jawahar (2021), DocVQA: A dataset for VQA on document images", "https://arxiv.org/abs/2007.00398", "arXiv:2007.00398"),
        ("Fei et al. (2024), LawBench: Benchmarking legal knowledge of large language models", "https://arxiv.org/abs/2309.16289", "arXiv:2309.16289"),
        ("Guha et al. (2024), LegalBench: A collaboratively built benchmark for measuring legal reasoning in LLMs", "https://arxiv.org/abs/2308.11462", "arXiv:2308.11462"),
        ("Gao et al. (2023), Retrieval-augmented generation for large language models: A survey", "https://arxiv.org/abs/2312.10997", "arXiv:2312.10997"),
        ("Guo et al. (2024), Large language model based multi-agents: A survey of progress and challenges", "https://arxiv.org/abs/2402.01680", "arXiv:2402.01680"),
        ("Choi et al. (2025/2026), Taxation perspectives from large language models: A case study on additional tax penalties", "https://arxiv.org/abs/2503.03444", "arXiv:2503.03444"),
        ("Blair-Stanek, Holzenberger and Van Durme (2026), Can LLMs identify tax abuse?", "https://arxiv.org/abs/2508.20097", "arXiv:2508.20097"),
        ("Ahmad and Deodhar (2026), Money-mule detection as a relational learning problem: A study on the RBIH NFPC dataset", "https://arxiv.org/abs/2610.21314", "arXiv:2610.21314"),
        ("Reserve Bank of India (2025), MuleHunter.AI - AI/ML solution for mule account detection", pib("MuleHunter.AI RBI 2025"), "PIB search"),
        ("Impact assessment of the Direct Benefit Transfer scheme in India: A case study of Haryana (2023)", scholar('"Impact assessment of the Direct Benefit Transfer scheme in India: A case study of Haryana"'), "Google Scholar"),
        ("Leveraging AI and machine learning to enhance the integrity and efficiency of India's social protection and DBT systems (2025)", scholar('"Leveraging artificial intelligence and machine learning to enhance the integrity and efficiency of India social protection direct benefit transfer"'), "Google Scholar"),
    ]
    ref_rows = [[
        Paragraph("#", HEAD),
        Paragraph("Reference cited in the publish paper", HEAD),
        Paragraph("Link", HEAD),
    ]]
    for idx, (title, url, label) in enumerate(refs, 1):
        ref_rows.append([
            Paragraph("[%d]" % idx, CELL),
            Paragraph(esc(title), CELL),
            link(label, url),
        ])
    ref_table = LongTable(ref_rows, colWidths=[1.0 * cm, 10.5 * cm, 5.5 * cm], repeatRows=1)
    ref_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("GRID", (0, 0), (-1, -1), 0.3, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, ALT]),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(ref_table)
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Repository: <link href=\"https://github.com/Mansee120/BE_Project\" color=\"#0b57d0\">"
        "https://github.com/Mansee120/BE_Project</link>",
        SMALL,
    ))

    doc = SimpleDocTemplate(
        OUT, pagesize=A4, leftMargin=2.0 * cm, rightMargin=2.0 * cm,
        topMargin=1.7 * cm, bottomMargin=1.7 * cm,
        title="Dataset Used and Project Objective - YojanaBench",
        author="YojanaBench Project Team",
    )
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    os.makedirs(os.path.dirname(COPY), exist_ok=True)
    with open(OUT, "rb") as src, open(COPY, "wb") as dst:
        dst.write(src.read())
    print("wrote", OUT)
    print("wrote", COPY)


if __name__ == "__main__":
    build()
