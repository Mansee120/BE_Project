"""
make_base_solar_pdf.py
----------------------
Builds a simple-language PDF explaining:
  - what the base paper (SOLAR) does,
  - its drawbacks,
  - what YojanaBench improved.

Usage:
    python docs/make_base_solar_pdf.py
"""
import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle,
    KeepTogether,
)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "Base_Paper_SOLAR_vs_YojanaBench_Simple.pdf")

NAVY = colors.HexColor("#12385c")
BLUE = colors.HexColor("#1f6fb2")
ACCENT = colors.HexColor("#d64550")
INK = colors.HexColor("#1c2533")
MUTED = colors.HexColor("#5b6577")
LIGHT = colors.HexColor("#eef3f9")
LIGHT2 = colors.HexColor("#f7f9fc")
GREEN = colors.HexColor("#1f7a4d")
AMBER = colors.HexColor("#9a6b00")

styles = getSampleStyleSheet()

BODY = ParagraphStyle(
    "Body", parent=styles["BodyText"], fontName="Helvetica", fontSize=10.5,
    leading=15.5, textColor=INK, spaceAfter=6, alignment=TA_LEFT,
)
SMALL = ParagraphStyle("Small", parent=BODY, fontSize=9, leading=12.5,
                       textColor=MUTED)
TITLE = ParagraphStyle("Title", parent=BODY, fontName="Helvetica-Bold",
                       fontSize=25, leading=30, textColor=NAVY, spaceAfter=4)
SUBTITLE = ParagraphStyle("Subtitle", parent=BODY, fontName="Helvetica",
                          fontSize=12.5, leading=17, textColor=MUTED,
                          spaceAfter=10)
H1 = ParagraphStyle("H1", parent=BODY, fontName="Helvetica-Bold", fontSize=16,
                    leading=20, textColor=NAVY, spaceBefore=16, spaceAfter=7)
H2 = ParagraphStyle("H2", parent=BODY, fontName="Helvetica-Bold", fontSize=12,
                    leading=16, textColor=BLUE, spaceBefore=10, spaceAfter=4)
BULLET = ParagraphStyle("Bullet", parent=BODY, leftIndent=14, bulletIndent=4,
                        spaceAfter=4)
NUM = ParagraphStyle("Num", parent=BODY, leftIndent=18, bulletIndent=2,
                     spaceAfter=5)
QUOTE = ParagraphStyle("Quote", parent=BODY, fontName="Helvetica-Oblique",
                       textColor=MUTED, leftIndent=12)
TABLE_HEAD = ParagraphStyle("TH", parent=BODY, fontName="Helvetica-Bold",
                            fontSize=8.6, leading=11, textColor=colors.white,
                            spaceAfter=0)
TABLE_BODY = ParagraphStyle("TB", parent=BODY, fontSize=8.5, leading=11,
                            spaceAfter=0)
TABLE_BODY_B = ParagraphStyle("TBB", parent=TABLE_BODY,
                              fontName="Helvetica-Bold", textColor=NAVY)


def P(text, style=BODY):
    return Paragraph(text, style)


def bullets(items, style=BULLET):
    out = []
    for it in items:
        out.append(Paragraph(it, style, bulletText="\u2022"))
    return out


def numbered(items):
    out = []
    for i, it in enumerate(items, 1):
        out.append(Paragraph(it, NUM, bulletText="%d." % i))
    return out


