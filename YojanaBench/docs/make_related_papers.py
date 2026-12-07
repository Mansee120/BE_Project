"""
make_related_papers.py
----------------------
Builds four PDFs from the YojanaBench project:

  1. Paper_DBT_Money_Trace.pdf          - the 7-agent DBT money-trace + mule rings
  2. Paper_Welfare_Benchmark_TriState.pdf - the benchmark + tri-state verdicts
  3. Paper_Verified_Advice_Advisor.pdf  - counterfactual + document-gap advisor
  4. Related_Papers_Shortlist.pdf       - curated related papers to read/cite

Usage:
    python docs/make_related_papers.py
"""
import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate, Frame, FrameBreak, Image, NextPageTemplate, PageTemplate,
    Paragraph, Spacer, Table, TableStyle,
)

HERE = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(HERE, "figures")

# When True, build_doc writes an IEEE-style two-column PDF (suffix _IEEE) and
# scales tables and figures to a single column. Set by build_all(two_column=True).
TWO_COL = False

NAVY = colors.HexColor("#12385c")
BLUE = colors.HexColor("#1f6fb2")
ACCENT = colors.HexColor("#b43a45")
INK = colors.HexColor("#1c2533")
MUTED = colors.HexColor("#5b6577")
LIGHT = colors.HexColor("#eef3f9")
LIGHT2 = colors.HexColor("#f7f9fc")
GREEN = colors.HexColor("#1f7a4d")

styles = getSampleStyleSheet()
BODY = ParagraphStyle("Body", parent=styles["BodyText"], fontName="Helvetica",
                      fontSize=9.8, leading=14.2, textColor=INK, spaceAfter=5,
                      alignment=TA_LEFT)
SMALL = ParagraphStyle("Small", parent=BODY, fontSize=8.3, leading=11,
                       textColor=MUTED)
TITLE = ParagraphStyle("Title", parent=BODY, fontName="Helvetica-Bold",
                       fontSize=19, leading=23, textColor=NAVY, spaceAfter=4)
SUBTITLE = ParagraphStyle("Subtitle", parent=BODY, fontName="Helvetica",
                          fontSize=11, leading=15, textColor=MUTED, spaceAfter=6)
AUTHORS = ParagraphStyle("Authors", parent=BODY, fontName="Helvetica",
                         fontSize=9.5, leading=13, textColor=INK, spaceAfter=2)
H1 = ParagraphStyle("H1", parent=BODY, fontName="Helvetica-Bold", fontSize=13.5,
                    leading=17, textColor=NAVY, spaceBefore=11, spaceAfter=5)
H2 = ParagraphStyle("H2", parent=BODY, fontName="Helvetica-Bold", fontSize=10.8,
                    leading=14, textColor=BLUE, spaceBefore=6, spaceAfter=3)
BULLET = ParagraphStyle("Bullet", parent=BODY, leftIndent=14, bulletIndent=4,
                        spaceAfter=3)
NUM = ParagraphStyle("Num", parent=BODY, leftIndent=17, bulletIndent=2,
                     spaceAfter=4)
REF = ParagraphStyle("Ref", parent=BODY, fontSize=8.0, leading=10.1,
                     leftIndent=12, firstLineIndent=-12, spaceAfter=2.0)
TABLE_HEAD = ParagraphStyle("TH", parent=BODY, fontName="Helvetica-Bold",
                            fontSize=8.2, leading=10.5, textColor=colors.white,
                            spaceAfter=0)
TABLE_BODY = ParagraphStyle("TB", parent=BODY, fontSize=8.1, leading=10.6,
                            spaceAfter=0)
CAPTION = ParagraphStyle("Caption", parent=BODY, fontName="Helvetica", fontSize=7.6,
                         leading=9.6, textColor=MUTED, alignment=TA_CENTER,
                         spaceBefore=3, spaceAfter=2)


def P(t, s=BODY):
    return Paragraph(t, s)


def bullets(items, s=BULLET):
    return [Paragraph(x, s, bulletText="\u2022") for x in items]


def numbered(items):
    return [Paragraph(x, NUM, bulletText="%d." % i) for i, x in enumerate(items, 1)]


def callout(text, bg=LIGHT, border=BLUE, s=BODY, width=None):
    t = Table([[Paragraph(text, s)]], colWidths=[width or (16.6 * cm)])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("BOX", (0, 0), (-1, -1), 0.8, border),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return t


def table(header, rows, widths, head_bg=NAVY, target_width=None, fs=None):
    head_s, body_s = TABLE_HEAD, TABLE_BODY
    if fs:
        head_s = ParagraphStyle("THs", parent=TABLE_HEAD, fontSize=fs,
                                leading=fs * 1.28)
        body_s = ParagraphStyle("TBs", parent=TABLE_BODY, fontSize=fs,
                                leading=fs * 1.32)
    if target_width:
        scale = target_width / float(sum(widths))
        widths = [w * scale for w in widths]
    data = [[Paragraph(h, head_s) for h in header]]
    for r in rows:
        data.append([c if isinstance(c, Paragraph) else Paragraph(c, body_s)
                     for c in r])
    t = Table(data, colWidths=widths, repeatRows=1)
    st = [
        ("BACKGROUND", (0, 0), (-1, 0), head_bg),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c9d4e2")),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            st.append(("BACKGROUND", (0, i), (-1, i), LIGHT2))
    t.setStyle(TableStyle(st))
    return t


def figure(path, caption, width):
    full = path if os.path.isabs(path) else os.path.join(FIG_DIR, path)
    img = Image(full)
    iw, ih = img.imageWidth, img.imageHeight
    img.drawWidth = width
    img.drawHeight = ih * width / iw
    img.hAlign = "CENTER"
    t = Table([[img], [Paragraph(caption, CAPTION)]], colWidths=[width])
    t.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
    ]))
    return t


