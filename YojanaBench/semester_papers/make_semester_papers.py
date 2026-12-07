"""Build the two syllabus-aligned semester papers for YojanaBench.

Outputs (in this folder):
  Sem1_LiteratureSurvey_Design.pdf
  Sem2_Methods_Results_Analysis.pdf
  Submission_Checklist.pdf

The two A4 papers use an IEEE-style two-column layout. US-Letter IEEE
conference versions are built separately with make_sem1_ieee.py and
make_sem2_ieee.py. All numbers are taken from the regenerated 241-item
reports, not from older drafts.

Run:  python semester_papers/make_semester_papers.py
"""
import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate, Frame, FrameBreak, Image, KeepTogether,
    NextPageTemplate, PageTemplate, Paragraph, Spacer, Table, TableStyle,
)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FIG_DIR = os.path.join(HERE, "figures")
RES_FIG = os.path.join(ROOT, "docs", "figures")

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
                      fontSize=9.0, leading=12.6, textColor=INK, spaceAfter=4.2,
                      alignment=TA_LEFT)
SMALL = ParagraphStyle("Small", parent=BODY, fontSize=7.6, leading=10.0,
                       textColor=MUTED)
TITLE = ParagraphStyle("Title", parent=BODY, fontName="Helvetica-Bold",
                       fontSize=18, leading=22, textColor=NAVY, spaceAfter=3)
SUBTITLE = ParagraphStyle("Subtitle", parent=BODY, fontName="Helvetica",
                          fontSize=10, leading=13.5, textColor=MUTED,
                          spaceAfter=5)
AUTHORS = ParagraphStyle("Authors", parent=BODY, fontName="Helvetica",
                         fontSize=8.6, leading=11.6, textColor=INK,
                         spaceAfter=2)
H1 = ParagraphStyle("H1", parent=BODY, fontName="Helvetica-Bold", fontSize=12,
                    leading=15, textColor=NAVY, spaceBefore=9, spaceAfter=4,
                    keepWithNext=1)
H2 = ParagraphStyle("H2", parent=BODY, fontName="Helvetica-Bold",
                    fontSize=9.9, leading=12.8, textColor=BLUE, spaceBefore=5,
                    spaceAfter=2.5, keepWithNext=1)
BULLET = ParagraphStyle("Bullet", parent=BODY, leftIndent=12, bulletIndent=3,
                        spaceAfter=2.5)
NUM = ParagraphStyle("Num", parent=BODY, leftIndent=15, bulletIndent=2,
                     spaceAfter=3)
REF = ParagraphStyle("Ref", parent=BODY, fontSize=7.0, leading=8.7,
                     leftIndent=10, firstLineIndent=-10, spaceAfter=1.2)
TABLE_HEAD = ParagraphStyle("TH", parent=BODY, fontName="Helvetica-Bold",
                            fontSize=7.0, leading=8.6, textColor=colors.white,
                            spaceAfter=0)
TABLE_BODY = ParagraphStyle("TB", parent=BODY, fontSize=6.8, leading=8.6,
                            spaceAfter=0)
CAPTION = ParagraphStyle("Caption", parent=BODY, fontName="Helvetica",
                         fontSize=6.9, leading=8.7, textColor=MUTED,
                         alignment=TA_CENTER, spaceBefore=2, spaceAfter=1)
ALGO = ParagraphStyle("Algo", parent=BODY, fontName="Courier", fontSize=6.4,
                      leading=8.0, textColor=INK, spaceAfter=0)


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def P(t, s=BODY):
    return Paragraph(t, s)


def bullets(items, s=BULLET):
    return [Paragraph(x, s, bulletText="\u2022") for x in items]


def numbered(items):
    return [Paragraph(x, NUM, bulletText="%d." % i)
            for i, x in enumerate(items, 1)]


def table(header, rows, widths, fs=6.8, head_bg=NAVY, target_width=None):
    head_s = ParagraphStyle("THx", parent=TABLE_HEAD, fontSize=fs,
                            leading=fs * 1.25)
    body_s = ParagraphStyle("TBx", parent=TABLE_BODY, fontSize=fs,
                            leading=fs * 1.28)
    if target_width:
        scale = target_width / float(sum(widths))
        widths = [w * scale for w in widths]
    data = [[Paragraph(h, head_s) for h in header]]
    for r in rows:
        data.append([c if isinstance(c, Paragraph) else Paragraph(str(c), body_s)
                     for c in r])
    t = Table(data, colWidths=widths, repeatRows=1)
    st = [
        ("BACKGROUND", (0, 0), (-1, 0), head_bg),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#c9d4e2")),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 2.6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.6),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            st.append(("BACKGROUND", (0, i), (-1, i), LIGHT2))
    t.setStyle(TableStyle(st))
    return t


def figure(path, caption, width):
    if os.path.isabs(path):
        full = path
    elif os.path.exists(os.path.join(FIG_DIR, path)):
        full = os.path.join(FIG_DIR, path)
    else:
        full = os.path.join(RES_FIG, path)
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
        ("TOPPADDING", (0, 0), (-1, -1), 0.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0.5),
    ]))
    t.splitByRow = 0
    return t