def callout(text, bg=LIGHT, border=BLUE, style=BODY):
    t = Table([[Paragraph(text, style)]], colWidths=[16.6 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("BOX", (0, 0), (-1, -1), 0.8, border),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    return t


def make_table(header, rows, widths):
    data = [[Paragraph(h, TABLE_HEAD) for h in header]]
    for r in rows:
        data.append([Paragraph(c, TABLE_BODY) if not isinstance(c, Paragraph) else c
                     for c in r])
    t = Table(data, colWidths=widths, repeatRows=1)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c9d4e2")),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style.append(("BACKGROUND", (0, i), (-1, i), LIGHT2))
    t.setStyle(TableStyle(style))
    return t


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#d7dee8"))
    canvas.setLineWidth(0.6)
    canvas.line(2 * cm, 1.5 * cm, A4[0] - 2 * cm, 1.5 * cm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(2 * cm, 1.05 * cm,
                      "Base paper (SOLAR) vs YojanaBench - simple explanation")
    canvas.drawRightString(A4[0] - 2 * cm, 1.05 * cm, "Page %d" % doc.page)
    canvas.restoreState()


def build():
    doc = BaseDocTemplate(
        OUT, pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=1.7 * cm, bottomMargin=1.9 * cm,
        title="Base Paper (SOLAR) vs YojanaBench - Simple Explanation",
        author="YojanaBench project",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height,
                  id="normal")
    doc.addPageTemplates([PageTemplate(id="all", frames=[frame],
                                       onPage=footer)])

    story = []

    # ---------- Cover / intro ----------
    story.append(P("Base Paper vs Our Work", TITLE))
    story.append(P("SOLAR (the base paper) and YojanaBench (our paper), "
                   "explained in very simple language", SUBTITLE))
    story.append(Spacer(1, 4))
    story.append(callout(
        "<b>Short answer.</b> The base paper proves one good idea in US tax law: "
        "let the AI <i>read</i> the law, but let a machine <i>apply</i> the rules. "
        "Our paper takes the same idea to <b>Indian welfare schemes</b> and adds "
        "the parts a real citizen needs: an honest <b>\"need more information\"</b> "
        "answer, exact money calculation, proof with clause numbers, advice, "
        "appeals, and a way to trace money after it is paid.",
        bg=colors.HexColor("#e8f1fa"), border=BLUE))
    story.append(Spacer(1, 6))
    story.append(P(
        "<b>Who this PDF is for:</b> anyone who wants to understand, without "
        "technical words, what we improved over the base paper and where the "
        "base paper falls short.", SMALL))

    # ---------- Section 1 ----------
    story.append(P("1. The base paper in simple words", H1))
    story.append(P(
        "<b>Title:</b> \"On Verifiable Legal Reasoning: A Multi-Agent Framework "
        "with Formalized Knowledge Representations\" (called <b>SOLAR</b>).<br/>"
        "<b>Authors:</b> Albert Sadowski and Jaroslaw A. Chudziak (Warsaw "
        "University of Technology, 2025)."))
    story.append(P(
        "<b>The problem it looks at.</b> Normal (small, cheap) AI models are bad at "
        "law and maths. Big \"reasoning\" models are much better, but they are slow "
        "and costly. The base paper asks: can we make cheap models do better by "
        "giving them a structured rule-box to work with?"))
    story.append(P("<b>What it does, in two steps:</b>", H2))
    story.extend(bullets([
        "<b>Step 1 - Read the law.</b> Special AI agents read the tax law and turn "
        "it into a <b>structured knowledge box</b> (called an ontology, or TBox). "
        "They also write a small Python calculator for the numbers.",
        "<b>Step 2 - Apply the rules.</b> For one citizen's case, the facts are put "
        "into the box (this fact-set is called the ABox). A logic solver applies "
        "the rules mechanically, and the Python code computes the final tax amount.",
    ]))
    story.append(P(
        "<b>The main result.</b> On the SARA US-tax benchmark, cheap models went "
        "from <b>18.8%</b> accuracy (no help) to <b>76.4%</b> accuracy (with the "
        "base paper's method). That is a big jump, and it made cheap models behave "
        "almost like expensive reasoning models on this task."))
    story.append(Spacer(1, 2))
    story.append(callout(
        "<b>Tiny glossary.</b> <b>Ontology / TBox</b> = a structured dictionary of "
        "concepts and rules. <b>ABox</b> = the facts of one case. <b>Symbolic "
        "inference</b> = applying logic rules step by step, like a calculator for "
        "logic. <b>SARA</b> = a public test set of US tax problems.",
        bg=LIGHT2, border=colors.HexColor("#c9d4e2")))

    # ---------- Section 2 ----------
    story.append(P("2. What the base paper does well", H1))
    story.append(P("We should be fair first. The base paper has real strengths:"))
    story.extend(bullets([
        "<b>Good separation of jobs.</b> Language understanding and rule "
        "application are split, so each part can be checked on its own.",
        "<b>Transparent steps.</b> A person can inspect the facts, the rules, and "
        "the calculation at each stage. This is much better than a black-box answer.",
        "<b>Big gain for cheap models.</b> It lifts small models a lot, which helps "
        "organisations with a small budget.",
        "<b>More consistent.</b> Answers varied less across models (standard "
        "deviation fell from 0.28 to 0.08).",
        "<b>Honest reporting.</b> The authors list their own failures and "
        "limitations clearly.",
    ]))

    # ---------- Section 3 ----------
    story.append(P("3. Drawbacks (gaps) in the base paper", H1))
    story.append(P(
        "These are not mistakes. They are limits of what the base paper covers. "
        "They are exactly the gaps our paper tries to close."))
    story.extend(numbered([
        "<b>It is only US tax law.</b> The method is tested on one narrow domain. "
        "It says nothing about welfare schemes, benefits, documents, or appeals. "
        "The paper itself names \"benefits eligibility\" as <i>future work</i>.",
        "<b>It needs a complete case.</b> The method assumes every fact is already "
        "known. In real life, a citizen often forgets a paper or a detail. The base "
        "paper has no honest answer like <b>\"we need one more document\"</b> - it "
        "must answer or fail.",
        "<b>The AI still reads the rules and the facts.</b> If the AI misreads the "
        "law or the citizen's story, every later step inherits the mistake. It also "
        "needs a model, which means cost, latency, and network access.",
        "<b>It is not exact.</b> 76.4% accuracy means about one case in four is "
        "still wrong. Money is even judged with a <b>10% tolerance</b>, so an answer "
        "can be 10% off and still count as correct. For benefits, that is a lot of "
        "money.",
        "<b>An expert must build the rule-box.</b> Someone has to formalise each law "
        "by hand. There is no standard way to check whether the rule-box itself is "
        "good, so scaling to many laws is slow.",
        "<b>No citizen-facing result.</b> It outputs a number, not a decision a "
        "person can act on: no \"you are eligible\", no \"these are the clauses "
        "that decided it\", no \"here is how to complain\".",
        "<b>No open welfare benchmark.</b> The test set is tax. There is no shared "
        "answer key that other people can be scored on for welfare decisions.",
        "<b>No advice and no missing-paper logic.</b> It cannot say \"change this "
        "one thing and you will qualify\" or \"giving this paper will not change "
        "the answer\".",
        "<b>It stops at the decision.</b> After the money is paid, it has nothing "
        "to say. It cannot help a citizen ask \"the government says it paid - where "
        "is my money?\".",
        "<b>Practical limits.</b> It is slow (about 12.8 seconds per question vs "
        "1.5 for a plain answer), the test set is small (96 cases), and two models "
        "could not run the pipeline at all.",
    ]))

    # ---------- Section 4 ----------
    story.append(P("4. What we improved - gap by gap", H1))
    rows = [
        ["Only US tax law",
         "Indian welfare schemes: 36 schemes in 21 categories, with eligibility, "
         "money rules, documents and appeals.",
         "Welfare decisions, not tax."],
        ["Needs a complete case",
         "Three answers: <b>eligible / ineligible / needs_info</b>. The system names "
         "the missing field or paper, and shows the verdict if completed.",
         "Honest about incomplete records."],
        ["AI sits in the decision path",
         "A <b>deterministic rule engine</b> decides; the AI may only rephrase. "
         "Runs offline, zero cost.",
         "No hallucinated decisions."],
        ["Not exact (10% money tolerance)",
         "The amount is computed in Python code, never guessed by a model.",
         "<b>0.0</b> entitlement error."],
        ["Single answer path",
         "A second, independent agent re-derives the decision by a different code "
         "path. Disagreement becomes needs_info.",
         "Verification worth <b>1.78</b> points."],
        ["No proof shown to the user",
         "Every verdict prints the exact <b>clause IDs</b> that decided it.",
         "A citizen or officer can check it by hand."],
        ["No advice, no appeals",
         "Counterfactual advisor (smallest change to qualify, verified by "
         "re-running rules), document-gap analyzer, and appeal generation.",
         "Tells the citizen what to do next."],
        ["Stops after the decision",
         "A 7-agent <b>money-trace</b> module checks if the payment reached the "
         "citizen (received / not_credited / partial / diverted), detects mule "
         "rings, and drafts an escalation notice.",
         "Covers the money after payment."],
        ["No shared, scoreable benchmark",
         "247 questions, 29 edge cases, 25 counterfactuals, a shared scorer, an "
         "ablation harness, and a public leaderboard.",
         "Others can be scored on the same items."],
        ["Slow and model-dependent",
         "Pure Python over JSON/text; all 247 items run in seconds on one CPU, with "
         "no API key and no network.",
         "Reproducible on a laptop."],
    ]
    story.append(make_table(
        ["Base-paper gap", "What YojanaBench does", "Result / proof"],
        rows, [3.6 * cm, 9.0 * cm, 4.0 * cm]))

    # ---------- Section 5 ----------
    story.append(P("5. The six biggest improvements, in plain words", H1))

    story.append(P("(a) From tax to welfare", H2))
    story.append(P(
        "The base paper asks \"how much tax does this person owe?\" We ask the "
        "question a citizen actually has: \"do I qualify for this scheme, how much "
        "will I get, why, and what do I do if I am rejected?\" Our corpus covers 36 "
        "real Indian welfare schemes across 21 categories, not one tax code."))

    story.append(P("(b) From two answers to three answers", H2))
    story.append(P(
        "The base paper must say either yes or no. But real citizen records are "
        "often incomplete. We added a third answer, <b>needs_info</b>, which says "
        "\"the record is not complete yet\", names the missing fields or documents, "
        "and even shows what the verdict would be if the missing items were "
        "supplied. This is the single most important design change."))

    story.append(P("(c) From \"AI decides\" to \"code decides, AI only explains\"", H2))
    story.append(P(
        "In the base paper, the AI is still involved in reading the rules and "
        "facts. In our system, the <b>final decision and all arithmetic are pure "
        "Python</b>. A language model is optional and may only rephrase the "
        "sentence. So the decision cannot be hallucinated, and it is free and "
        "offline. Our ablation confirms the value: swap the code arithmetic for a "
        "model-style guess and the money error jumps from 0 to <b>1235.49</b>."))

    story.append(P("(d) From a number to a proof", H2))
    story.append(P(
        "Every clause in our corpus has a stable ID (for example, a scheme's "
        "second eligibility clause). Every verdict prints the IDs of the clauses "
        "that decided it. A separate verification agent re-computes the decision "
        "by a second code path; if the two paths disagree, the case becomes "
        "needs_info and goes to a human. Removing this check costs <b>1.78</b> "
        "accuracy points, which shows it is doing real work."))

    story.append(P("(e) From \"you are not eligible\" to \"here is what to do\"", H2))
    story.append(P(
        "For a rejection, our counterfactual advisor finds the <b>smallest change</b> "
        "that would make the citizen eligible, refuses impossible changes (you "
        "cannot change your age), and then <b>verifies its own advice by re-running "
        "the rules</b>. The document-gap analyzer answers a very practical question: "
        "\"if I submit this missing paper, will it actually change the result?\" "
        "The system also drafts an appeal along the scheme's grievance hierarchy."))

    story.append(P("(f) From \"eligible\" to \"where is my money?\"", H2))
    story.append(P(
        "Even a correct eligibility answer is not the end. The base paper has no "
        "post-payment step. Our money-trace module follows a welfare payment from "
        "the sanction order to the bank account and returns a clear verdict: "
        "received, not credited, partial, diverted, failed, and so on. It can spot "
        "a \"mule ring\" (one account collecting money for many people) and it "
        "drafts an escalation letter to the right authority with a deadline."))

    # ---------- Section 6 ----------
    story.append(P("6. Our results in simple numbers", H1))
    story.append(P(
        "All numbers below are on our own 247-question benchmark, fully offline."))
    rows2 = [
        ["Verdict accuracy", "<b>99.4%</b> (167 of 168 scoreable)",
         "The decision (eligible / ineligible / needs_info) is right almost every time."],
        ["Entitlement error", "<b>0.0</b>",
         "The money amount is exactly right, not just within 10%."],
        ["Document F1", "<b>1.0</b>",
         "The list of required documents is exactly right."],
        ["Edge-case accuracy", "<b>28 of 29</b>",
         "Boundary ages, incomes, category swaps and missing-document cases."],
        ["Hand-authored decisions", "<b>48 of 49</b>",
         "The honest, independent block decides correctly."],
        ["Remove verification", "<b>-1.78 points</b>",
         "The second check is genuinely useful."],
        ["LLM-style arithmetic", "Money error <b>1235.49</b>",
         "Verdicts stay the same, but the amount is ruined - so code must do the maths."],
        ["Cost / speed", "<b>Zero cost</b>, seconds",
         "No model, no API key, no network; runs on a laptop."],
    ]
    story.append(make_table(
        ["Metric", "Our result", "What it means"],
        rows2, [4.0 * cm, 4.4 * cm, 8.2 * cm]))

    # ---------- Section 7 ----------
    story.append(P("7. Where the base paper is still ahead (a fair trade-off)", H1))
    story.append(P(
        "We should not pretend our system is better at everything. There is an "
        "honest trade:"))
    story.extend(bullets([
        "<b>Reading a brand-new law.</b> The base paper can, in principle, read a new "
        "statute and build the rules itself. Our system cannot: a scheme must be "
        "encoded by us first. So for <i>arbitrary new documents</i>, the base paper's "
        "approach is ahead.",
        "<b>Open legal text.</b> The base paper works on real statutory text. Our "
        "rules are a simplified, hand-encoded version of the scheme rules. If our "
        "encoding is wrong, the answer key can be wrong in the same way.",
        "<b>Scope of the method.</b> The base paper's contribution is a general way "
        "to combine language and logic. Our contribution is a concrete, auditable "
        "system and benchmark for welfare, not a new general reasoning method.",
    ]))

    # ---------- Section 8 ----------
    story.append(P("8. Our own honest limitations", H1))
    story.append(P("For balance, these are the weak points of our work:"))
    story.extend(bullets([
        "The scheme rules are our reading of the official rules, not the official "
        "text. Amounts and ceilings are simplified and should be checked before real use.",
        "191 of the 247 questions are generated by the same engine being tested, so "
        "they are circular. Only the 56 hand-written questions are a truly "
        "independent test.",
        "On free-text wording, our system is weak: it decides correctly but "
        "paraphrases loosely (only about 19.6% answer accuracy on the independent block).",
        "35 of 36 schemes are central; only one is a state scheme (Maharashtra). The "
        "corpus is English-only at the benchmark level.",
        "The money-trace ledger is synthetic (20 transactions), so it fixes the "
        "interface but cannot estimate a real fraud rate.",
        "The public leaderboard currently has no language model scored on the same "
        "items yet.",
    ]))

    # ---------- Section 9 ----------
    story.append(P("9. One-line conclusion", H1))
    story.append(callout(
        "The base paper proves that <b>separating rule-reading from rule-applying</b> "
        "makes AI legal reasoning more reliable. Our paper keeps that idea and turns "
        "it into something a citizen can actually use: <b>an exact, offline, "
        "clause-cited welfare decision that also handles missing papers, gives "
        "verified advice, supports appeals, and traces the money after payment.</b>",
        bg=colors.HexColor("#eaf5ee"), border=GREEN))

    # ---------- References ----------
    story.append(P("References", H1))
    story.append(P(
        "[Base paper] A. Sadowski and J. A. Chudziak, \"On Verifiable Legal "
        "Reasoning: A Multi-Agent Framework with Formalized Knowledge "
        "Representations,\" arXiv:2509.00710, 2025."))
    story.append(P(
        "[Our paper] M. Patil, P. Landge, S. Nakhate, and O. Bhavsar, "
        "\"YojanaBench: An Open Benchmark for Auditable Welfare-Scheme Decision "
        "Reasoning with Tri-State Verdicts, Clause-Cited Evidence, and "
        "Post-Disbursement Money Traces,\" 2026 (submission draft)."))

    doc.build(story)
    print("wrote", OUT)


if __name__ == "__main__":
    build()