def make_footer(short_title):
    def footer(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#d7dee8"))
        canvas.setLineWidth(0.5)
        canvas.line(2 * cm, 1.45 * cm, A4[0] - 2 * cm, 1.45 * cm)
        canvas.setFont("Helvetica", 7.6)
        canvas.setFillColor(MUTED)
        canvas.drawString(2 * cm, 1.02 * cm, short_title)
        canvas.drawRightString(A4[0] - 2 * cm, 1.02 * cm, "Page %d" % doc.page)
        canvas.restoreState()
    return footer


def build_doc(filename, short_title, title, subtitle, authors, abstract,
              keywords, blocks):
    two = TWO_COL
    if two:
        filename = filename[:-4] + "_IEEE.pdf"
    out = os.path.join(HERE, filename)
    side = 1.6 * cm if two else 2 * cm
    doc = BaseDocTemplate(out, pagesize=A4, leftMargin=side, rightMargin=side,
                          topMargin=1.5 * cm, bottomMargin=1.8 * cm,
                          title=title, author="YojanaBench project")

    def _header_flowables(width):
        items = [P(title, TITLE)]
        if subtitle:
            items.append(P(subtitle, SUBTITLE))
        items.append(P(authors, AUTHORS))
        items.append(Spacer(1, 5))
        items.append(callout("<b>Abstract.</b> " + abstract,
                             bg=colors.HexColor("#eaf1f8"), border=BLUE,
                             width=width))
        items.append(Spacer(1, 4))
        items.append(P("<b>Index Terms.</b> " + keywords, SMALL))
        items.append(Spacer(1, 2))
        return items

    if two:
        gap = 0.7 * cm
        content_w = A4[0] - 2 * side
        colw = (content_w - gap) / 2.0
        header_story = _header_flowables(content_w - 0.2 * cm)
        used = sum(it.wrap(content_w, 100000)[1] + it.getSpaceBefore()
                   + it.getSpaceAfter() for it in header_story)
        header_h = used + 0.4 * cm
        body_h = A4[1] - 1.5 * cm - 1.8 * cm - header_h - 0.2 * cm
        hdr = Frame(side, A4[1] - 1.5 * cm - header_h, content_w, header_h,
                    leftPadding=0, rightPadding=0, topPadding=0,
                    bottomPadding=0)
        fl = Frame(side, 1.8 * cm, colw, body_h, id="l")
        fr = Frame(side + colw + gap, 1.8 * cm, colw, body_h, id="r")
        full_h = A4[1] - 1.5 * cm - 1.8 * cm
        l2 = Frame(side, 1.8 * cm, colw, full_h, id="l2")
        r2 = Frame(side + colw + gap, 1.8 * cm, colw, full_h, id="r2")
        doc.addPageTemplates([
            PageTemplate(id="first", frames=[hdr, fl, fr],
                         onPage=make_footer(short_title)),
            PageTemplate(id="later", frames=[l2, r2],
                         onPage=make_footer(short_title)),
        ])
        frame_w = colw
        story = [NextPageTemplate("later")] + header_story + [FrameBreak()]
    else:
        frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height)
        doc.addPageTemplates([PageTemplate(id="all", frames=[frame],
                                           onPage=make_footer(short_title))])
        frame_w = doc.width
        story = _header_flowables(16.6 * cm)

    for b in blocks:
        kind = b[0]
        if kind == "h1":
            story.append(P(b[1], H1))
        elif kind == "h2":
            story.append(P(b[1], H2))
        elif kind == "p":
            story.append(P(b[1]))
        elif kind == "b":
            story.extend(bullets(b[1]))
        elif kind == "n":
            story.extend(numbered(b[1]))
        elif kind == "table":
            if two:
                fs = b[4] if len(b) > 4 else 6.8
                story.append(table(b[1], b[2], b[3], target_width=frame_w,
                                   fs=fs))
            else:
                story.append(table(b[1], b[2], b[3]))
            story.append(Spacer(1, 5))
        elif kind == "figure":
            if two:
                w = float(b[3]) * cm if len(b) > 3 else 8.4 * cm
            else:
                w = 8.6 * cm
            story.append(Spacer(1, 3))
            story.append(figure(b[1], b[2], min(w, frame_w)))
            story.append(Spacer(1, 5))
        elif kind == "callout":
            story.append(callout(b[1], bg=b[2] if len(b) > 2 else LIGHT,
                                 border=b[3] if len(b) > 3 else BLUE,
                                 width=frame_w))
            story.append(Spacer(1, 3))
        elif kind == "refs":
            story.append(P("References", H1))
            for i, r in enumerate(b[1], 1):
                story.append(P("[%d] %s" % (i, r), REF))
        elif kind == "spacer":
            story.append(Spacer(1, b[1]))
    doc.build(story)
    print("wrote", out)
    return out


AUTHORLINE = ("Mansi Patil, Prachi Landge, Shweta Nakhate, Om Bhavsar<br/>"
              "Guide: Prof. Disha Nagpure<br/>"
              "Department of Artificial Intelligence and Machine Learning, "
              "Alard College of Engineering and Management, Pune, India")


