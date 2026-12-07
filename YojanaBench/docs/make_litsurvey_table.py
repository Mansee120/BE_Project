"""
make_litsurvey_table.py
-----------------------
Renders the literature-survey table (the same 6-column layout as
YojanaBench_Literature_Survey.pdf) with reportlab, matching the HTML source's
styling: navy header, alternating row shading, Segoe UI.

Usage:
    python docs/make_litsurvey_table.py
"""
import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle,
)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "YojanaBench_Literature_Survey.pdf")

NAVY = colors.HexColor("#0f3460")
ROW_ALT = colors.HexColor("#f4f7fb")
BORDER = colors.HexColor("#b8c0cc")
HDR_BORDER = colors.HexColor("#9aa5b5")

# Segoe UI matches the HTML body font; fall back to Arial.
for name, path in (("Segoe", "C:/Windows/Fonts/segoeui.ttf"),
                   ("Segoe-Bold", "C:/Windows/Fonts/segoeuib.ttf"),
                   ("Arial", "C:/Windows/Fonts/arial.ttf")):
    if os.path.exists(path):
        try:
            pdfmetrics.registerFont(TTFont(name, path))
        except Exception:
            pass
BODY_FONT = "Segoe" if "Segoe" in pdfmetrics.getRegisteredFontNames() else "Arial"
BOLD_FONT = "Segoe-Bold" if "Segoe-Bold" in pdfmetrics.getRegisteredFontNames() else BODY_FONT

TITLE = ParagraphStyle("T", fontName=BOLD_FONT, fontSize=18, leading=22,
                       textColor=NAVY, alignment=TA_CENTER, spaceAfter=10)
TH = ParagraphStyle("TH", fontName=BOLD_FONT, fontSize=8.5, leading=10.5,
                    textColor=colors.white, alignment=TA_LEFT)
TD = ParagraphStyle("TD", fontName=BODY_FONT, fontSize=7.6, leading=9.4,
                    textColor=colors.HexColor("#1a1a2e"), alignment=TA_JUSTIFY)
TD_NUM = ParagraphStyle("TDNum", parent=TD, alignment=TA_CENTER)
TD_PAPER = ParagraphStyle("TDPaper", parent=TD, fontName=BOLD_FONT)
TD_YEAR = ParagraphStyle("TDYear", parent=TD, alignment=TA_CENTER)