def callout(text, bg=LIGHT, border=BLUE, width=None, s=BODY):
    t = Table([[Paragraph(text, s)]], colWidths=[width or (8.4 * cm)])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("BOX", (0, 0), (-1, -1), 0.8, border),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def algo(title, lines, width):
    head = ParagraphStyle("AlgoH", parent=TABLE_HEAD, fontSize=7.0,
                          leading=8.4)
    body = Paragraph("<br/>".join(esc(x) for x in lines), ALGO)
    t = Table([[Paragraph(title, head)], [body]], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#f4f7fb")),
        ("BOX", (0, 0), (-1, -1), 0.6, NAVY),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def make_footer(short_title):
    def footer(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#d7dee8"))
        canvas.setLineWidth(0.5)
        canvas.line(1.6 * cm, 1.4 * cm, A4[0] - 1.6 * cm, 1.4 * cm)
        canvas.setFont("Helvetica", 7.2)
        canvas.setFillColor(MUTED)
        canvas.drawString(1.6 * cm, 0.95 * cm, short_title)
        canvas.drawRightString(A4[0] - 1.6 * cm, 0.95 * cm,
                               "Page %d" % doc.page)
        canvas.restoreState()
    return footer


OUT_DIR = HERE


def build_two_col(filename, short_title, title, subtitle, authors, abstract,
                  keywords, blocks):
    out = os.path.join(OUT_DIR, filename)
    side = 1.55 * cm
    doc = BaseDocTemplate(out, pagesize=A4, leftMargin=side, rightMargin=side,
                          topMargin=1.45 * cm, bottomMargin=1.75 * cm,
                          title=title, author="YojanaBench project")

    def header_flowables(width):
        items = [P(title, TITLE)]
        if subtitle:
            items.append(P(subtitle, SUBTITLE))
        items.append(P(authors, AUTHORS))
        items.append(Spacer(1, 4))
        items.append(callout("<b>Abstract.</b> " + abstract,
                             bg=colors.HexColor("#eaf1f8"), border=BLUE,
                             width=width))
        items.append(Spacer(1, 3))
        items.append(P("<b>Index Terms.</b> " + keywords, SMALL))
        items.append(Spacer(1, 2))
        return items

    gap = 0.62 * cm
    content_w = A4[0] - 2 * side
    colw = (content_w - gap) / 2.0
    header_story = header_flowables(content_w - 0.2 * cm)
    used = sum(it.wrap(content_w, 100000)[1] + it.getSpaceBefore()
               + it.getSpaceAfter() for it in header_story)
    header_h = used + 0.35 * cm
    body_h = A4[1] - 1.45 * cm - 1.75 * cm - header_h - 0.2 * cm
    hdr = Frame(side, A4[1] - 1.45 * cm - header_h, content_w, header_h,
                leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    fl = Frame(side, 1.75 * cm, colw, body_h, id="l")
    fr = Frame(side + colw + gap, 1.75 * cm, colw, body_h, id="r")
    full_h = A4[1] - 1.45 * cm - 1.75 * cm
    l2 = Frame(side, 1.75 * cm, colw, full_h, id="l2")
    r2 = Frame(side + colw + gap, 1.75 * cm, colw, full_h, id="r2")
    doc.addPageTemplates([
        PageTemplate(id="first", frames=[hdr, fl, fr],
                     onPage=make_footer(short_title)),
        PageTemplate(id="later", frames=[l2, r2],
                     onPage=make_footer(short_title)),
    ])
    story = [NextPageTemplate("later")] + header_story + [FrameBreak()]

    skip = set()
    for idx, b in enumerate(blocks):
        if idx in skip:
            continue
        k = b[0]
        if k in ("h1", "h2"):
            style = H1 if k == "h1" else H2
            nxt = blocks[idx + 1] if idx + 1 < len(blocks) else None
            nxt2 = blocks[idx + 2] if idx + 2 < len(blocks) else None
            if (k == "h1" and nxt and nxt[0] == "h2"
                    and nxt2 and nxt2[0] == "table"):
                fs = nxt2[4] if len(nxt2) > 4 else 6.8
                flow = [P(b[1], H1), P(nxt[1], H2),
                        table(nxt2[1], nxt2[2], nxt2[3], fs=fs,
                              target_width=colw)]
                cap = blocks[idx + 3] if idx + 3 < len(blocks) else None
                if (cap and cap[0] == "p" and len(cap) >= 3
                        and cap[2] is SMALL):
                    flow.append(Spacer(1, 2))
                    flow.append(P(cap[1], SMALL))
                    skip.add(idx + 3)
                story.append(KeepTogether(flow))
                story.append(Spacer(1, 4))
                skip.add(idx + 1)
                skip.add(idx + 2)
            elif nxt and nxt[0] == "figure":
                w = min(float(nxt[3]) * cm, colw)
                flow = [P(b[1], style), Spacer(1, 2),
                        figure(nxt[1], nxt[2], w), Spacer(1, 4)]
                story.append(KeepTogether(flow))
                skip.add(idx + 1)
            elif nxt and nxt[0] == "table":
                fs = nxt[4] if len(nxt) > 4 else 6.8
                flow = [P(b[1], style),
                        table(nxt[1], nxt[2], nxt[3], fs=fs,
                              target_width=colw)]
                cap = blocks[idx + 2] if idx + 2 < len(blocks) else None
                if (cap and cap[0] == "p" and len(cap) >= 3
                        and cap[2] is SMALL):
                    flow.append(Spacer(1, 2))
                    flow.append(P(cap[1], SMALL))
                    skip.add(idx + 2)
                story.append(KeepTogether(flow))
                story.append(Spacer(1, 4))
                skip.add(idx + 1)
            else:
                story.append(P(b[1], style))
        elif k == "p":
            story.append(P(b[1]))
        elif k == "b":
            story.extend(bullets(b[1]))
        elif k == "n":
            story.extend(numbered(b[1]))
        elif k == "table":
            fs = b[4] if len(b) > 4 else 6.8
            flow = [table(b[1], b[2], b[3], fs=fs, target_width=colw)]
            nxt = blocks[idx + 1] if idx + 1 < len(blocks) else None
            if (nxt and nxt[0] == "p" and len(nxt) >= 3
                    and nxt[2] is SMALL):
                flow.append(Spacer(1, 2))
                flow.append(P(nxt[1], SMALL))
                skip.add(idx + 1)
            story.append(KeepTogether(flow))
            story.append(Spacer(1, 4))
        elif k == "figure":
            w = min(float(b[3]) * cm, colw)
            story.append(Spacer(1, 2))
            story.append(figure(b[1], b[2], w))
            story.append(Spacer(1, 4))
        elif k == "callout":
            story.append(callout(b[1], bg=b[2] if len(b) > 2 else LIGHT,
                                 border=b[3] if len(b) > 3 else BLUE,
                                 width=colw))
            story.append(Spacer(1, 3))
        elif k == "algo":
            story.append(Spacer(1, 2))
            story.append(algo(b[1], b[2], colw))
            story.append(Spacer(1, 4))
        elif k == "refs":
            story.append(P("References", H1))
            for i, r in enumerate(b[1], 1):
                story.append(P("[%d] %s" % (i, r), REF))
        elif k == "spacer":
            story.append(Spacer(1, b[1]))
    doc.build(story)
    print("wrote", out)
    return out


AUTHORS_LINE = (
    "Mansi Patil, Prachi Landge, Shweta Nakhate, Om Bhavsar<br/>"
    "Guide: Prof. Disha Nagpure<br/>"
    "Department of Artificial Intelligence and Machine Learning, "
    "Alard College of Engineering and Management, Pune, India")

SUBTITLE_SEM = ("Syllabus-aligned project paper - SPPU B.E. (Artificial "
                "Intelligence and Machine Learning), 2020 course")

REFS = [
    'Government of India, "myScheme: National scheme portal," '
    'https://www.myscheme.gov.in, accessed 2026.',
    'V. Vaishnav and G. O. Nathan, "Need of retrieval augmented generation '
    'for conversational assistants for government social welfare scheme '
    'popularization," Int. J. Sci. Res. Arch., vol. 13, no. 1, pp. 1299-1312, '
    '2024.',
    'P. C. Vaishnavi and A. Paramarthalingam, "AI-driven chatbot for '
    'government scheme accessibility in India using hybrid retrieval-augmented '
    'generation with large language models," Int. J. Innov. Res. Technol., '
    '2024.',
    'A. Karunamurthy and S. Barath, "AI-driven welfare scheme recommendation '
    'using random forest and RAG," IJLTEMAS, 2026.',
    'M. Bilal and G. Gopakumar, "AgriGov: A structured multilingual dataset '
    'curation for Indian government schemes for farmers," arXiv:2606.08272, '
    '2026.',
    'C. R. Chaitra, P. Voora, B. R. Bikkina et al., "First impressions from '
    'comparing form-based and conversational interfaces for public service '
    'access in India," in Proc. Fourth Workshop on Bridging Human-Computer '
    'Interaction and Natural Language Processing (HCI+NLP), 2025, pp. 60-71.',
    'Y. Gao, Y. Xiong, X. Gao et al., "Retrieval-augmented generation for large '
    'language models: A survey," 2023, arXiv:2312.10997.',
    'T. Guo, X. Chen, Y. Wang et al., "Large language model based multi-agents: '
    'A survey of progress and challenges," 2024, arXiv:2402.01680.',
    'G. Mialon, C. Fourrier, C. Swift, T. Wolf, Y. LeCun, and T. Scialom, '
    '"GAIA: A benchmark for general AI assistants," 2023, arXiv:2311.12983.',
    'M. Mathew, D. Karatzas, and C. V. Jawahar, "DocVQA: A dataset for VQA on '
    'document images," in Proc. IEEE/CVF Winter Conf. Appl. Comput. Vis. '
    '(WACV), 2021, pp. 510-517.',
    'Z. Fei, X. Shen, D. Zhu et al., "LawBench: Benchmarking legal knowledge of '
    'large language models," 2024, arXiv:2309.16289.',
    'N. Guha, J. Nyarko, D. E. Ho et al., "LegalBench: A collaboratively built '
    'benchmark for measuring legal reasoning in LLMs," 2024, arXiv:2308.11462.',
    'W. Jurayj, N. Holzenberger, and B. Van Durme, "Language models and logic '
    'programs for trustworthy tax reasoning," in Proc. AAAI Conf. Artif. '
    'Intell. (AAAI-26), 2026, arXiv:2508.21051.',
    'A. Sadowski and J. A. Chudziak, "On verifiable legal reasoning: A '
    'multi-agent framework with formalized knowledge representations," '
    'arXiv:2509.00710, 2025, doi: 10.1145/3746252.3761057.',
    'E. Choi, Y. Suh, S. Lee, H. Oh, J. Kang, W. Hur, H. Park, and W. Hwang, '
    '"Taxation perspectives from large language models: A case study on '
    'additional tax penalties," arXiv:2503.03444, 2025 (v2, 2026).',
    'A. Blair-Stanek, N. Holzenberger, and B. Van Durme, "Can LLMs identify tax '
    'abuse?" in Proc. AAAI Conf. Artif. Intell. (AAAI-26), 2026, '
    'arXiv:2508.20097.',
    '"Impact assessment of the Direct Benefit Transfer scheme in India: A case '
    'study of Haryana," Int. J. Curr. Res. Technol., 2023.',
    '"Leveraging artificial intelligence and machine learning to enhance the '
    'integrity and efficiency of India\'s social protection and direct benefit '
    'transfer systems," Int. J. Comput. Sci. Inf. Tech., 2025.',
    'O. Ahmad and A. Deodhar, "Money-mule detection as a relational learning '
    'problem: A study on the RBIH NFPC dataset," arXiv:2610.21314, 2026.',
    'Reserve Bank of India, "MuleHunter.AI - AI/ML solution for mule account '
    'detection," Press Information Bureau, Government of India, 2025.',
    'S. Ramathilagam et al., "AI-driven conversational agent for enhancing '
    'government schemes," in Proc. IEEE Int. Conf. Commun. Inf. Eng. Sci. '
    '(ICCIES), 2025, doi: 10.1109/ICCIES63851.2025.11033042.',
]


# =============================================================================
# SEMESTER 1 PAPER - literature survey and detailed design
# =============================================================================
def paper_sem1(build=True):
    blocks = []
    a = blocks.append

    a(("h1", "1. Introduction"))
    a(("h2", "1.1 Problem Statement"))
    a(("p",
       "India operates more than three thousand central and state welfare "
       "schemes, yet a citizen still has to answer three different questions "
       "before receiving a benefit: which scheme applies, whether the "
       "eligibility clauses are satisfied, and how much money should arrive. "
       "Existing portals solve the first question. myScheme performs "
       "discovery, and recent conversational systems answer scheme questions "
       "with retrieval-augmented generation (RAG) [1]-[6]. None of them "
       "returns an auditable decision: a verdict with the exact clause that "
       "produced it, a computed amount, an explicit statement when the record "
       "is incomplete, and a trace of the payment after disbursement. The gap "
       "is therefore not a shortage of information but a shortage of "
       "verifiable decisions."))

    a(("h2", "1.2 Motivation"))
    a(("p",
       "An eligibility decision has legal and financial consequences. A wrong "
       "verdict denies a family a pension; a wrong amount silently "
       "under-credits a scholarship; a missing document is reported as a "
       "rejection instead of a request for information. Because a language "
       "model can generate a fluent but unverifiable answer, the decision and "
       "the arithmetic must be separated from the language. A second, "
       "independent path should re-derive the verdict, and advice such as "
       "\"change your age\" or \"submit this document\" should be checked by "
       "re-running the rules before it is shown. Finally, the post-disbursement "
       "question - the government says it paid, so where is the money - is "
       "not addressed by any scheme assistant."))

    a(("h2", "1.3 Objectives"))
    a(("n", [
        "Survey scheme-discovery, benchmark, verifiable-reasoning and "
        "DBT-fraud literature and record the capability gaps.",
        "Specify functional and non-functional requirements for an auditable "
        "welfare decision-support system.",
        "Design a tri-state rule engine that treats incomplete records as a "
        "first-class <i>needs_info</i> outcome.",
        "Design deterministic entitlement computation and an independent "
        "verification path.",
        "Design verified counterfactual advice, document-gap analysis and a "
        "seven-agent DBT money trace.",
        "Produce the architecture, data-flow, use-case, data and schedule "
        "artefacts needed for Semester 2 implementation.",
    ]))

    a(("h2", "1.4 Scope and Limitations"))
    a(("b", [
        "Scope: 35 schemes (34 central, 1 Maharashtra), 241 benchmark items, "
        "20 DBT transactions and 12 beneficiary profiles, all encoded offline.",
        "Guideline documents are rendered from structured schemas; they are "
        "stand-ins for official PDFs and are labelled as such.",
        "English-only interaction in this version; Hindi and Marathi are "
        "future work.",
        "No live Aadhaar authentication, bank API or payment initiation; the "
        "DBT ledger is a realistic mock with ground-truth diversions.",
    ]))

    a(("h1", "2. Literature Survey"))
    a(("h2", "2.1 Search Method"))
    a(("p",
       "IEEE Xplore, ACM Digital Library, arXiv, Springer and official "
       "government portals were searched for work published between 2020 and "
       "2026. Keywords combined <i>welfare scheme</i>, <i>retrieval-augmented "
       "generation</i>, <i>legal reasoning</i>, <i>benchmark</i>, <i>direct "
       "benefit transfer</i> and <i>mule account</i>. Papers were included if "
       "they contributed a scheme interface, a benchmark, a verifiable "
       "reasoning method or a DBT fraud method. Eleven primary papers were "
       "retained, together with nine recent benchmark, tool and DBT references "
       "[7]-[21]."))

    a(("h2", "2.2 Scheme Discovery and Conversational Access"))
    a(("p",
       "myScheme is the national discovery portal and exposes a rule-based "
       "eligibility filter [1]. Vaishnav and Nathan [2] show that RAG reduces "
       "hallucination for welfare-scheme popularisation over roughly 2,980 "
       "scraped schemes. Vaishnavi and Paramarthalingam [3] add BM25 plus dense "
       "retrieval, cross-encoder reranking and rule-based personalisation over "
       "about 3,500 schemes. Karunamurthy and Barath [4] use a random-forest "
       "classifier to decide and an LLM only to explain, which is the closest "
       "Indian architectural cousin of YojanaBench. AgriGov [5] contributes a "
       "trilingual structured corpus with eligibility, process, documents and "
       "exclusions. Chaitra et al. [6] compare form-based and conversational "
       "interfaces with 15 users and show a usability advantage. The common "
       "limitation is that these systems evaluate retrieval or usability, not "
       "the correctness of a decision against a shared key."))

    a(("h2", "2.3 Benchmarks and Evaluation Discipline"))
    a(("p",
       "GAIA [9] established human-verified exact answers and reproducible "
       "scoring for general assistants. DocVQA [10] introduced the exact-match "
       "and token-F1 vocabulary for document question answering. LawBench [11] "
       "organises legal tasks by cognitive difficulty, and LegalBench [12] "
       "shows how a collaboratively built benchmark can measure legal "
       "reasoning. These benchmarks supply the measurement discipline that "
       "welfare-scheme systems lack, but none scores a benefit decision with a "
       "verdict, a computed amount and cited clauses. RAG and multi-agent "
       "surveys [7], [8] describe the architectures without providing a "
       "domain-specific answer key."))
    a(("table",
       ["Work", "Verd.", "Amt.", "Needs", "Cites", "Verif.", "Trace"],
       [
           ["myScheme [1]", "Part", "No", "No", "Part", "No", "No"],
           ["Vaishnav [2]", "No", "No", "No", "No", "No", "No"],
           ["Hybrid-RAG [3]", "No", "Part", "No", "No", "No", "No"],
           ["RF + RAG [4]", "Part", "No", "No", "No", "No", "No"],
           ["AgriGov [5]", "No", "No", "No", "Part", "No", "No"],
           ["GAIA / DocVQA [9], [10]", "No", "No", "No", "No", "No", "No"],
           ["LawBench / LegalBench [11], [12]", "Part", "Part", "No", "Part",
            "No", "No"],
           ["Jurayj / SOLAR [13], [14]", "Yes", "Yes", "No", "Part", "Part",
            "No"],
           ["YojanaBench", "Yes", "Yes", "Yes", "Yes", "Yes", "Yes"],
       ],
       [2.75, 0.72, 0.66, 0.74, 0.66, 0.72, 0.66], 5.8))
    a(("p", "<i>Table 1. Capability comparison. Yes = supported; Part = partial "
           "or analogous; No = not addressed.</i>", SMALL))

    a(("h2", "2.4 Verifiable and Rule-Grounded Reasoning"))
    a(("p",
       "Jurayj et al. [13] translate US tax statutes into Prolog programs and "
       "solve them symbolically, separating interpretation from deduction. "
       "Sadowski and Chudziak [14] formalise statutes into an ontology queried "
       "by a multi-agent pipeline and lift foundation-model accuracy on the "
       "SARA benchmark from 18.8% to 76.4%. PLAT [15] provides graded tax "
       "items and stage-wise error analysis, while Shelter Check [16] shows "
       "that self-assessment is not verification: every tested model produced "
       "false positives on adversarial tax steps while an expert found none. "
       "These results directly motivate two design rules in this project: the "
       "decision must be computed outside the language model, and a second "
       "independent path must check it."))

    a(("h2", "2.5 DBT Leakage and Fraud"))
    a(("p",
       "Studies of Direct Benefit Transfer report aggregate leakage and "
       "delivery gaps [17], [18]. Bank-side work detects mule accounts with "
       "machine learning [19], and Ahmad and Deodhar [20] formulate money-mule "
       "detection as relational learning over account graphs; the Reserve Bank "
       "of India has deployed MuleHunter.AI for the same purpose [21]. All of "
       "this work is aggregate or bank-internal. None joins a citizen "
       "complaint to a sanction order, a ledger entry and a credit record and "
       "returns a citizen-facing verdict with a routed notice."))

    a(("h2", "2.6 Summary of Gaps"))
    a(("b", [
        "No open benchmark scores welfare-scheme <i>decisions</i> with a "
        "verdict, a computed amount and cited clauses.",
        "Incomplete records are treated as errors rather than as a named "
        "<i>needs_info</i> state with missing fields.",
        "Advice is generated but not verified by re-running the rules.",
        "Entitlement arithmetic is delegated to the language model.",
        "No scheme tool traces a payment per citizen after disbursement.",
    ]))

    a(("h1", "3. Feasibility Study"))
    a(("h2", "3.1 Technical Feasibility"))
    a(("p",
       "The system is implemented in Python with FastAPI and a browser "
       "dashboard. Retrieval uses BM25 and TF-IDF cosine similarity in pure "
       "Python, so no vector database or GPU is required. The rule engine is "
       "deterministic and the optional local model (Ollama) is not on the "
       "decision path. Report generation uses ReportLab, and the benchmark is "
       "scored from CSV and JSON files. Every component runs on a standard "
       "laptop, which makes the work reproducible and zero-cost."))

    a(("h2", "3.2 Economic Feasibility"))
    a(("table",
       ["Item", "Choice", "Cost"],
       [
           ["Hardware", "Existing laptop (i5, 8 GB RAM, 256 GB SSD)", "Rs. 0"],
           ["Software", "Python, FastAPI, ReportLab, pytest (open source)",
            "Rs. 0"],
           ["Model", "Optional local Ollama model; deterministic fallback",
            "Rs. 0"],
           ["Hosting", "Localhost / college LAN", "Rs. 0"],
           ["Total recurring cost", "Offline, no paid API", "Rs. 0"],
       ],
       [1.5, 4.6, 1.0], 6.6))
    a(("p", "<i>Table 2. Cost estimate.</i>", SMALL))

    a(("h2", "3.3 Operational Feasibility"))
    a(("p",
       "A role-based portal separates beneficiaries from officials. Officials "
       "can review low-confidence cases and record approvals; beneficiaries "
       "see only their own complaints. The system works without internet, "
       "which matters for common service centres and field offices. The "
       "remaining operational risk is data maintenance when scheme rules "
       "change, addressed by keeping each rule in a versioned JSON file."))

    a(("h2", "3.4 Effort Estimation and Schedule"))
    a(("table",
       ["Phase", "Hours", "Main output"],
       [
           ["Literature survey", "80", "Gap matrix and reference set"],
           ["Requirements and SRS", "60", "FR/NFR catalogue"],
           ["System and detailed design", "100", "Architecture and diagrams"],
           ["Data encoding", "160", "35 schemes, 241 QA items"],
           ["Module implementation", "320", "Decision, advice, trace modules"],
           ["Benchmark and evaluation", "120", "Metrics and ablations"],
           ["Papers, report and checks", "100", "Two papers and report"],
           ["Total", "940", "About 235 hours per student"],
       ],
       [2.25, 0.85, 4.0], 6.6))
    a(("p", "<i>Table 3. Effort estimate for a four-student team over twelve "
           "months.</i>", SMALL))

    a(("h1", "4. System Requirements"))
    a(("h2", "4.1 Functional Requirements"))
    a(("table",
       ["ID", "Requirement", "Priority"],
       [
           ["FR1", "Accept a citizen profile and normalise aliases and units.",
            "High"],
           ["FR2", "Retrieve scheme clauses with clause identifiers preserved.",
            "High"],
           ["FR3", "Evaluate each clause as true, false or unknown.", "High"],
           ["FR4", "Return eligible, ineligible or needs_info with named "
            "missing fields.", "High"],
           ["FR5", "Compute the entitlement amount in code.", "High"],
           ["FR6", "Re-derive the decision on an independent path and report "
            "disagreement.", "High"],
           ["FR7", "Generate verified counterfactual advice and flag "
            "immutable blockers.", "Medium"],
           ["FR8", "Rank missing documents and state whether they can change "
            "the verdict.", "Medium"],
           ["FR9", "Trace a DBT payment and detect a shared mule account.",
            "Medium"],
           ["FR10", "Score submissions and publish a leaderboard.", "Medium"],
       ],
       [0.8, 6.1, 0.95], 6.6))
    a(("p", "<i>Table 4. Functional requirements.</i>", SMALL))

    a(("h2", "4.2 Non-Functional Requirements"))
    a(("table",
       ["ID", "Requirement", "Acceptance measure"],
       [
           ["NFR1", "Auditability", "Every verdict cites clause IDs"],
           ["NFR2", "Determinism", "Same input yields the same decision"],
           ["NFR3", "Reproducibility", "One command rebuilds all reports"],
           ["NFR4", "Offline and zero cost", "No paid API on the decision path"],
           ["NFR5", "Usability", "Decision and reasons on one screen"],
           ["NFR6", "Privacy", "Only last four digits of identifiers stored"],
       ],
       [0.8, 2.6, 4.4], 6.6))
    a(("p", "<i>Table 5. Non-functional requirements.</i>", SMALL))

    a(("h2", "4.3 SRS Organisation"))
    a(("p",
       "The Software Requirements Specification follows the IEEE 830 "
       "structure: introduction (purpose, scope, definitions), overall "
       "description (product perspective, functions, user classes, operating "
       "environment), specific requirements (external interfaces, functional "
       "requirements FR1-FR10, performance and quality requirements "
       "NFR1-NFR6), and appendices containing the data dictionary and the "
       "traceability matrix from requirements to modules."))

    a(("h2", "4.4 Hardware and Software Environment"))
    a(("table",
       ["Component", "Specification"],
       [
           ["Processor / memory", "Intel Core i5 or equivalent, 8 GB RAM"],
           ["Storage", "256 GB SSD"],
           ["Operating system", "Windows 10/11, Ubuntu 20.04 or later"],
           ["Language and API", "Python 3.11, FastAPI, Uvicorn"],
           ["Data and retrieval", "JSON, CSV, BM25, TF-IDF (pure Python)"],
           ["Reporting", "ReportLab, PyMuPDF, pypdf"],
           ["Testing", "pytest"],
       ],
       [1.9, 5.8], 6.6))
    a(("p", "<i>Table 6. Development and test environment.</i>", SMALL))

    a(("h1", "5. Proposed System and Expected Outcomes"))
    a(("p",
       "YojanaBench is a decision-support system, not a chatbot. A request "
       "enters through the dashboard or the REST API, is normalised, and is "
       "matched to a structured scheme. The rule engine evaluates every "
       "eligibility clause in three-valued logic, the entitlement module "
       "computes the amount with the scheme formula, and a separate verifier "
       "re-derives the decision. The orchestrator then produces a verdict card "
       "with reasons, cited clauses, missing fields and the next action. The "
       "advisory modules add counterfactual and document-gap advice, and the "
       "trace module follows a payment from sanction to credit."))
    a(("p",
       "The expected outcomes for Semester 2 are: verdict accuracy above 99% "
       "on the 164 scorable items, zero absolute entitlement error, complete "
       "clause citations, verified advice that never recommends an ineffective "
       "change, a working seven-agent DBT trace, and a public leaderboard that "
       "scores any submission on the same 241 items. To our knowledge this is "
       "one of the first open, auditable benchmarks for welfare-scheme "
       "decision reasoning; it is not claimed to be the first scheme finder "
       "and the method of separating rules from language is explicitly "
       "precedented [13], [14]."))

    a(("h1", "6. System Architecture and Initial Design"))
    a(("h2", "6.1 Layered Architecture"))
    a(("figure", "fig_architecture.png",
       "Fig. 1. Layered architecture. The language model, when enabled, is "
       "confined to explanation and never computes the decision.", 8.3))
    a(("p",
       "The architecture has six layers (Fig. 1). The presentation layer hosts "
       "the dashboard, the command line and the REST API. The application "
       "layer contains FastAPI routes, authentication and the case store. The "
       "decision core is fully deterministic: intake, retrieval, entitlement, "
       "verification and orchestration. The advisory and trace layer holds the "
       "counterfactual advisor, the document-gap analyser and the seven-agent "
       "DBT trace. The data layer stores 35 schemes, 241 QA items, 62 cases "
       "and 20 DBT transactions. The evaluation layer scores submissions and "
       "publishes the leaderboard."))

    a(("h2", "6.2 Context Diagram (DFD Level 0)"))
    a(("figure", "fig_dfd0.png",
       "Fig. 2. DFD level 0 (context diagram) with external entities and data "
       "stores.", 8.2))
    a(("p",
       "Fig. 2 shows the system as a single process with four external "
       "entities: the applicant, the caseworker, the administrator and the "
       "third-party evaluator. The applicant supplies a profile and receives a "
       "verdict with reasons and advice. The caseworker reviews cases and "
       "receives a report. The administrator maintains scheme data. The "
       "evaluator submits predictions and receives scores. Four data stores "
       "hold the scheme corpus, the QA benchmark, the DBT ledger and the "
       "results."))

    a(("h2", "6.3 Process Decomposition (DFD Level 1)"))
    a(("figure", "fig_dfd1.png",
       "Fig. 3. DFD level 1. The shaded processes are the independent "
       "decision and verification paths.", 8.0))
    a(("p",
       "The context process is decomposed into eight processes (Fig. 3): "
       "intake and normalisation, retrieval and grounding, tri-state "
       "eligibility evaluation, entitlement computation, independent "
       "verification, advisory generation, DBT tracing, and reporting and "
       "scoring. Processes 3.0 and 5.0 are deliberately separate: the second "
       "path re-reads the clauses rather than trusting the first result."))

    a(("h2", "6.4 Use-Case Model"))
    a(("figure", "fig_usecase.png",
       "Fig. 4. UML use-case diagram with four actors.", 8.2))
    a(("p",
       "Fig. 4 groups the use cases by actor. The applicant submits a profile, "
       "asks a scheme question, views the decision with clause reasons, "
       "requests counterfactual advice and checks document gaps. The "
       "caseworker reviews and records a case and traces a payment. The "
       "administrator configures schemes and data. The evaluator runs the "
       "benchmark suite and views the leaderboard."))

    a(("h2", "6.5 Data Model"))
    a(("figure", "fig_er.png",
       "Fig. 5. Entity-relationship diagram for schemes, items, results and "
       "DBT records.", 8.2))
    a(("p",
       "The entity-relationship model (Fig. 5) centres on the Scheme entity. "
       "A scheme owns many QA items, and each QA item produces one result. An "
       "applicant profile produces results, and a beneficiary owns "
       "transactions in the DBT ledger. Primary and foreign keys keep every "
       "evaluation item and every payment traceable to source data."))

    a(("h1", "7. Detailed Design"))
    a(("h2", "7.1 Tri-State Clause Evaluation"))
    a(("p",
       "Each clause is a predicate over a typed field. Evaluation returns true "
       "when the field is present and the predicate holds, false when it is "
       "present and fails, and unknown when the field is missing or the value "
       "cannot be parsed. Unknown propagates through conjunction and "
       "disjunction using Kleene logic, so a record with one missing field is "
       "reported as needs_info rather than ineligible. The algorithm is "
       "deterministic and has no model call."))
    a(("algo", "Algorithm 1: evaluate_all(clauses, record)",
       [
           "unknowns = []",
           "for c in clauses:",
           "    value = record.get(c.field)",
           "    if value is None:",
           "        result[c.id] = UNKNOWN",
           "        unknowns.append(c.field)",
           "    else:",
           "        result[c.id] = c.predicate(value)",
           "verdict = kleene_and(result)",
           "if verdict is UNKNOWN:",
           "    return NEEDS_INFO, unknowns",
           "return (ELIGIBLE if verdict else INELIGIBLE), []",
       ], 8.3))

    a(("h2", "7.2 Deterministic Entitlement Computation"))
    a(("p",
       "Entitlement rules are stored as typed expressions with a base amount, "
       "a multiplier, a slab and a cap. The module evaluates the expression "
       "with exact arithmetic, applies the cap, and returns the amount with "
       "the rule identifier. The language model is never asked to calculate. "
       "This design choice is tested in Semester 2 by an ablation that "
       "replaces the module with a naive estimator and measures the resulting "
       "error."))

    a(("h2", "7.3 Two-Path Verification"))
    a(("p",
       "The verifier builds an independent decision from the raw clauses and "
       "the normalised record. If the two paths disagree, the orchestrator "
       "downgrades the output to needs_info and records the conflicting "
       "clauses. This implements the lesson of Shelter Check [16]: a system "
       "must not grade its own homework. The verifier also checks that every "
       "cited clause actually exists in the scheme file."))

    a(("h2", "7.4 Counterfactual Advisor"))
    a(("p",
       "For an ineligible applicant the advisor searches the smallest set of "
       "field changes that would make the decision eligible. Fields are "
       "ordered by mutability: age and income are numeric, category and state "
       "are enumerated, and identity attributes are immutable. Each candidate "
       "is re-run through the rule engine. A change is reported as sufficient "
       "alone only if it flips the verdict without help; otherwise the advisor "
       "returns a minimal combination or states that no feasible change "
       "exists. This prevents advice such as asking a citizen to change an "
       "immutable attribute."))

    a(("h2", "7.5 Document-Gap Analyser"))
    a(("p",
       "The analyser compares the required document list with the submitted "
       "list and ranks the gaps. It distinguishes two cases. If the applicant "
       "is otherwise eligible, missing documents are <i>gate-blocking</i> and "
       "the output includes the verdict that would apply once they are "
       "submitted. If the applicant fails an eligibility clause, the analyser "
       "states that the documents will not change the outcome. This honesty "
       "is a design requirement, not a presentation detail."))

    a(("h2", "7.6 Seven-Agent DBT Trace"))
    a(("p",
       "The trace pipeline runs intake, transaction lookup, credit check, "
       "reconciliation, fraud analysis, verdict and notice generation. The "
       "credit check compares the sanctioned account and name with the "
       "beneficiary record. The fraud agent flags a non-expected account that "
       "receives transfers for at least three different beneficiaries - a "
       "mule-account ring. The verdict vocabulary is received, not_credited, "
       "partial, diverted, failed, multiple, not_found and needs_info, and the "
       "notice is routed to the authority responsible for the scheme."))

    a(("h2", "7.7 Interface Design"))
    a(("table",
       ["Method and path", "Purpose"],
       [
           ["POST /api/ask", "Submit a profile or question and receive a "
            "decision card"],
           ["POST /api/counterfactual", "Return minimal verified changes"],
           ["POST /api/document-gap", "Rank missing documents and their "
            "effect"],
           ["POST /api/trace", "Trace a DBT payment"],
           ["POST /api/benchmark", "Score a submission on the 241 items"],
           ["GET /api/leaderboard", "Public ranked results"],
       ],
       [2.5, 5.2], 6.6))
    a(("p", "<i>Table 7. Core REST endpoints.</i>", SMALL))

    a(("h1", "8. Project Plan"))
    a(("figure", "fig_timeline.png",
       "Fig. 6. Two-semester project plan.", 8.3))
    a(("p",
       "The work is divided across two semesters (Fig. 6). Semester 1 covers "
       "the literature survey, requirements, design and data encoding. "
       "Semester 2 covers implementation, benchmarking, evaluation and the "
       "two papers. The design freeze at the end of Semester 1 is deliberate: "
       "the rule schema and the verdict vocabulary must be stable before the "
       "benchmark is generated."))
    a(("table",
       ["Phase", "Sem", "Deliverable"],
       [
           ["Literature survey", "1", "Gap matrix and annotated bibliography"],
           ["Requirements and SRS", "1", "FR/NFR catalogue and SRS"],
           ["System and detailed design", "1", "Architecture, DFD, UML, ER"],
           ["Data encoding", "1-2", "Schemes, guidelines and 241 QA items"],
           ["Implementation", "2", "Decision, advice and trace modules"],
           ["Evaluation", "2", "Metrics, ablations and leaderboard"],
           ["Dissemination", "2", "Two papers, report and plagiarism check"],
       ],
       [2.3, 0.75, 4.45], 6.6))
    a(("p", "<i>Table 8. Project schedule and deliverables.</i>", SMALL))

    a(("h2", "8.1 Risk Management"))
    a(("table",
       ["Risk", "Impact", "Mitigation"],
       [
           ["Scheme rules change", "Stale decisions", "Versioned JSON and "
            "regression tests"],
           ["Guidelines are synthetic", "Construct validity", "Label clearly; "
            "replace with official PDFs"],
           ["Small hand-authored block", "Overstated accuracy", "Report hand "
            "and derived blocks separately"],
           ["Scope creep to more states", "Delay", "Freeze 35 schemes for "
            "this version"],
           ["Data privacy", "Misuse", "Store only last four digits; local "
            "deployment"],
       ],
       [1.9, 1.5, 4.4], 6.4))
    a(("p", "<i>Table 9. Main risks and mitigations.</i>", SMALL))

    a(("h1", "9. Conclusion"))
    a(("p",
       "This paper surveyed scheme discovery, benchmark, verifiable-reasoning "
       "and DBT-fraud work and identified a single missing capability: an "
       "auditable decision. It then specified YojanaBench and produced the "
       "design artefacts needed for implementation: a layered architecture, "
       "context and level-1 data-flow diagrams, a use-case model, an "
       "entity-relationship model, tri-state evaluation, deterministic "
       "entitlement, two-path verification, verified advice, document-gap "
       "analysis and a seven-agent money trace. The design is deliberately "
       "offline and zero-cost so that every result in the companion paper can "
       "be reproduced. Semester 2 implements the design, scores it on 241 "
       "items and reports the measured contribution of each component."))

    a(("refs", REFS))
    if not build:
        return blocks
    return build_two_col(
        "Sem1_LiteratureSurvey_Design.pdf",
        "YojanaBench - Semester 1: Literature Survey and Detailed Design",
        "YojanaBench: Literature Survey and Detailed Design of an Auditable "
        "Decision-Support System for Indian Welfare Schemes",
        SUBTITLE_SEM, AUTHORS_LINE,
        "Access to Indian welfare schemes is usually framed as a discovery "
        "problem, yet the citizen needs a decision: which scheme applies, "
        "whether the clauses are satisfied, how much is due, what to do when "
        "the record is incomplete, and where the money went after "
        "disbursement. This paper surveys scheme-discovery, benchmark, "
        "verifiable-reasoning and DBT-fraud literature and finds that no "
        "existing system scores welfare decisions with a verdict, a computed "
        "amount, cited clauses, a first-class incomplete-record state and a "
        "per-citizen payment trace. It then presents the detailed design of "
        "YojanaBench: a tri-state rule engine, deterministic entitlement "
        "computation, an independent verification path, verified "
        "counterfactual and document-gap advice, and a seven-agent DBT money "
        "trace, built over 35 schemes and 241 benchmark items. The paper "
        "contributes the architecture, context and level-1 data-flow diagrams, "
        "the use-case and entity-relationship models, the core algorithms and "
        "a two-semester project plan. Implementation and empirical evaluation "
        "are reported in the companion Semester 2 paper.",
        "welfare schemes; decision support; tri-state logic; retrieval-augmented "
        "generation; benchmark; direct benefit transfer; verifiable advice",
        blocks)


# =============================================================================
# SEMESTER 2 PAPER - methods, results, analysis
# =============================================================================
def paper_sem2(build=True):
    blocks = []
    a = blocks.append

    a(("h1", "1. Introduction"))
    a(("p",
       "The companion design paper specified an auditable welfare "
       "decision-support system. This paper reports its methods, "
       "implementation and empirical evaluation. The central claim is "
       "narrow and testable: separating the decision and the arithmetic from "
       "the language model, and verifying the decision on an independent "
       "path, produces a system whose welfare decisions are reproducible and "
       "whose advice is honest. We evaluate the claim on 241 benchmark items "
       "spanning eligibility, entitlement, documents and appeal, with 29 "
       "adversarial edge cases and 25 counterfactuals."))
    a(("p",
       "The contribution is fourfold. First, a tri-state rule engine treats a "
       "missing field as a named needs_info outcome rather than a rejection. "
       "Second, entitlement is computed in code, and an ablation shows that "
       "delegating it to a naive estimator destroys the amount while leaving "
       "the verdict intact. Third, an independent verification path is worth "
       "1.83 accuracy points. Fourth, a seven-agent DBT trace answers the "
       "post-disbursement question and detects a shared mule account."))

    a(("h1", "2. Methodology"))
    a(("h2", "2.1 System Overview"))
    a(("p",
       "A request is normalised and matched to one of 35 structured schemes. "
       "Hybrid retrieval uses BM25 and TF-IDF over guideline clauses with "
       "clause identifiers preserved. The tri-state engine evaluates every "
       "clause. The entitlement module computes the amount. The verifier "
       "re-derives the decision from the clauses and the record. The "
       "orchestrator emits a verdict card containing the verdict, the cited "
       "clauses, the amount, the missing fields and the recommended next "
       "action. Advisory and trace modules run only when requested. The "
       "language model, when enabled, rewrites the explanation and never "
       "changes the decision."))

    a(("h2", "2.2 Tri-State Rule Engine"))
    a(("p",
       "Let a clause c be a predicate over a typed field f. Evaluation returns "
       "true, false or unknown. Unknown arises when f is absent, empty or "
       "unparseable. The engine combines clause results with Kleene "
       "conjunction and disjunction: unknown AND false is false, unknown OR "
       "true is true, and all other combinations containing unknown are "
       "unknown. The final verdict is eligible when the conjunction is true, "
       "ineligible when it is false, and needs_info when it is unknown. The "
       "set of unknown fields is returned with the verdict."))
    a(("algo", "Algorithm 1: tri-state evaluation",
       [
           "def evaluate(clause, record):",
           "    v = record.get(clause.field)",
           "    if v is None or v == '':",
           "        return UNKNOWN",
           "    try:",
           "        return clause.test(normalise(v))",
           "    except ValueError:",
           "        return UNKNOWN",
           "",
           "def combine(results):",
           "    if FALSE in results: return FALSE",
           "    if UNKNOWN in results: return UNKNOWN",
           "    return TRUE",
       ], 8.3))

    a(("h2", "2.3 Deterministic Entitlement Computation"))
    a(("p",
       "Each scheme stores its entitlement as a typed expression: a base "
       "amount, an optional multiplier, a slab table and a cap. The module "
       "evaluates the expression with exact arithmetic and returns the amount "
       "and the rule identifier. The expression language is small on purpose: "
       "it covers the formulas used by the 35 encoded schemes and can be "
       "audited by reading one function. No model output is on this path."))

    a(("h2", "2.4 Independent Verification"))
    a(("p",
       "The verification agent reconstructs the decision from the raw clause "
       "list and the normalised record, deliberately without reusing the "
       "first path's intermediate state. The two verdicts are compared. A "
       "disagreement, a missing clause citation or an amount that violates a "
       "cap produces needs_info with the conflicting evidence attached. This "
       "is the operational answer to the self-assessment failure documented "
       "in Shelter Check [16]."))

    a(("h2", "2.5 Verified Counterfactual Advice"))
    a(("p",
       "The advisor searches for minimal field changes that flip an "
       "ineligible decision. Candidate changes are generated from field "
       "metadata (numeric ranges, enumerated values, mutability), applied to "
       "a copy of the record, and re-run through the rule engine. A candidate "
       "is marked sufficient alone only when it flips the verdict by itself. "
       "If no feasible change exists the advisor returns an immutable "
       "blocker. Every reported change is therefore verified by construction."))

    a(("h2", "2.6 Document-Gap Analysis"))
    a(("p",
       "The analyser compares the required and submitted document sets. It "
       "ranks gaps by their effect on the decision and separates gate-blocking "
       "gaps from cosmetic ones. For an otherwise eligible applicant it also "
       "computes the verdict that would apply after submission. For an "
       "applicant who fails an eligibility clause it states that the documents "
       "will not change the outcome."))

    a(("h2", "2.7 DBT Money Trace"))
    a(("p",
       "The trace has seven agents: intake, lookup, credit check, "
       "reconciliation, fraud analysis, verdict and notice. Credit check "
       "compares the sanctioned account and name with the beneficiary record. "
       "Fraud flags a non-expected account receiving transfers for at least "
       "three beneficiaries. Verdicts are received, not_credited, partial, "
       "diverted, failed, multiple, not_found and needs_info. The notice names "
       "the responsible authority and a deadline."))
    a(("figure", "fig_dbt_pipeline.png",
       "Fig. 1. Seven-agent DBT money-trace pipeline.", 8.0))

    a(("h2", "2.8 Benchmark Construction and Scoring"))
    a(("p",
       "The benchmark contains 241 items across four categories. Each item "
       "stores a question, the profile, the expected verdict, the expected "
       "value when applicable, the evidence clause identifiers, an edge-case "
       "flag and an optional counterfactual parent. Items 1-56 are "
       "hand-authored and independent; the remaining 185 are derived from the "
       "encoded rules and are reported separately so that the independent "
       "block is never hidden inside an aggregate. Scoring uses verdict "
       "accuracy as the primary metric, answer accuracy (token-F1 at least "
       "0.5), exact match, token-F1, absolute entitlement error, document "
       "F1, expected calibration error and an edge-versus-base split."))
    a(("table",
       ["Component", "Count", "Purpose"],
       [
           ["Schemes", "35", "Structured rules and entitlement formulas"],
           ["Guideline documents", "35", "Clause-identified source text"],
           ["QA benchmark items", "241", "Decision ground truth"],
           ["Scorable items", "164", "Items with a verdict label"],
           ["Edge cases", "29", "Boundary and adversarial items"],
           ["Counterfactuals", "25", "Items linked to a parent item"],
           ["Demo applications", "62", "End-to-end case records"],
           ["DBT transactions", "20", "Payment trace ground truth"],
           ["Beneficiary profiles", "12", "Registered account records"],
       ],
       [2.5, 0.9, 4.5], 6.6))
    a(("p", "<i>Table 1. Dataset composition.</i>", SMALL))

    a(("h1", "3. Implementation"))
    a(("h2", "3.1 Technology Stack"))
    a(("table",
       ["Layer", "Technology"],
       [
           ["Language", "Python 3.11"],
           ["API", "FastAPI and Uvicorn"],
           ["Retrieval", "BM25 and TF-IDF cosine in pure Python"],
           ["Decision", "Deterministic rule engine and entitlement module"],
           ["Explanation", "Optional local Ollama model; template fallback"],
           ["Reporting", "ReportLab, PyMuPDF, pypdf"],
           ["Testing", "pytest and a reproducible benchmark script"],
       ],
       [1.8, 5.9], 6.6))
    a(("p", "<i>Table 2. Implementation stack.</i>", SMALL))

    a(("h2", "3.2 Module Map and Testing"))
    a(("p",
       "The decision modules are condition evaluation, retrieval, entitlement, "
       "verification and orchestration. The advisory modules are the "
       "counterfactual advisor and the document-gap analyser. The trace "
       "package contains seven agents plus the notice generator. The "
       "evaluation package contains the scorer, the ablation runner and the "
       "leaderboard. Unit tests cover clause evaluation, entitlement caps, the "
       "mule rule and the document-gap decision table. The full benchmark is "
       "rebuilt by one command from the JSON sources, so every number in this "
       "paper is reproducible offline."))

    a(("h1", "4. Experimental Setup"))
    a(("h2", "4.1 Metrics"))
    a(("table",
       ["Metric", "Definition"],
       [
           ["Verdict accuracy", "Correct verdict divided by scorable items"],
           ["Answer accuracy", "Share of items with token-F1 at least 0.5"],
           ["Exact match", "Share of answers identical to the key"],
           ["Token-F1", "Harmonic mean of token precision and recall"],
           ["Entitlement error", "Absolute difference from the true amount"],
           ["Document F1", "F1 over required and predicted documents"],
           ["Calibration ECE", "Expected calibration error over confidence"],
       ],
       [1.9, 5.8], 6.6))
    a(("p", "<i>Table 3. Evaluation metrics.</i>", SMALL))

    a(("h2", "4.2 Baselines and Ablations"))
    a(("p",
       "Three ablations isolate the design choices. <i>No verification</i> "
       "removes the independent path. <i>LLM maths</i> replaces the "
       "deterministic entitlement module with a naive estimator. <i>No "
       "counterfactuals</i> scores only the 212 base items, which measures how "
       "much of the difficulty comes from the adversarial items. A constant "
       "eligible baseline is reported as a sanity check."))

    a(("h1", "5. Results"))
    a(("h2", "5.1 Overall Performance"))
    a(("table",
       ["Metric", "Value"],
       [
           ["Items scored", "241"],
           ["Verdict accuracy (primary)", "0.9939"],
           ["Answer accuracy (F1 at least 0.5)", "0.7884"],
           ["Token-F1", "0.7522"],
           ["Exact match", "0.6224"],
           ["Entitlement error (absolute)", "0.0"],
           ["Document F1", "1.0"],
           ["Calibration ECE", "0.0362"],
           ["Edge-case accuracy", "0.9655"],
           ["Base-case accuracy", "1.0"],
       ],
       [3.4, 1.6], 6.8))
    a(("p", "<i>Table 4. Overall results on the 241-item benchmark.</i>", SMALL))
    a(("p",
       "The system answers 163 of the 164 scorable items correctly (0.9939). "
       "The single error is a boundary case discussed in Section 6.5. The "
       "absolute entitlement error is zero on every item that carries a "
       "numeric value, which is the direct consequence of computing the "
       "amount in code. Document F1 is 1.0 because the required-document sets "
       "are deterministic and the analyser returns them exactly. Calibration "
       "is acceptable at 0.0362, although the confidence signal is "
       "rule-derived rather than learned."))

    a(("h2", "5.2 Composition and Category Breakdown"))
    a(("table",
       ["Category", "Items", "Verdict", "Answer acc.", "Token-F1"],
       [
           ["Eligibility", "111", "1.0", "0.7207", "0.7726"],
           ["Entitlement", "53", "0.9811", "0.0", "0.3919"],
           ["Documents", "39", "n/a", "0.8974", "0.9750"],
           ["Appeal", "38", "n/a", "0.9211", "0.9663"],
       ],
       [1.6, 0.7, 0.8, 1.05, 0.95], 6.5))
    a(("p", "<i>Table 5. Per-category results. n/a means the category has no "
           "negative verdict label.</i>", SMALL))
    a(("p",
       "Eligibility is perfect on 111 items. Entitlement has one incorrect "
       "verdict out of 53 and a token-F1 of 0.3919 despite zero numeric "
       "error. The gap is lexical, not mathematical: the generated answer "
       "wraps the correct amount in extra words, so exact match is zero while "
       "the amount itself is exact. Documents and appeal have no negative "
       "verdict label, so verdict accuracy is undefined and only answer "
       "quality is meaningful. Both exceed 0.89 answer accuracy."))
    a(("figure", "fig_benchmark_composition.png",
       "Fig. 2. Benchmark composition by category, verdict and edge status.",
       8.2))

    a(("h2", "5.3 Hand-Authored versus Derived Items"))
    a(("table",
       ["Block", "Items", "Scorable", "Verdict", "Answer", "Token-F1"],
       [
           ["Hand-authored", "56", "49", "0.9796", "0.1964", "0.2556"],
           ["Derived", "185", "115", "1.0", "0.9676", "0.9025"],
       ],
       [1.55, 0.65, 0.75, 0.78, 0.8, 0.8], 6.4))
    a(("p", "<i>Table 6. Independent hand-authored block versus derived "
           "block.</i>", SMALL))
    a(("p",
       "The split is reported because the derived items were generated from "
       "the same encoded rules that the system executes. Keeping them separate "
       "prevents a circular claim: the hand-authored block, written before the "
       "engine was frozen, reaches 0.9796 verdict accuracy but only 0.1964 "
       "answer accuracy and 0.2556 token-F1. The lower lexical scores on the "
       "independent block are the honest signal that free-text answer "
       "generation remains the weak point, even though the decision itself is "
       "reliable."))

    a(("h2", "5.4 Component Ablation"))
    a(("table",
       ["Variant", "Items", "Verdict", "Delta", "Ent. err.", "Answer", "F1"],
       [
           ["Full pipeline", "241", "0.9939", "0.0", "0.0", "0.7884", "0.7522"],
           ["No verification", "241", "0.9756", "-1.83", "0.0", "0.7759",
            "0.7446"],
           ["LLM maths", "241", "0.9939", "0.0", "1262.35", "0.4896",
            "0.6111"],
           ["No counterfactuals", "212", "1.0", "+0.61", "0.0", "0.8774",
            "0.8243"],
       ],
       [1.5, 0.55, 0.72, 0.62, 0.78, 0.72, 0.62], 5.9))
    a(("p", "<i>Table 7. Ablation results. Delta is in accuracy points.</i>",
       SMALL))
    a(("figure", "fig_benchmark_ablation.png",
       "Fig. 3. Component ablation: verdict accuracy and entitlement error.",
       8.2))
    a(("p",
       "Removing verification lowers verdict accuracy from 0.9939 to 0.9756, "
       "a loss of 1.83 points, without changing the entitlement error. "
       "Replacing deterministic arithmetic with the naive estimator leaves the "
       "verdict at 0.9939 but raises the absolute entitlement error to "
       "1262.35 and cuts answer accuracy to 0.4896. This isolates the two "
       "design choices: verification protects the verdict, and coded "
       "arithmetic protects the amount. Restricting evaluation to the 212 base "
       "items raises verdict accuracy to 1.0 and answer accuracy to 0.8774, "
       "confirming that the 29 adversarial items carry most of the difficulty."))

    a(("h2", "5.5 Edge Cases"))
    a(("table",
       ["Block", "Items", "Correct", "Accuracy", "Mean F1"],
       [
           ["Edge cases", "29", "28", "0.9655", "0.2252"],
           ["Base cases", "212", "135 of 135 scorable", "1.0", "0.8243"],
       ],
       [1.55, 0.7, 1.6, 0.95, 0.95], 6.4))
    a(("p", "<i>Table 8. Edge versus base performance.</i>", SMALL))

    a(("h2", "5.6 DBT Money Trace"))
    a(("table",
       ["Verdict", "Count", "Meaning"],
       [
           ["Received", "9", "Full amount credited to the right account"],
           ["Diverted", "5", "Credited to a non-expected account"],
           ["Not credited", "3", "Sanctioned but no credit found"],
           ["Partial", "2", "Amount credited is below the sanction"],
           ["Failed", "1", "Transaction did not complete"],
       ],
       [1.3, 0.7, 4.7], 6.6))
    a(("p", "<i>Table 9. DBT trace verdicts over 20 transactions.</i>", SMALL))
    a(("figure", "fig_dbt_verdicts.png",
       "Fig. 4. DBT trace verdict distribution.", 8.0))
    a(("p",
       "The trace classifies all 20 transactions. Five are diverted and share "
       "a single receiving account, 9999, used by four different "
       "beneficiaries (B-0004, B-0008, B-0002 and B-0010). The mule rule flags "
       "that shared account in all four diverted transactions. Five "
       "transactions are rated high severity and fifteen are rated none. The "
       "result is deliberately specific: the deliverable is a routed notice "
       "naming the account and the authority, not a generic fraud warning."))

    a(("h2", "5.7 Advisor Behaviour"))
    a(("table",
       ["Input", "Output", "Type"],
       [
           ["Age 55, BPL, IGNOAPS", "Wait until age 60; sufficient alone",
            "Counterfact."],
           ["Age 65, BPL unknown, IGNOAPS", "Provide BPL household status",
            "Needs info"],
           ["Income-tax payer, PM-KISAN", "Cannot qualify by changing inputs",
            "Blocker"],
           ["Eligible, BPL card missing", "Submit BPL card; verdict if "
            "complete", "Gate block"],
           ["Ineligible, BPL card missing", "Documents will not change the "
            "outcome", "Refusal"],
       ],
       [2.6, 3.4, 1.5], 6.4))
    a(("p", "<i>Table 10. Representative advisor outputs.</i>", SMALL))
    a(("figure", "fig_advisor_counterfactual.png",
       "Fig. 5. Verified counterfactual advice for an ineligible applicant.",
       8.0))

    a(("h1", "6. Analysis and Discussion"))
    a(("h2", "6.1 What Verification Buys"))
    a(("p",
       "The 1.83-point gain from verification is small in absolute terms but "
       "concentrated exactly where it matters: missing-document cases and "
       "disagreements between the two paths. Without the verifier these cases "
       "silently become confident wrong answers. The result is consistent with "
       "the adversarial finding in Shelter Check [16] and with the "
       "formalisation gains reported by Sadowski and Chudziak [14]. The "
       "practical lesson is that verification should be judged on the cases it "
       "catches, not on the average."))

    a(("h2", "6.2 Arithmetic Must Stay in Code"))
    a(("p",
       "The LLM-maths ablation is the clearest result in the paper: the "
       "verdict is unchanged at 0.9939, but the amount error explodes to "
       "1262.35 and answer accuracy falls to 0.4896. A fluent explanation can "
       "coexist with a completely wrong number. Because the decision and the "
       "amount are separate outputs, a system that delegates only the "
       "arithmetic can look correct on a verdict-only benchmark. This is why "
       "the benchmark reports entitlement error as a first-class metric."))

    a(("h2", "6.3 Counterfactuals Are the Hard Cases"))
    a(("p",
       "Edge accuracy is 0.9655 (28 of 29) while base accuracy is 1.0. "
       "Removing the 29 edge items raises aggregate answer accuracy from "
       "0.7884 to 0.8774. The edge items combine boundary ages, boundary "
       "incomes, missing documents, category swaps and overlapping schemes, so "
       "they are the right place to look for failure. A benchmark that reports "
       "only the aggregate would hide this difficulty."))

    a(("h2", "6.4 Honesty of the Derived Block"))
    a(("p",
       "The derived block scores 0.9676 answer accuracy because it was "
       "generated from the same rules the engine executes. Reporting the hand "
       "block separately (0.1964 answer accuracy, 0.2556 token-F1) is a "
       "deliberate act of construct-validity hygiene. The decision accuracy on "
       "the independent block is still high (0.9796), which suggests that the "
       "rule engine generalises better than the free-text generator."))

    a(("h2", "6.5 Error Analysis"))
    a(("p",
       "One of 164 scorable items is wrong, in the entitlement category. It is "
       "a boundary case in which a rounded income value sits exactly on a "
       "threshold, so the engine and the key disagree by one step. The fix is "
       "to encode the comparison as inclusive and to add the boundary to the "
       "regression set. The low token-F1 in the entitlement category (0.3919) "
       "is not a numeric error: the amount is exact but the answer adds "
       "explanatory words. Documents (0.9750) and appeal (0.9663) are strong. "
       "The undefined verdict accuracy in those two categories is expected "
       "because every item in them has a positive label."))

    a(("h2", "6.6 Threats to Validity"))
    a(("b", [
        "<b>Construct validity.</b> Guideline documents are rendered from "
        "schemas, not scraped from official PDFs. They test the reasoning "
        "pipeline, not PDF layout robustness.",
        "<b>External validity.</b> The corpus covers 35 schemes (34 central, "
        "1 Maharashtra) and English text, so results do not automatically "
        "transfer to other states or languages.",
        "<b>Internal validity.</b> The derived items share rules with the "
        "engine; the hand-authored block is the independent check and is "
        "reported separately.",
        "<b>Statistical validity.</b> The hand-authored block is 56 items, so "
        "per-category conclusions on it are indicative rather than precise.",
    ]))

    a(("h1", "7. Conclusion and Future Work"))
    a(("p",
       "YojanaBench shows that an offline, zero-cost welfare decision-support "
       "system can return auditable decisions: 0.9939 verdict accuracy, zero "
       "numeric entitlement error, perfect document F1 and an edge-case "
       "accuracy of 0.9655 on 29 adversarial items. The ablations attribute "
       "the results to specific design choices: verification is worth 1.83 "
       "points of verdict accuracy, and coded arithmetic prevents a 1262.35 "
       "amount error that a fluent model would otherwise hide. The DBT trace "
       "adds a post-disbursement capability that no surveyed scheme assistant "
       "provides, including the explainable detection of one shared mule "
       "account across four diverted transactions."))
    a(("p",
       "Future work has four priorities: replace synthetic guidelines with "
       "official PDFs, add Hindi and Marathi items, invite frontier-model "
       "baselines onto the public leaderboard, and build a dedicated "
       "incompleteness benchmark so that the needs_info state is measured on "
       "more than three ground-truth items. A longer-term goal is a live, "
       "consented DBT ledger interface so that the money trace can run on real "
       "payment records."))

    a(("refs", REFS))
    if not build:
        return blocks
    return build_two_col(
        "Sem2_Methods_Results_Analysis.pdf",
        "YojanaBench - Semester 2: Methods, Results and Analysis",
        "YojanaBench: Methods, Implementation and Empirical Evaluation of an "
        "Auditable Welfare-Decision System",
        SUBTITLE_SEM, AUTHORS_LINE,
        "This paper reports the methods, implementation and empirical "
        "evaluation of YojanaBench, an offline decision-support system for "
        "Indian welfare schemes. The system separates the decision from "
        "language generation, evaluates eligibility clauses in three-valued "
        "logic, computes entitlements in code, verifies each decision on an "
        "independent path, and returns verified counterfactual and "
        "document-gap advice. On a 241-item benchmark over 35 schemes it "
        "reaches 0.9939 verdict accuracy with zero absolute entitlement error, "
        "a document F1 of 1.0 and an edge-case accuracy of 0.9655. Ablations "
        "show that independent verification is worth 1.83 accuracy points and "
        "that replacing coded arithmetic with a naive estimator leaves the "
        "verdict intact but raises the amount error to 1262.35. A seven-agent "
        "Direct Benefit Transfer trace classifies all 20 transactions and "
        "flags one shared mule account across four diverted payments. We "
        "report the independent hand-authored and derived blocks separately to "
        "avoid a circular evaluation claim.",
        "welfare schemes; tri-state logic; deterministic entitlement; "
        "verification; ablation; direct benefit transfer; money mule; "
        "reproducible benchmark",
        blocks)


# =============================================================================
# SUBMISSION CHECKLIST
# =============================================================================
def build_checklist():
    from reportlab.platypus import SimpleDocTemplate

    out = os.path.join(HERE, "Submission_Checklist.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=2.0 * cm,
                            rightMargin=2.0 * cm, topMargin=1.8 * cm,
                            bottomMargin=1.8 * cm,
                            title="YojanaBench submission checklist")
    w = doc.width
    story = []
    story.append(P("Submission and Compliance Checklist", TITLE))
    story.append(P("YojanaBench - SPPU B.E. (AI and ML) 2020 course, "
                   "Semester 1 and Semester 2 project papers", SUBTITLE))
    story.append(P(AUTHORS_LINE, AUTHORS))
    story.append(Spacer(1, 8))

    story.append(P("1. What is in this folder", H1))
    story.append(table(
        ["File", "Purpose", "Status"],
        [
            ["make_semester_papers.py", "Builds the A4 papers and checklist",
             "Ready"],
            ["make_sem1_ieee.py", "Builds the IEEE-format Semester 1 paper",
             "Ready"],
            ["make_sem2_ieee.py", "Builds the IEEE-format Semester 2 paper",
             "Ready"],
            ["make_semester_figures.py", "Builds the six design figures",
             "Ready"],
            ["figures/*.png", "Architecture, DFD-0/1, use-case, ER, Gantt",
             "Fresh"],
            ["Sem1_LiteratureSurvey_Design.pdf",
             "Literature survey and detailed design (Review 1)", "Ready"],
            ["Sem1_LiteratureSurvey_Design_IEEE.pdf",
             "IEEE conference format (Review 1)", "Ready"],
            ["Sem2_Methods_Results_Analysis.pdf",
             "Methods, results and analysis (Review 2)", "Ready"],
            ["Sem2_Methods_Results_Analysis_IEEE.pdf",
             "IEEE conference format (Review 2)", "Ready"],
            ["Submission_Checklist.pdf", "This document", "Ready"],
        ], [4.6, 8.2, 2.0], fs=7.6, target_width=w))
    story.append(Spacer(1, 6))

    story.append(P("2. Syllabus mapping", H1))
    story.append(table(
        ["Requirement", "Where it is covered"],
        [
            ["Literature survey with identified gaps",
             "Sem 1, Section 2 and Table 1"],
            ["Problem statement, motivation, objectives, scope",
             "Sem 1, Section 1"],
            ["Hardware, software, cost and effort",
             "Sem 1, Section 3 and Tables 2-3, 6"],
            ["System overview, architecture, initial DFD",
             "Sem 1, Sections 5-6 and Figs. 1-3"],
            ["Functional and non-functional requirements, SRS",
             "Sem 1, Section 4 and Tables 4-5"],
            ["UML, ER and detailed design",
             "Sem 1, Sections 6.4-6.5 and 7"],
            ["Algorithms and working modules",
             "Sem 2, Sections 2-3 and Algorithm 1"],
            ["Results, tables and graphs",
             "Sem 2, Section 5 and Tables 4-10"],
            ["Analysis and conclusion",
             "Sem 2, Sections 6-7"],
            ["Paper publication and plagiarism check",
             "Sections 3-4 of this checklist"],
        ], [6.4, 8.4], fs=7.6, target_width=w))
    story.append(Spacer(1, 6))

    story.append(P("3. Plagiarism check", H1))
    story.append(P(
        "Both papers must be checked before submission. The institution's "
        "licensed Turnitin or iThenticate account is the preferred route; if it "
        "is not available, use a free checker such as DupliChecker, "
        "SmallSEOTools or the free tier of Quetext. Upload the paper, exclude "
        "the reference list and quoted material, and keep the report PDF. A "
        "typical acceptance threshold is below 10-15% overall similarity and "
        "below 5% from a single source, but the department's rule overrides "
        "this. The figures are newly generated from the current data, so they "
        "should not match earlier drafts."))
    story.append(P("Recommended sequence", H2))
    story.extend(numbered([
        "Run the check on Sem1_LiteratureSurvey_Design.pdf and save the report.",
        "Rewrite any matched sentence in your own words; do not only reorder "
        "words.",
        "Re-run the check after the rewrite and keep the lower-scoring report.",
        "Run the same procedure for Sem2_Methods_Results_Analysis.pdf.",
        "Attach both reports to the submission and keep the originals in the "
        "project record.",
    ]))
    story.append(callout(
        "<b>Note.</b> A local similarity script is not a substitute for an "
        "institutional check. The numbers in these papers are generated from "
        "the project's own data and reports, so the main risk is textual "
        "overlap with the earlier project drafts, not with external papers.",
        bg=colors.HexColor("#fbf4e6"), border=colors.HexColor("#b7791f"),
        width=w))
    story.append(Spacer(1, 6))

    story.append(P("4. UGC-CARE journal submission", H1))
    story.append(P(
        "At least one paper must target a UGC-CARE listed journal. Verify the "
        "journal on the official UGC-CARE list (carelist.ugc.ac.in) on the day "
        "of submission, because the list is revised. Confirm that the journal's "
        "scope covers artificial intelligence, machine learning, e-governance "
        "or an interdisciplinary computing area, and that it publishes "
        "student-authored work. Read the author guidelines for page limits, "
        "reference style, figure resolution and plagiarism policy before "
        "submitting. Avoid any journal that guarantees acceptance or charges a "
        "fee without a review process."))
    story.append(P("Suggested target profile", H2))
    story.extend(bullets([
        "A UGC-CARE listed journal in computer science, AI or e-governance.",
        "A journal that accepts applied system papers with an empirical "
        "evaluation.",
        "A journal whose article processing charge, if any, is disclosed on "
        "its website.",
        "A journal that provides a peer-review timeline in writing.",
    ]))
    story.append(P(
        "Semester 2 is the stronger candidate for journal submission because it "
        "contains the methods, the results and the analysis. Semester 1 is the "
        "stronger candidate for the department review because it matches the "
        "Review 1 rubric. Confirm the final choice with the guide before "
        "submission; acceptance and publication are external outcomes and are "
        "not claimed by this folder."))
    story.append(Spacer(1, 6))

    story.append(P("5. Review 1 and Review 2 checklist", H1))
    story.append(table(
        ["Review", "Evidence to show"],
        [
            ["Review 1",
             "Synopsis with title, problem statement, motivation, objectives, "
             "scope, tools, cost, effort and expected outcomes; architecture "
             "and DFD-0; Sem 1 paper."],
            ["Review 2",
             "SRS, FR/NFR, UML and ER, detailed design, 3-4 working modules, "
             "test cases, results and graphs, project plan, Sem 2 paper."],
            ["Evaluation focus",
             "Originality, depth, literature gaps, design and algorithms, "
             "results, presentation, report and publication."],
        ], [2.2, 12.6], fs=7.6, target_width=w))
    story.append(Spacer(1, 6))

    story.append(P("6. Final checks before submission", H1))
    story.extend(bullets([
        "Open both PDFs and check that no table or figure is cut off.",
        "Confirm that the author, guide and department lines are correct.",
        "Confirm that the numbers match reports/overall_metrics.csv.",
        "Sign the declaration and anti-plagiarism undertaking required by the "
        "department.",
        "Keep the generator scripts and figures with the final PDFs so the "
        "work is reproducible.",
    ]))

    doc.build(story)
    print("wrote", out)
    return out


if __name__ == "__main__":
    paper_sem1()
    paper_sem2()
    build_checklist()