# =============================================================================
# PAPER 1 - DBT money trace
# =============================================================================
def paper_money_trace():
    blocks = [
        ("h1", "1. Introduction"),
        ("p", "Direct Benefit Transfer (DBT) is one of the largest payment systems "
              "in the world. The government credits welfare money straight into a "
              "citizen's bank account. Yet the citizen's question does not end at "
              "\"am I eligible?\". It continues after the money is sanctioned: "
              "<b>the government says it paid me - where is my money?</b>"),
        ("p", "Existing grievance systems stop at \"complaint registered\". "
              "Fraud research is bank-centred and reports aggregate leakage, not a "
              "per-citizen answer. Nothing joins a welfare complaint to the sanction "
              "order, the payment ledger, and the bank-credit record, and then returns "
              "an explainable verdict with a routed notice. This paper presents a "
              "deterministic seven-agent pipeline that does exactly that, offline and "
              "with no language model in the decision path."),
        ("p", "<b>Contributions.</b> (1) A seven-agent trace pipeline from complaint "
              "to notice. (2) An eight-value verdict vocabulary that separates "
              "not-credited, partial, diverted, failed, multiple, not-found and "
              "needs-info. (3) A credit-reaches-beneficiary check against the "
              "registered account and name. (4) An explainable mule-ring rule: a "
              "non-expected account credited for three or more distinct beneficiaries. "
              "(5) An escalation notice routed to the right authority with a deadline. "
              "(6) A fully offline, reproducible reference implementation."),

        ("h1", "2. Related Work"),
        ("p", "DBT leakage has been measured empirically, and machine-learning fraud "
              "detection has been applied at scale. The Reserve Bank of India has "
              "deployed a dedicated mule-account detection product, and recent work "
              "frames mule detection as a relational learning problem over bank data. "
              "These are valuable, but they are aggregate or bank-internal. They do "
              "not start from a citizen's complaint, and they do not end with a "
              "citizen-readable verdict and a routed notice."),
        ("p", "On the welfare-access side, chatbots and retrieval-augmented systems "
              "help citizens discover schemes, but they stop at eligibility. The gap "
              "is the post-disbursement layer: complaint, sanction, ledger, credit "
              "record, verdict, escalation, all joined for one person."),

        ("h1", "3. Problem Formulation"),
        ("p", "The input is a complaint c (scheme, UTR and/or beneficiary), a "
              "transaction ledger T, and a beneficiary registry B. Each ledger record "
              "holds the sanctioned amount, the credited amount, the expected account, "
              "the actual credited account and name, the channel, and a status. The "
              "output is a finding with:"),
        ("b", [
            "a verdict v from an eight-value set V;",
            "a confidence and a recommended action;",
            "the sanctioned and credited amounts and any shortfall;",
            "diversion and mule-ring flags with severity;",
            "an escalation authority and a deadline;",
            "a drafted grievance notice quoting the evidence.",
        ]),
        ("p", "We define <b>diversion</b> as a credit whose receiving account or name "
              "is not the beneficiary's. A <b>shortfall</b> is sanctioned minus "
              "credited. A <b>mule ring</b> is a non-expected account that receives "
              "money for at least three distinct beneficiaries. All three are computed "
              "from records, not guessed."),

        ("h1", "4. System Design: Seven Deterministic Agents"),
        ("figure", "fig_dbt_pipeline.png",
         "Fig. 1. The seven deterministic agents trace a complaint from intake "
         "to a routed grievance notice. No language model participates in the "
         "decision path."),
        ("table",
         ["Agent", "What it does", "Deterministic rule"],
         [
             ["1. Intake", "Normalises aliases, resolves the beneficiary, validates "
              "the complaint.", "Missing scheme or (UTR or beneficiary) becomes "
              "needs_info."],
             ["2. Lookup", "Finds the disbursement record by UTR, else by beneficiary "
              "and scheme.", "More than one candidate without a UTR becomes multiple."],
             ["3. Credit check", "Did the money land in the beneficiary's own "
              "account?", "Last-4 account match plus normalised name; entity-style "
              "payees flagged."],
             ["4. Reconcile", "Compares sanctioned and credited amounts.",
              "shortfall = sanctioned - credited; partial if shortfall > 0."],
             ["5. Fraud", "Explains how money went missing.",
              "Mule ring if a non-expected account is used by at least 3 distinct "
              "beneficiaries; duplicate UTR and entity payee flags."],
             ["6. Orchestrator", "Fuses the findings into one verdict.",
              "Priority decision tree; confidence and action from a fixed playbook."],
             ["7. Notice", "Drafts the escalation letter.",
              "Verdict-to-authority table with a fixed deadline."],
         ], [3.4 * cm, 6.4 * cm, 6.8 * cm]),
        ("p", "Every agent is a pure function of the input records. The pipeline logs "
              "each step with a name, a one-line summary, and elapsed milliseconds, so "
              "a reviewer can see exactly which agent produced which finding. No model "
              "inference, network call, or API key is used."),

        ("h1", "5. Verdict Space and Routing"),
        ("table",
         ["Verdict", "Meaning", "Routed authority", "Deadline"],
         [
             ["received", "Money reached the beneficiary's own account.",
              "None - payment confirmed", "-"],
             ["not_credited", "Marked paid, but no credit reached the account.",
              "Scheme Nodal Officer / Bank Branch Manager", "30 days"],
             ["partial", "Only part of the sanctioned amount was credited.",
              "Scheme Nodal Officer / Bank Branch Manager", "30 days"],
             ["diverted", "Money credited to the wrong account.",
              "District Grievance Cell + Bank Fraud Desk", "15 days"],
             ["failed", "Credit failed and reverted to the scheme.",
              "Bank Branch Manager (re-issue)", "15 days"],
             ["multiple", "More than one payment matches the complaint.",
              "Scheme Nodal Officer", "30 days"],
             ["not_found", "No government disbursement record found.",
              "Scheme Nodal Officer", "30 days"],
             ["needs_info", "Not enough detail to trace the money.",
              "Block Grievance Desk", "7 days"],
         ], [3.2 * cm, 5.9 * cm, 5.0 * cm, 2.5 * cm], 6.4),

        ("h1", "6. Worked Example: A Diverted PMAY-G Instalment"),
        ("p", "<b>Case.</b> Geeta Kumari is a PMAY-G beneficiary. The ledger shows a "
              "sanctioned and credited amount of Rs. 1,20,000. Her registered account "
              "ends in 6611. The money was credited to account ending 9999 under the "
              "name \"Agent XYZ Enterprises\"."),
        ("p", "<b>Trace.</b> Intake and lookup resolve the record by UTR. The credit "
              "check sees that the credited account is not the expected account and "
              "that the payee looks like a business entity, so its status is "
              "<i>diverted</i>. Reconciliation finds no shortfall - the full amount "
              "moved, but to the wrong place. The fraud agent asks how many distinct "
              "beneficiaries share account 9999. The answer is four (B-0004, B-0008, "
              "B-0002, B-0010), which crosses the threshold of three, so it raises a "
              "<b>mule-ring</b> alert at high severity. The orchestrator returns "
              "<i>diverted</i>, and the notice agent routes it to the District "
              "Grievance Cell and the Bank Fraud Desk with a 15-day deadline."),
        ("callout", "<b>Why this matters.</b> A bank-side fraud model can flag an "
                    "account. Only a citizen-facing trace can tell Geeta that her "
                    "money was paid, that it went to the wrong account, that the same "
                    "account is collecting other people's benefits, and exactly where "
                    "to complain and by when.", colors.HexColor("#eaf5ee"), GREEN),

        ("h1", "7. Evaluation on the Ledger"),
        ("p", "The released ledger is a synthetic but structurally faithful fixture "
              "of 20 transactions across 12 beneficiaries. It covers all five ledger "
              "statuses and contains one deliberate mule-ring account. Running the "
              "pipeline over every transaction gives the following distribution."),
        ("table",
         ["Ledger status", "Pipeline verdict", "Count"],
         [
             ["credited", "received", "9"],
             ["diverted", "diverted", "5"],
             ["not_credited", "not_credited", "3"],
             ["partial", "partial", "2"],
             ["failed", "failed", "1"],
             ["Total", "", "20"],
         ], [5.0 * cm, 7.0 * cm, 4.6 * cm]),
        ("figure", "fig_dbt_verdicts.png",
         "Fig. 2. Verdicts returned for all 20 ledger transactions. The pipeline "
         "reproduces the fixture status exactly in every case.", 7.2),
        ("p", "The pipeline agrees with the fixture label on all 20 transactions, "
              "flags the shared mule account in the four diverted transactions that "
              "route through it, and marks five cases high severity. This is a "
              "<i>consistency</i> result, not an accuracy estimate: the fixture is "
              "designed, not sampled from real bank data. It shows that the interface, "
              "the vocabulary, and the routing table behave as intended."),

        ("h1", "8. Discussion and Limitations"),
        ("b", [
            "<b>Explainable by construction.</b> Every flag is a named rule over "
            "records; a caseworker can re-check it by hand.",
            "<b>Offline and zero cost.</b> The module is pure Python over JSON.",
            "<b>Synthetic ledger.</b> Twenty transactions fix the interface but cannot "
            "estimate a real fraud rate.",
            "<b>Simplified matching.</b> Last-4 account matching and normalised name "
            "matching are deliberate simplifications; production use needs full "
            "account and KYC verification.",
            "<b>Not an investigation.</b> A mule-ring flag is a referral signal, not a "
            "legal finding; a bank or authority must investigate.",
        ]),

        ("h1", "9. Conclusion"),
        ("p", "Eligibility is only half of the welfare story. This paper adds the "
              "other half: a deterministic, explainable trace from complaint to "
              "sanction to credit, with a verdict, a mule-ring alert, and a routed "
              "notice. The design shows that post-disbursement accountability can be "
              "delivered as an auditable software pipeline rather than as an aggregate "
              "statistic."),
    ]
    refs = [
        "Reserve Bank of India, \"MuleHunter.AI - AI/ML solution for mule account "
        "detection,\" Press Information Bureau, Government of India, 2025.",
        "O. Ahmad and A. Deodhar, \"Money-mule detection as a relational learning "
        "problem: A study on the RBIH NFPC dataset,\" arXiv:2610.21314, 2026.",
        "\"Impact assessment of the Direct Benefit Transfer scheme in India: A case "
        "study of Haryana,\" Int. J. Curr. Res. Technol., 2023.",
        "\"Leveraging artificial intelligence and machine learning to enhance the "
        "integrity and efficiency of India's social protection and direct benefit "
        "transfer systems,\" Int. J. Comput. Sci. Inf. Tech., 2025.",
        "W. Jurayj, N. Holzenberger, and B. Van Durme, \"Language models and logic "
        "programs for trustworthy tax reasoning,\" in Proc. AAAI-26, 2026.",
        "A. Sadowski and J. A. Chudziak, \"On verifiable legal reasoning: A "
        "multi-agent framework with formalized knowledge representations,\" "
        "arXiv:2509.00710, 2025.",
    ]
    blocks.append(("refs", refs))
    return build_doc(
        "Paper_DBT_Money_Trace.pdf",
        "YojanaBench - DBT money trace",
        "Where Did the Money Go? A Deterministic Seven-Agent Pipeline for "
        "Citizen-Facing DBT Trace and Mule-Ring Detection",
        "Project paper draft - Direct Benefit Transfer accountability",
        AUTHORLINE,
        "Welfare money is marked as paid, but citizens often cannot tell whether it "
        "reached their own account. We present a deterministic seven-agent pipeline "
        "that traces a complaint from intake to a routed grievance notice. It looks up "
        "the disbursement, checks whether the credit reached the beneficiary's own "
        "account, reconciles the amount, explains the failure (not-credited, partial, "
        "diverted, failed, multiple, or not-found), detects mule rings defined as a "
        "non-expected account shared by three or more beneficiaries, and drafts an "
        "escalation letter with an authority and a deadline. On a 20-transaction "
        "synthetic ledger covering all five statuses, the pipeline reproduces every "
        "fixture verdict, flags the shared mule account in four diverted transactions, "
        "and runs fully offline with no model "
        "inference.",
        "Direct Benefit Transfer; grievance redressal; money mule detection; "
        "deterministic audit; explainable AI; welfare fraud.",
        blocks)