# (sr, paper, authors, year, gap, solution)
ROWS = [
    ("1", "GAIA: A Benchmark for General AI Assistants",
     "Gr&eacute;goire Mialon, Cl&eacute;mentine Fourrier, Craig Swift, Thomas Wolf, Yann LeCun, Thomas Scialom",
     "2023",
     "General-purpose English assistant benchmark with 466 real-world questions; tests reasoning, multimodality and tool use, but has no domain documents, no eligibility or entitlement reasoning, no verdict ground truth, and is not India-specific.",
     "YojanaBench is a domain-specific benchmark built on structured Indian welfare-scheme guideline documents (36 schemes rendered from the project&rsquo;s scheme schemas) with a 247-item QA set (56 hand-authored, 191 rule-derived), eligible/ineligible/needs_info verdict references, and numerical entitlement targets &mdash; a task class GAIA does not cover."),
    ("2", "LawBench: Benchmarking Legal Knowledge of Large Language Models",
     "Zhiwei Fei, Xiaoyu Shen, Dawei Zhu, Fengzhe Zhou, Zhuo Han, Alan Huang, Songyang Zhang, Kai Chen, Zhixin Yin, Zongwen Shen, Jidong Ge, Vincent Ng",
     "2024",
     "Covers 20 Chinese legal tasks across Bloom&rsquo;s cognitive levels, but is limited to Chinese law; contains no welfare-scheme documents, no benefit-amount computation, no counterfactual eligibility scenarios, and no multi-agent evaluation pipeline.",
     "YojanaBench targets Indian welfare-scheme document reasoning: eligibility clauses, entitlement formulas, document checklists and appeal steps with counterfactual edge cases, evaluated through a multi-agent audit pipeline rather than single-model prompting."),
    ("3", "DocVQA: A Dataset for VQA on Document Images",
     "Minesh Mathew, Dimosthenis Karatzas, C.V. Jawahar",
     "2021",
     "Provides 50,000 extractive QA pairs over 12,000+ document images, but answers are span extractions only &mdash; no eligibility verdicts, no numerical entitlement computation, no counterfactual scenarios, and no clause-level ground-truth evidence.",
     "YojanaBench moves beyond extraction to reasoning: every QA item carries a verdict (eligible / ineligible / needs_info), an entitlement value, cited evidence clause IDs, and perturbed counterfactual variants that test boundary conditions."),
    ("4", "LegalBench: A Collaboratively Built Benchmark for Measuring Legal Reasoning in Large Language Models",
     "Neel Guha, Julian Nyarko, Daniel E. Ho, Christopher R&eacute;, Adam Chilton, Alex Chohlas-Wood, Austin Peters, Brandon Waldon, Daniel Rockmore, Diego Zambrano, et al.",
     "2024",
     "Measures US legal reasoning through 162 tasks, but is confined to American case law and contracts; it does not address government benefit rules, document-compliance checklists, or numeric entitlement calculation.",
     "YojanaBench supplies what LegalBench lacks for the governance domain: scheme-rule reasoning with required-document verification, benefit computation accuracy, and an appeal-routing task tied to Indian administrative hierarchies."),
    ("5", "Retrieval-Augmented Generation for Large Language Models: A Survey",
     "Yunfan Gao, Yun Xiong, Xinyu Gao, Kangxiang Jia, Jinliu Pan, Yuxi Bi, Yi Dai, Jiawei Sun, Meng Wang, Haofen Wang",
     "2023",
     "Surveys Naive, Advanced and Modular RAG paradigms and their evaluation, but offers no domain benchmark for governance documents; evaluation lacks verdict-level and computation-level metrics needed for high-stakes compliance decisions.",
     "YojanaBench applies section-aware, schema-structured RAG over scheme PDFs and defines compliance-specific metrics (verdict accuracy, entitlement error, document F1, confidence calibration) that go beyond standard RAG answer-similarity scores."),
    ("6", "Large Language Model based Multi-Agents: A Survey of Progress and Challenges",
     "Taicheng Guo, Xiuying Chen, Yaqi Wang, Ruidi Chang, Shichao Pei, Nitesh V. Chawla, Olaf Wiest, Xiangliang Zhang",
     "2024",
     "Systematically surveys LLM multi-agent profiling, communication and capability acquisition, but lists no welfare-governance application and no verified benchmark on which an audit-style agent pipeline can be scored against ground truth.",
     "YojanaBench instantiates a concrete 11-agent decision-path pipeline (Corpus, Intake, Retrieval, Entitlement, Verification, Orchestrator, Evaluation, Appeal, Counterfactual, Document-gap, Notification) plus a 7-agent DBT money-trace pipeline, with a human-approval gate, and releases the benchmark needed to reproducibly score multi-agent compliance systems."),
    ("7", "Need of Retrieval Augmented Generation for Conversational Assistants for Government Social Welfare Scheme Popularization",
     "Vaidheeswaran Vaishnav, Guru Omkar Nathan",
     "2024",
     "Builds a RAG chatbot over 2,980 scraped government schemes and measures similarity, uncertainty and hallucination &mdash; but has no human-verified QA ground truth, no eligibility verdict labels, no entitlement computation checks, and no counterfactual/edge-case evaluation.",
     "YojanaBench provides the missing evaluation standard: a 247-item QA set (56 hand-authored, 191 rule-derived) and verdict references over 36 curated scheme guideline documents, with EM / F1 / verdict-accuracy / entitlement-error scoring and ablation of each agent."),
    ("8", "First Impressions from Comparing Form-Based and Conversational Interfaces for Public Service Access in India",
     "Chaitra C R, Pranathi Voora, Bhaskar Ruthvik Bikkina, Bharghavaram Boddapati, Srivant Vishnuvajjala, Vivan Jain, Prajna Upadhyay, Dipanjan Chakraborty",
     "2025",
     "Compares the myScheme form app with a RAG conversational prototype (Prabodhini) on usability with 15 users &mdash; evaluates interface preference and task time, but not whether the scheme information returned is correct against official guideline documents.",
     "YojanaBench evaluates correctness rather than usability: every response is scored against document-derived ground truth (eligibility, entitlement, documents, appeal), so a fast but wrong answer scores zero &mdash; the audit standard missing in interface-only studies."),
]


class SurveyDoc(BaseDocTemplate):
    def __init__(self, filename):
        BaseDocTemplate.__init__(self, filename, pagesize=A4,
                                 leftMargin=14 * mm, rightMargin=14 * mm,
                                 topMargin=14 * mm, bottomMargin=14 * mm,
                                 title="YojanaBench Literature Survey",
                                 author="YojanaBench authors")
        frame = Frame(self.leftMargin, self.bottomMargin,
                      self.width, self.height, id="f",
                      leftPadding=0, rightPadding=0,
                      topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate(id="p", frames=frame,
                                            onPage=self._page)])

    @staticmethod
    def _page(canvas, doc):
        canvas.saveState()
        canvas.setFont(BODY_FONT, 8)
        canvas.setFillColor(colors.HexColor("#555555"))
        canvas.drawCentredString(A4[0] / 2.0, 8 * mm, str(doc.page))
        canvas.restoreState()


def build():
    story = [Paragraph("LITERATURE SURVEY", TITLE)]

    header = [Paragraph(h, TH) for h in
              ("Sr. No.", "Paper Name", "Authors", "Year",
               "Gap in Existing Solution",
               "Proposed Solution in YOJANABENCH")]
    data = [header]
    for sr, paper, authors, year, gap, sol in ROWS:
        data.append([
            Paragraph(sr, TD_NUM),
            Paragraph(paper, TD_PAPER),
            Paragraph(authors, TD),
            Paragraph(year, TD_YEAR),
            Paragraph(gap, TD),
            Paragraph(sol, TD),
        ])

    total_w = A4[0] - 28 * mm
    fracs = [0.04, 0.17, 0.15, 0.06, 0.28, 0.30]
    col_w = [total_w * f for f in fracs]

    t = Table(data, colWidths=col_w, repeatRows=1, hAlign="LEFT")
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("LINEBELOW", (0, 0), (-1, 0), 0.5, HDR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style.append(("BACKGROUND", (0, i), (-1, i), ROW_ALT))
    t.setStyle(TableStyle(style))

    story.append(t)
    doc = SurveyDoc(OUT)
    doc.build(story)
    print("wrote %s (%d KB)" % (OUT, os.path.getsize(OUT) // 1024))


if __name__ == "__main__":
    build()