# =============================================================================
# PAPER 2 - benchmark + tri-state
# =============================================================================
def paper_benchmark():
    blocks = [
        ("h1", "1. Introduction"),
        ("p", "A welfare scheme makes a decision about a person: are you eligible, "
              "for how much, on what grounds, which papers are needed, and where do "
              "you appeal? Existing AI work on government schemes mostly stops at "
              "discovery and conversation. Benchmarks exist for general questions, "
              "document span extraction, and legal reasoning, but none scores "
              "welfare-scheme decisions with a verdict, a computed amount, and cited "
              "clauses."),
        ("p", "This paper presents YojanaBench, an open, decision-level benchmark for "
              "Indian welfare schemes. Its unit of measurement is a decision, not a "
              "text span. The benchmark is built around a three-valued rule engine "
              "that returns <b>eligible</b>, <b>ineligible</b>, or <b>needs_info</b>. "
              "The third value is the central design claim: a partial citizen record "
              "is the normal case, not an edge case, and a binary yes/no answer "
              "silently conflates \"not eligible\" with \"we cannot tell yet\"."),

        ("h1", "2. Related Work"),
        ("p", "GAIA established the modern benchmark template: real questions, exact "
              "answers, reproducible scoring, and a human-verified key. DocVQA defined "
              "document question answering with exact match and token-F1 over "
              "document images. LawBench and LegalBench organised legal reasoning into "
              "difficulty levels and community-built tasks. These provide the "
              "evaluation discipline we adopt, but their unit is a span or an answer, "
              "not a decision with an amount and provenance."),
        ("p", "The closest methodological prior art is the verifiable-statutory-"
              "reasoning line: Jurayj et al. translate tax statutes into logic "
              "programs, and Sadowski and Chudziak formalise statutes into an ontology "
              "that a multi-agent pipeline queries. Both assume a fully specified case "
              "and a tax domain. Indian scheme-access work (retrieval chatbots, hybrid "
              "RAG, random-forest-plus-RAG, structured multilingual corpora) shows that "
              "grounded answers and personalisation are achievable, but does not "
              "publish a scored decision protocol or represent incomplete records."),

        ("h1", "3. Task Formulation"),
        ("p", "A scheme S is a tuple (C, R, D, A): eligibility clauses C, entitlement "
              "rules R, required documents D, and an appeal hierarchy A. Each clause "
              "carries a stable identifier, a field, an operator, a value, and a "
              "mandatory flag. An applicant profile x is a <i>partial</i> map from "
              "fields to values; a case is (S, x, D_sub), where D_sub is the set of "
              "submitted documents."),
        ("h2", "3.1 Three-Valued Clause Evaluation"),
        ("p", "Each clause evaluates to True, False, or Unknown. A missing field or an "
              "incompatible type yields Unknown rather than an exception. Compound "
              "clauses use Kleene-style semantics: an AND is False if any operand is "
              "False, otherwise Unknown if any operand is Unknown, otherwise True; an "
              "OR is True if any operand is True, otherwise Unknown if any is Unknown, "
              "otherwise False. The audit must degrade to \"unknown\", never crash."),
        ("h2", "3.2 Verdict and Entitlement"),
        ("p", "The scheme verdict is <b>ineligible</b> if any mandatory clause is "
              "False; <b>needs_info</b> if no mandatory clause is False but some clause "
              "is Unknown, a mandatory document is missing, or two decision paths "
              "disagree; and <b>eligible</b> otherwise. Entitlement is computed only "
              "when the verdict is eligible, and only in code. The rule set supports "
              "fixed amount, per-member, wage-days, coverage, and tiered computation. "
              "Every verdict returns the identifiers of the clauses that decided it."),

        ("h1", "4. Benchmark Construction"),
        ("p", "Schemes were selected to span high-volume central programmes and 21 "
              "semantic categories, including pension, food, farming, housing, "
              "employment, scholarships, insurance, energy, women, health, and "
              "sanitation. Each scheme was encoded as a schema and rendered "
              "deterministically into a clause-tagged guideline document, so that the "
              "structured form and the readable text cannot drift apart."),
        ("table",
         ["Artefact", "Count", "Detail"],
         [
             ["Schemes", "35", "34 central, 1 state (Maharashtra)"],
             ["Categories", "21", "pension, food, agriculture, housing, and more"],
             ["Eligibility clauses", "72", "stable clause identifiers"],
             ["Entitlement rules", "40", "fixed, coverage, wage-days, tiered, per-member"],
             ["Required-document entries", "115", "mandatory and optional"],
             ["Appeal levels", "98", "authority, level, and deadline"],
             ["Benchmark items", "241", "eligibility, entitlement, documents, appeal"],
             ["Edge / counterfactual items", "29 / 25", "boundary, exclusion, missing-doc"],
             ["Demo applications", "62", "applicant profiles for end-to-end audit"],
             ["DBT ledger", "20", "12 beneficiaries, five statuses"],
         ], [4.2 * cm, 2.6 * cm, 9.8 * cm]),
        ("p", "Each item records an identifier, a scheme, a category, a question, a "
              "reference answer, a verdict, an entitlement value and unit, evidence "
              "clause identifiers, an edge-case tag, a counterfactual pointer, and an "
              "applicant profile. The 241 items split into 111 eligibility, 53 "
              "entitlement, 39 documents, and 38 appeal questions. Verdict labels are "
              "eligible (110), ineligible (51), informational (77), and needs_info "
              "(3). The 164 items with a scorable verdict form the verdict-accuracy "
              "denominator."),
        ("figure", "fig_benchmark_composition.png",
         "Fig. 1. Benchmark composition: items by category, answer-key "
         "provenance, and verdict labels. The 56 hand-authored items are the only "
         "independent block."),
        ("table",
         ["Edge-case tag", "Count", "What it probes"],
         [
             ["category_swap", "8", "the clause set changes, not just a threshold"],
             ["boundary_age", "8", "age exactly at or near a limit"],
             ["exclusion", "5", "an excluded applicant class"],
             ["missing_document", "3", "a mandatory paper is absent"],
             ["boundary_income", "2", "income at a ceiling"],
             ["boundary_disability", "1", "disability percentage at a limit"],
             ["boundary_class", "1", "class level at a limit"],
             ["overlapping_schemes", "1", "more than one scheme could apply"],
         ], [5.2 * cm, 2.2 * cm, 9.2 * cm]),
        ("p", "<b>Hand-authored vs rule-derived.</b> The first 56 items are "
              "hand-authored and independent of the engine. The remaining 185 are "
              "derived by running the production pipeline over hand-specified "
              "profiles and templates. The derived block is useful for coverage and "
              "regression detection, but its reference answers come from the same "
              "engine under test, so it is circular and is reported separately. All 29 "
              "edge items and all 25 counterfactuals live in the independent, "
              "hand-authored block."),

        ("h1", "5. Evaluation Protocol and Metrics"),
        ("p", "One shared scorer evaluates every item and is also the scorer for "
              "third-party submissions. It reports: verdict accuracy over items with "
              "a scorable ground-truth verdict; answer accuracy (token-F1 at least "
              "0.5); token-F1 and exact match; absolute and relative entitlement "
              "error; document F1 over document items; five-bucket expected "
              "calibration error (ECE); and edge versus base accuracy. Two trivial "
              "baselines, always-eligible and always-ineligible, are scored on the "
              "same items and published on the same leaderboard."),

        ("h1", "6. Results"),
        ("table",
         ["Metric", "Value", "Note"],
         [
             ["Verdict accuracy", "99.4%", "163 of 164 scorable items"],
             ["Answer accuracy (F1 at least 0.5)", "78.8%", "241 items"],
             ["Token-F1", "0.752", "241 items"],
             ["Exact match", "0.622", "241 items"],
             ["Entitlement error (absolute)", "0.0", "items with a reference value"],
             ["Document F1", "1.0", "document items"],
             ["Calibration ECE", "0.036", "5 buckets, verdict items"],
             ["Edge-case accuracy", "96.6%", "28 of 29 edge items"],
             ["Base-case accuracy", "100%", "all scorable base items"],
         ], [5.4 * cm, 2.6 * cm, 8.6 * cm]),
        ("p", "The one decision error is an edge item on the boundary-age tag whose "
              "ground truth is eligible and whose prediction is ineligible. The cause "
              "is visible in the encoded file: the scheme's 80-and-over enhanced tier "
              "is absent from the machine-readable corpus. The engine is faithful to "
              "the data it was given, and the data was incomplete - a reminder that a "
              "wrong corpus is indistinguishable from a wrong applicant to a rule "
              "engine."),
        ("h2", "6.1 The Honest Split"),
        ("table",
         ["Block", "Items", "Scorable", "Verdict acc.", "Token-F1", "Answer acc."],
         [
             ["Hand-authored (independent)", "56", "49", "98.0%", "0.256", "19.6%"],
             ["Rule-derived (circular key)", "185", "115", "100%", "-", "-"],
             ["All", "241", "164", "99.4%", "0.752", "78.8%"],
         ], [4.4 * cm, 1.9 * cm, 2.7 * cm, 2.4 * cm, 2.3 * cm, 2.9 * cm]),
        ("p", "The split matters. The hand-authored block is the only independent "
              "measure of free-text answer quality, and it is sobering: the pipeline "
              "gets the decision right on 48 of 49 scorable items but reproduces the "
              "reference wording exactly 0% of the time and exceeds the lenient "
              "0.5-F1 threshold on only 19.6% of items. The system decides correctly "
              "but paraphrases loosely. Any claim about answer quality that pools the "
              "two blocks is inflated by the derived block."),

        ("h1", "7. Ablation"),
        ("table",
         ["Variant", "Verdict acc.", "Delta", "Entitlement error", "Answer acc."],
         [
             ["Full pipeline", "0.994", "-", "0.0", "0.788"],
             ["No verification", "0.976", "-1.83 pp", "0.0", "0.776"],
             ["LLM-style arithmetic", "0.994", "0.00", "1262.35", "0.490"],
             ["No counterfactuals (base only)", "1.000", "+0.61 pp", "0.0", "0.877"],
         ], [5.0 * cm, 2.4 * cm, 2.2 * cm, 3.6 * cm, 2.6 * cm]),
        ("figure", "fig_benchmark_ablation.png",
         "Fig. 2. Ablation. Removing verification costs 1.83 verdict points; "
         "delegating arithmetic to an LLM-style estimator leaves verdicts unchanged "
         "but inflates entitlement error to 1262.35."),
        ("p", "Three lessons follow. <b>Verification earns its place:</b> removing the "
              "second decision path costs 1.83 accuracy points, because that path also "
              "carries the missing-document gate and the integrity check. <b>Arithmetic "
              "must not be delegated:</b> replacing deterministic computation with a "
              "language-model-style estimator leaves the verdicts unchanged but raises "
              "the mean absolute entitlement error from 0 to 1262.35 and more than "
              "halves answer accuracy. <b>Edge cases are the hard cases:</b> "
              "restricting the cohort to base items raises accuracy and lifts the text "
              "metrics, confirming that the boundary items are where the residual error "
              "lives."),

        ("h1", "8. Threats to Validity"),
        ("b", [
            "<b>Self-encoded rules.</b> The schemas are our reading of the schemes, not "
            "the official text; if a schema is wrong, the benchmark and the system can "
            "agree while both are wrong.",
            "<b>Circular derived items.</b> 185 of 241 reference answers come from the "
            "engine under test; only the 56 hand-authored items are independent.",
            "<b>Scope.</b> 34 of 35 schemes are central; only one is a state scheme "
            "(Maharashtra). The benchmark is English-only.",
            "<b>Synthetic money trace.</b> The DBT ledger is a 20-transaction fixture, "
            "not real bank data.",
            "<b>Leaderboard.</b> No language model has yet been scored on the same "
            "items with the same protocol.",
        ]),

        ("h1", "9. Conclusion"),
        ("p", "The methods are ready; the measurement is not. YojanaBench contributes "
              "a decision-level benchmark with tri-state verdicts, clause-cited ground "
              "truth, edge and counterfactual items, an honest hand/derived split, and "
              "a shared scorer. A deterministic reference pipeline reaches 99.4% "
              "verdict accuracy and exact entitlement on the released cohort, at zero "
              "inference cost. The next step is not a better model but a better "
              "leaderboard: let others score on the same items, and let the remaining "
              "disagreements show where the rules themselves are ambiguous."),
    ]
    refs = [
        "G. Mialon, C. Fourrier, C. Swift, T. Wolf, Y. LeCun, and T. Scialom, "
        "\"GAIA: A benchmark for general AI assistants,\" arXiv:2311.12983, 2023.",
        "A. Mathew, D. Karatzas, and C. V. Jawahar, \"DocVQA: A dataset for VQA on "
        "document images,\" in Proc. WACV, 2021, pp. 510-517.",
        "Z. Fei, X. Shen, D. Zhu et al., \"LawBench: Benchmarking legal knowledge of "
        "large language models,\" 2024.",
        "N. Guha, J. Nyarko, D. E. Ho et al., \"LegalBench: A collaboratively built "
        "benchmark for measuring legal reasoning in LLMs,\" 2024.",
        "W. Jurayj, N. Holzenberger, and B. Van Durme, \"Language models and logic "
        "programs for trustworthy tax reasoning,\" in Proc. AAAI-26, 2026, "
        "arXiv:2508.21051.",
        "A. Sadowski and J. A. Chudziak, \"On verifiable legal reasoning: A "
        "multi-agent framework with formalized knowledge representations,\" "
        "arXiv:2509.00710, 2025.",
        "Y. Gao, Y. Xiong, X. Gao et al., \"Retrieval-augmented generation for large "
        "language models: A survey,\" arXiv:2312.10997, 2023.",
        "T. Guo, X. Chen, Y. Wang et al., \"Large language model based multi-agents: "
        "A survey of progress and challenges,\" arXiv:2402.01680, 2024.",
    ]
    blocks.append(("refs", refs))
    return build_doc(
        "Paper_Welfare_Benchmark_TriState.pdf",
        "YojanaBench - welfare benchmark",
        "An Open Decision-Level Benchmark for Indian Welfare Schemes with Tri-State "
        "Verdicts and Clause-Cited Ground Truth",
        "Project paper draft - benchmark and evaluation",
        AUTHORLINE,
        "Benchmarks for general question answering, document QA, and legal reasoning "
        "score spans or answers, not welfare decisions. We present YojanaBench, an "
        "open benchmark for Indian welfare-scheme decision reasoning. It encodes 35 "
        "schemes as 72 eligibility clauses, 40 entitlement rules, 115 document entries, "
        "and 98 appeal levels, each with a stable clause identifier, and pairs them "
        "with 241 decision questions, including 29 edge cases and 25 counterfactuals. "
        "A deterministic three-valued rule engine returns eligible, ineligible, or "
        "needs_info; every verdict cites the clauses that decided it and computes the "
        "benefit in code. On the released cohort the reference pipeline reaches 99.4% "
        "verdict accuracy, zero absolute entitlement error, document F1 of 1.0, and "
        "calibration error of 0.036, fully offline. Removing verification costs 1.83 "
        "accuracy points, and replacing deterministic arithmetic with a "
        "language-model-style estimator raises entitlement error from 0 to 1262.35 "
        "while leaving verdicts unchanged.",
        "Welfare schemes; benchmark; tri-state verdicts; clause-level provenance; "
        "entitlement computation; evaluation protocol.",
        blocks)


# =============================================================================
# PAPER 3 - verified advice
# =============================================================================
def paper_advisor():
    blocks = [
        ("h1", "1. Introduction"),
        ("p", "A welfare decision is high-stakes. A citizen who is told \"not "
              "eligible\" needs more than a label: they need to know whether anything "
              "they can do will change the result. Two questions matter in practice. "
              "<b>What is the smallest change that would make me eligible?</b> And "
              "<b>if I submit the missing paper, will the answer actually change?</b> "
              "Most scheme tools answer neither."),
        ("p", "This paper presents two advisory agents that answer those questions and, "
              "crucially, <b>verify their own advice</b> by re-running the same "
              "deterministic rules used for the decision. The counterfactual agent "
              "proposes the minimal profile change that flips an ineligible verdict and "
              "refuses impossible changes. The document-gap agent ranks missing "
              "documents and states whether the document gate is actually blocking, as "
              "opposed to the applicant already failing an eligibility rule."),
        ("p", "<b>Design principle.</b> Advice must never contradict the decision. Both "
              "agents reuse the rule engine, so a suggestion is a checkable claim, not a "
              "model-generated narrative."),

        ("h1", "2. Related Work"),
        ("p", "Counterfactual explanations explain a model's output by finding the "
              "nearest input change that alters it. Explainable recommendation and "
              "rule-based decision support similarly aim to make outcomes actionable. "
              "The difference here is that the underlying decision is a deterministic "
              "rule engine, not an opaque model, so the counterfactual can be computed "
              "from the violated clauses and then verified exactly. Welfare-specific "
              "systems mostly return a pass/fail or a recommendation; they do not "
              "verify advice or distinguish a document gate from an eligibility "
              "failure."),

        ("h1", "3. Problem Formulation"),
        ("p", "Given a scheme S with mandatory clauses C, a partial profile x, and a "
              "decision d that is not eligible, produce a set of suggestions A such "
              "that:"),
        ("n", [
            "<b>Actionable:</b> each suggestion names a field, a current value, and a "
            "required value or an information request.",
            "<b>Verified:</b> applying all actionable changes and re-running the rules "
            "removes every known False clause.",
            "<b>Honest:</b> changes to immutable fields are reported as blockers, not "
            "as advice.",
            "<b>Minimal:</b> a threshold is the smallest value that satisfies the "
            "clause (for example, the exact age or income limit).",
        ]),
        ("p", "For documents, given the missing set M and the underlying eligibility "
              "decision, produce a priority order and the verdict that would follow if "
              "all documents were supplied. This distinguishes a case blocked only by "
              "paperwork from a case that will fail regardless."),

        ("h1", "4. The Counterfactual Agent"),
        ("p", "The algorithm has five steps."),
        ("figure", "fig_advisor_counterfactual.png",
         "Fig. 1. The counterfactual agent computes the smallest satisfying value, "
         "refuses immutable-field changes, and verifies the result by re-running the "
         "same rule engine."),
        ("n", [
            "<b>Flatten.</b> Compound clauses (AND/OR) are decomposed into leaf "
            "comparisons so each violated condition can be addressed separately.",
            "<b>Compute the required value.</b> For each leaf, the smallest satisfying "
            "value follows from the operator: <i>gte</i> yields the threshold with an "
            "increase action; <i>lt</i> yields threshold minus one with a decrease "
            "action; <i>eq</i> or <i>in</i> yields the admissible value with a set "
            "action.",
            "<b>Respect immutability.</b> Category, gender, BPL status, widowhood, "
            "income-tax-payer status, institutional landholding, and SECC listing are "
            "never proposed as changeable. Age can only move forward, so a request to "
            "reduce age is refused as impossible.",
            "<b>Verify the scenario.</b> All actionable changes are applied to a copy "
            "of the profile, and the rule engine is re-run. The scenario is feasible "
            "only if no mandatory clause remains False.",
            "<b>Probe each change alone.</b> Each single-field change is applied on its "
            "own and re-evaluated; it is marked <i>alone sufficient</i> only if that "
            "one change clears the known violations.",
        ]),
        ("p", "The output includes a current decision, a feasibility flag, the minimum "
              "number of changes, the fields that can flip the decision alone, the "
              "suggestions with current and required values, the missing-information "
              "fields, and a list of immutable blockers. A human-readable summary is "
              "generated from the same structure."),

        ("h1", "5. The Document-Gap Agent"),
        ("p", "The document-gap agent answers the counter question: <b>will submitting "
              "the missing papers change the verdict?</b> It reports:"),
        ("b", [
            "the missing documents in priority order, with a flag for whether one "
            "document alone unblocks the case;",
            "the underlying eligibility decision computed without the document gate;",
            "whether the document gate is blocking;",
            "the verdict if all documents were complete;",
            "any field values that are still unknown and therefore keep the case at "
            "needs_info.",
        ]),
        ("p", "The important distinction is between a <i>document gate</i> and an "
              "<i>eligibility failure</i>. If the applicant already fails a mandatory "
              "rule, the agent says plainly that submitting documents will not change "
              "the outcome. This prevents false hope and saves the citizen a wasted "
              "visit."),
        ("figure", "fig_advisor_docgap.png",
         "Fig. 2. The document-gap agent separates a blocking document gate from an "
         "underlying eligibility failure, so missing paperwork is never presented as "
         "a fix that cannot work."),

        ("h1", "6. Worked Examples (Actual Pipeline Output)"),
        ("p", "The following outputs were produced by the released implementation on "
              "the IGNOAPS and PM-KISAN scheme schemas."),
        ("table",
         ["Case", "Decision", "Advice produced", "Verified?"],
         [
             ["IGNOAPS, age 55, BPL yes", "ineligible",
              "\"wait until age 60 (currently 55, +5 years)\"", "alone sufficient"],
             ["IGNOAPS, age 65, BPL unknown", "needs_info",
              "\"provide a value for BPL household status\"", "info request"],
             ["PM-KISAN, income-tax payer yes", "ineligible",
              "\"cannot qualify by changing inputs: income-tax payer status cannot be "
              "modified\"", "blocker reported"],
             ["IGNOAPS, age 65, BPL yes, missing BPL Card", "document gate",
              "\"submit all 1 missing mandatory document(s) to become eligible\"; "
              "verdict if complete: eligible", "gate blocking"],
             ["IGNOAPS, age 55, BPL yes, missing BPL Card", "document gate + failure",
              "\"submitting documents will not change the outcome: the mandatory "
              "eligibility criteria are not met\"", "no false hope"],
         ], [4.4 * cm, 2.6 * cm, 7.2 * cm, 2.4 * cm]),
        ("p", "The first example shows minimality and verification: the exact age "
              "threshold is proposed, and the single change is confirmed to be "
              "sufficient. The third shows honesty: an immutable exclusion is reported "
              "as a blocker rather than dressed up as advice. The fifth shows the "
              "document gate working correctly: the missing paper is not presented as a "
              "fix when the applicant is already ineligible."),

        ("h1", "7. Properties and Discussion"),
        ("b", [
            "<b>Sound advice.</b> Every actionable suggestion is checked by re-running "
            "the rules; the advice cannot contradict the decision.",
            "<b>No false hope.</b> Immutable blockers and non-blocking documents are "
            "reported as such.",
            "<b>Minimality.</b> Numeric advice uses the exact threshold, not an "
            "arbitrary target.",
            "<b>Explainability.</b> Each suggestion cites the clause that motivated it.",
            "<b>Determinism.</b> The same case always yields the same advice; there is "
            "no sampling or model inference.",
        ]),
        ("p", "<b>Limitations.</b> Advice is limited to the fields encoded in the "
              "schema; a real applicant may have options outside that vocabulary. The "
              "agents do not rank suggestions by cost or effort, and they assume the "
              "listed documents are obtainable. Immutable-field choices are policy "
              "decisions encoded by the authors and should be reviewed for each scheme. "
              "The examples use a synthetic benchmark, not field data from a live "
              "office."),

        ("h1", "8. Conclusion"),
        ("p", "A decision system that stops at yes/no leaves the citizen stuck. The "
              "counterfactual and document-gap agents turn a rejection into a verified, "
              "prioritised next step: the smallest change that would qualify, the exact "
              "documents that matter, and an honest statement when no change can help. "
              "Because both agents re-run the deterministic rules, their advice is as "
              "auditable as the decision itself."),
    ]
    refs = [
        "S. Wachter, B. Mittelstadt, and C. Russell, \"Counterfactual explanations "
        "without opening the black box: Automated decisions and the GDPR,\" Harvard "
        "Journal of Law and Technology, vol. 31, no. 2, 2018.",
        "A. Sadowski and J. A. Chudziak, \"On verifiable legal reasoning: A "
        "multi-agent framework with formalized knowledge representations,\" "
        "arXiv:2509.00710, 2025.",
        "W. Jurayj, N. Holzenberger, and B. Van Durme, \"Language models and logic "
        "programs for trustworthy tax reasoning,\" in Proc. AAAI-26, 2026.",
        "A. Blair-Stanek, N. Holzenberger, and B. Van Durme, \"Can LLMs identify tax "
        "abuse?\" in Proc. AAAI-26, 2026, arXiv:2508.20097.",
        "A. Ramathilagam, T. Vignesh Abranantham, S. Nova, and E. Pandian, \"AI-driven "
        "conversational agent for enhancing government schemes,\" in Proc. ICCIES, "
        "2025.",
    ]
    blocks.append(("refs", refs))
    return build_doc(
        "Paper_Verified_Advice_Advisor.pdf",
        "YojanaBench - verified advice",
        "Verified Advice: Counterfactual Eligibility and Document-Gap Analysis for "
        "Welfare-Scheme Decisions",
        "Project paper draft - advisory agents",
        AUTHORLINE,
        "Eligibility systems usually return a pass or fail. A rejected citizen needs "
        "actionable next steps, and those steps must be trustworthy. We present two "
        "deterministic advisory agents for welfare-scheme decisions. The counterfactual "
        "agent finds the smallest profile change that would flip an ineligible verdict, "
        "refuses changes to immutable fields such as age direction, category, or "
        "income-tax-payer status, and verifies every suggestion by re-running the same "
        "rule engine used for the decision. The document-gap agent ranks missing "
        "documents and states whether the document gate is actually blocking, as "
        "opposed to the applicant already failing an eligibility rule. On real pipeline "
        "outputs for IGNOAPS and PM-KISAN, the agents produce minimal, verified advice "
        "and honestly report blockers and no-op documents. The approach turns a "
        "rejection into a checkable plan without any model inference.",
        "Counterfactual explanations; document-gap analysis; verified advice; "
        "rule-based decision support; welfare schemes; explainable AI.",
        blocks)


# =============================================================================
# PAPER 4 - related papers shortlist
# =============================================================================
def related_papers():
    blocks = [
        ("h1", "How to use this list"),
        ("p", "This is a curated reading list for the YojanaBench project. It is "
              "grouped by theme. For each paper we give the citation, what it gives "
              "you, and how it relates to this project. Always verify the venue and "
              "DOI before submission; several of these are arXiv preprints or "
              "recently accepted conference papers."),
        ("callout", "<b>Read these five first:</b> (1) Sadowski and Chudziak 2025 "
                    "(closest method), (2) Jurayj et al. 2026 (logic-program tax "
                    "reasoning), (3) Vaishnavi and Paramarthalingam 2026 (Indian hybrid "
                    "RAG chatbot), (4) Blair-Stanek et al. 2026 (adversarial "
                    "verification), (5) Gao et al. 2023 (RAG survey).",
                    colors.HexColor("#eaf1f8"), BLUE),

        ("h1", "A. Closest Methodological Prior Art"),
        ("table",
         ["Paper", "What it gives you", "Relation to this project"],
         [
             ["A. Sadowski and J. A. Chudziak, \"On Verifiable Legal Reasoning: A "
              "Multi-Agent Framework with Formalized Knowledge Representations,\" "
              "arXiv:2509.00710, 2025.",
              "Two-stage neuro-symbolic legal reasoning (SOLAR): formalise statutes "
              "into an ontology, then apply it with symbolic inference; 76.4% vs "
              "18.8% on SARA numeric.",
              "Closest method. We reuse the separation of rule-reading from "
              "rule-applying, but target Indian welfare, add tri-state verdicts, "
              "incomplete records, verified advice, and an open benchmark."],
             ["W. Jurayj, N. Holzenberger, and B. Van Durme, \"Language Models and "
              "Logic Programs for Trustworthy Tax Reasoning,\" AAAI-26, "
              "arXiv:2508.21051.",
              "LLM translates tax statutes and facts into Prolog; a symbolic solver "
              "computes the answer; SARA benchmark.",
              "Shows the parse-then-solve pattern. We pre-formalise rules offline and "
              "drop the runtime parse step, trading generality for auditability."],
             ["A. Blair-Stanek, N. Holzenberger, and B. Van Durme, \"Can LLMs Identify "
              "Tax Abuse?\" AAAI-26, arXiv:2508.20097.",
              "Adversarial verification of legal analysis; every tested model produced "
              "false positives on steps an expert rejects.",
              "Motivates our independent second decision path and the rule that "
              "self-assessment is not verification."],
             ["E. Choi et al., \"Taxation Perspectives from Large Language Models: A "
              "Case Study on Additional Tax Penalties,\" arXiv:2503.03444, 2025 "
              "(v2 2026).",
              "300-item benchmark with graded difficulty and per-stage error analysis.",
              "Informs our edge-case tags and base-vs-edge reporting."],
         ], [5.4 * cm, 5.4 * cm, 5.8 * cm]),

        ("h1", "B. Indian Welfare-Scheme Access"),
        ("table",
         ["Paper", "What it gives you", "Relation to this project"],
         [
             ["V. Vaishnav and G. O. Nathan, \"Need of retrieval augmented generation "
              "for conversational assistants for government social welfare scheme "
              "popularization,\" Int. J. Sci. Res. Arch., vol. 13, no. 1, pp. "
              "1299-1312, 2024.",
              "RAG chatbot over about 2,980 schemes; retrieval reduces hallucination.",
              "Confirms grounded retrieval helps, but evaluates answers, not decisions."],
             ["P. C. Vaishnavi and A. Paramarthalingam, \"AI-Driven Chatbot for "
              "Government Scheme Accessibility in India Using Hybrid "
              "Retrieval-Augmented Generation with Large Language Models,\" IJIRT, "
              "2026.",
              "BM25 plus dense retrieval, cross-encoder reranking, rule-based "
              "personalisation over about 3,500 schemes.",
              "Closest Indian system. Its personalisation is a filter, not an auditor; "
              "we add the decision, the amount, and the proof."],
             ["A. Karunamurthy and S. Barath, \"AI-Driven Welfare Scheme Recommendation "
              "Using Random Forest and RAG,\" IJLTEMAS, 2026.",
              "Deterministic classifier decides; LLM explains.",
              "Architecturally close. We add a real answer key, tri-state verdicts, "
              "counterfactuals, and a leaderboard."],
             ["M. Bilal and G. Gopakumar, \"AgriGov: A Structured Multilingual Dataset "
              "Curation for Indian Government Schemes for Farmers,\" "
              "arXiv:2606.08272, 2026.",
              "Structured, multilingual scheme corpus (eligibility, process, "
              "documents, exclusions).",
              "Validates our schema design; we add verdict ground truth and an "
              "evaluation pipeline."],
             ["C. R. Chaitra, P. Voora, B. R. Bikkina et al., \"First Impressions from "
              "Comparing Form-Based and Conversational Interfaces for Public Service "
              "Access in India,\" HCI+NLP, 2025, pp. 60-71.",
              "Usability study comparing forms with a conversational prototype.",
              "Evaluates usability, not correctness; we add the scored decision."],
             ["Ministry of Agriculture and Farmers Welfare, \"AI Chatbot Launched for "
              "PM-KISAN,\" Press Information Bureau, 2024.",
              "Official scheme question-answering service.",
              "Evidence that scheme chat is a real government service."],
         ], [5.4 * cm, 5.2 * cm, 6.0 * cm]),

        ("h1", "C. Benchmarks and Evaluation Discipline"),
        ("table",
         ["Paper", "What it gives you", "Relation to this project"],
         [
             ["G. Mialon et al., \"GAIA: A Benchmark for General AI Assistants,\" "
              "arXiv:2311.12983, 2023.",
              "Real questions, exact answers, human-verified key, reproducible "
              "scoring.",
              "Template for our answer key and leaderboard."],
             ["A. Mathew, D. Karatzas, and C. V. Jawahar, \"DocVQA: A Dataset for VQA "
              "on Document Images,\" WACV 2021.",
              "Exact match and token-F1 over document questions.",
              "Source of our lexical metrics; we apply them to decisions."],
             ["Z. Fei et al., \"LawBench: Benchmarking Legal Knowledge of Large "
              "Language Models,\" 2024.",
              "Legal tasks organised by cognitive difficulty.",
              "Inspires our category and edge/base breakdown."],
             ["N. Guha et al., \"LegalBench: A Collaboratively Built Benchmark for "
              "Measuring Legal Reasoning in LLMs,\" 2024.",
              "Community-built legal-reasoning tasks with clear labels.",
              "Model for collaborative, label-driven benchmark design."],
         ], [5.4 * cm, 5.2 * cm, 6.0 * cm]),

        ("h1", "D. Methods: RAG and Multi-Agent Systems"),
        ("table",
         ["Paper", "What it gives you", "Relation to this project"],
         [
             ["Y. Gao et al., \"Retrieval-Augmented Generation for Large Language "
              "Models: A Survey,\" arXiv:2312.10997, 2023.",
              "Naive, advanced, and modular RAG taxonomy.",
              "Justifies our hybrid BM25 plus TF-IDF retrieval."],
             ["T. Guo et al., \"Large Language Model Based Multi-Agents: A Survey of "
              "Progress and Challenges,\" arXiv:2402.01680, 2024.",
              "Agent profiling, communication, capability acquisition.",
              "Our 11-agent pipeline is a concrete instance; we add the missing "
              "task-level scoring."],
         ], [5.4 * cm, 5.2 * cm, 6.0 * cm]),

        ("h1", "E. DBT, Leakage, and Fraud"),
        ("table",
         ["Paper", "What it gives you", "Relation to this project"],
         [
             ["Reserve Bank of India, \"MuleHunter.AI - AI/ML Solution for Mule "
              "Account Detection,\" Press Information Bureau, 2025.",
              "Central-bank mule-account detection product.",
              "Our mule-ring rule is a citizen-facing, explainable analogue."],
             ["O. Ahmad and A. Deodhar, \"Money-Mule Detection as a Relational "
              "Learning Problem: A Study on the RBIH NFPC Dataset,\" arXiv:2610.21314, "
              "2026.",
              "Relational learning over account-level mule data.",
              "Bank-internal and aggregate; we join a complaint to the ledger and a "
              "notice."],
             ["\"Impact Assessment of the Direct Benefit Transfer Scheme in India: A "
              "Case Study of Haryana,\" Int. J. Curr. Res. Technol., 2023.",
              "Empirical measurement of DBT leakage.",
              "Motivates per-citizen traceability."],
             ["\"Leveraging AI and ML to Enhance the Integrity and Efficiency of "
              "India's Social Protection and DBT Systems,\" Int. J. Comput. Sci. Inf. "
              "Tech., 2025.",
              "System-level view of AI for DBT integrity.",
              "We add a deterministic, offline grievance trace."],
         ], [5.4 * cm, 5.2 * cm, 6.0 * cm]),

        ("h1", "What to cite for each part of the project"),
        ("table",
         ["Project part", "Best citations"],
         [
             ["Tri-state decision engine",
              "Sadowski and Chudziak 2025; Jurayj et al. 2026"],
             ["Clause-cited provenance",
              "Sadowski and Chudziak 2025; LegalBench 2024"],
             ["Independent verification",
              "Blair-Stanek et al. 2026; Sadowski and Chudziak 2025"],
             ["Benchmark and metrics",
              "GAIA 2023; DocVQA 2021; LawBench 2024"],
             ["Indian scheme access",
              "Vaishnav and Nathan 2024; Vaishnavi and Paramarthalingam 2026; "
              "Karunamurthy and Barath 2026; Bilal and Gopakumar 2026"],
             ["Retrieval and agents",
              "Gao et al. 2023; Guo et al. 2024"],
             ["DBT money trace",
              "RBI MuleHunter.AI 2025; Ahmad and Deodhar 2026"],
         ], [6.0 * cm, 10.6 * cm]),
        ("p", "<b>Note.</b> This list is a starting point, not a substitute for "
              "reading the papers. Confirm all bibliographic details, and check whether "
              "any newer version has appeared before you submit.", SMALL),
    ]
    return build_doc(
        "Related_Papers_Shortlist.pdf",
        "YojanaBench - related papers",
        "Related Research Papers for YojanaBench: A Curated Reading List",
        "Companion document - literature to read and cite",
        "YojanaBench project team<br/>Alard College of Engineering and Management, "
        "Pune, India",
        "A grouped reading list for a project on auditable Indian welfare-scheme "
        "decision reasoning. It covers the closest methodological prior art "
        "(ontology-based and logic-program statutory reasoning), Indian "
        "welfare-scheme chatbots and datasets, benchmark and evaluation discipline, "
        "RAG and multi-agent methods, and Direct Benefit Transfer leakage and fraud. "
        "For each entry the list states what the paper gives you and how it relates "
        "to YojanaBench, followed by a citation map from project components to the "
        "best references.",
        "Related work; literature review; welfare schemes; verifiable reasoning; "
        "retrieval-augmented generation; DBT fraud.",
        blocks)


def build_all(two_column=False):
    global TWO_COL
    TWO_COL = two_column
    outs = [
        paper_money_trace(),
        paper_benchmark(),
        paper_advisor(),
    ]
    if not two_column:
        outs.append(related_papers())
    return outs


if __name__ == "__main__":
    import sys
    two = "--two-col" in sys.argv or "--ieee" in sys.argv
    outs = build_all(two)
    print("\nGenerated %d PDFs:" % len(outs))
    for o in outs:
        print(" -", o)
