"""
make_indian_base_paper_pdf.py
-----------------------------
Builds a simple-language PDF comparing the INDIAN base paper
(Ramathilagam et al., "AI-Driven Conversational Agent for Enhancing
Government Schemes", 2025) with YojanaBench, using an Indian worked example.

Usage:
    python docs/make_indian_base_paper_pdf.py
"""
import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle,
)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "Indian_Base_Paper_vs_YojanaBench_Simple.pdf")

NAVY = colors.HexColor("#12385c")
BLUE = colors.HexColor("#1f6fb2")
INK = colors.HexColor("#1c2533")
MUTED = colors.HexColor("#5b6577")
LIGHT = colors.HexColor("#eef3f9")
LIGHT2 = colors.HexColor("#f7f9fc")
GREEN = colors.HexColor("#1f7a4d")
SAFFRON = colors.HexColor("#b45a00")

styles = getSampleStyleSheet()

BODY = ParagraphStyle(
    "Body", parent=styles["BodyText"], fontName="Helvetica", fontSize=10.5,
    leading=15.5, textColor=INK, spaceAfter=6, alignment=TA_LEFT,
)
SMALL = ParagraphStyle("Small", parent=BODY, fontSize=9, leading=12.5,
                       textColor=MUTED)
TITLE = ParagraphStyle("Title", parent=BODY, fontName="Helvetica-Bold",
                       fontSize=24, leading=29, textColor=NAVY, spaceAfter=4)
SUBTITLE = ParagraphStyle("Subtitle", parent=BODY, fontName="Helvetica",
                          fontSize=12.5, leading=17, textColor=MUTED,
                          spaceAfter=10)
H1 = ParagraphStyle("H1", parent=BODY, fontName="Helvetica-Bold", fontSize=16,
                    leading=20, textColor=NAVY, spaceBefore=15, spaceAfter=7)
H2 = ParagraphStyle("H2", parent=BODY, fontName="Helvetica-Bold", fontSize=12,
                    leading=16, textColor=BLUE, spaceBefore=9, spaceAfter=4)
BULLET = ParagraphStyle("Bullet", parent=BODY, leftIndent=14, bulletIndent=4,
                        spaceAfter=4)
NUM = ParagraphStyle("Num", parent=BODY, leftIndent=18, bulletIndent=2,
                     spaceAfter=5)
TABLE_HEAD = ParagraphStyle("TH", parent=BODY, fontName="Helvetica-Bold",
                            fontSize=8.6, leading=11, textColor=colors.white,
                            spaceAfter=0)
TABLE_BODY = ParagraphStyle("TB", parent=BODY, fontSize=8.5, leading=11,
                            spaceAfter=0)


def P(text, style=BODY):
    return Paragraph(text, style)


def bullets(items, style=BULLET):
    return [Paragraph(it, style, bulletText="\u2022") for it in items]


def numbered(items):
    return [Paragraph(it, NUM, bulletText="%d." % i)
            for i, it in enumerate(items, 1)]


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
        data.append([c if isinstance(c, Paragraph) else Paragraph(c, TABLE_BODY)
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
                      "Indian base paper (Ramathilagam et al.) vs YojanaBench - simple explanation")
    canvas.drawRightString(A4[0] - 2 * cm, 1.05 * cm, "Page %d" % doc.page)
    canvas.restoreState()


def build():
    doc = BaseDocTemplate(
        OUT, pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=1.7 * cm, bottomMargin=1.9 * cm,
        title="Indian Base Paper vs YojanaBench - Simple Explanation",
        author="YojanaBench project",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height,
                  id="normal")
    doc.addPageTemplates([PageTemplate(id="all", frames=[frame], onPage=footer)])

    story = []

    # ---------- Cover ----------
    story.append(P("Indian Base Paper vs Our Work", TITLE))
    story.append(P("Ramathilagam et al. (2025) and YojanaBench, explained in "
                   "very simple language", SUBTITLE))
    story.append(Spacer(1, 3))
    story.append(callout(
        "<b>Short answer.</b> The Indian base paper builds a friendly chatbot "
        "that helps citizens in Tamil Nadu find <b>government healthcare "
        "schemes</b> and get personalized suggestions. Our paper keeps the "
        "friendly front end, but adds the part that can be checked: "
        "<b>an exact, clause-cited decision</b> for <b>35 Indian welfare "
        "schemes</b> - with an honest \"need more information\" answer, exact "
        "money calculation, advice, appeals, and a way to trace the money after "
        "it is paid.",
        bg=colors.HexColor("#e8f1fa"), border=BLUE))
    story.append(Spacer(1, 6))
    story.append(P(
        "<b>Note on sources.</b> The base paper is closed access on IEEE Xplore. "
        "This comparison uses its publicly available abstract and the project's "
        "reference sheet. We compare only what is publicly described; we do not "
        "claim to know its full internal results.", SMALL))

    # ---------- 1 ----------
    story.append(P("1. The Indian base paper in simple words", H1))
    story.append(P(
        "<b>Title:</b> \"AI-Driven Conversational Agent for Enhancing Government "
        "Schemes\".<br/>"
        "<b>Authors:</b> A. Ramathilagam, Vignesh Abranantham T, Nova S, and "
        "Elamparithi Pandian.<br/>"
        "<b>Venue:</b> IEEE ICCIES 2025. DOI: 10.1109/ICCIES63851.2025.11033042."))
    story.append(P(
        "<b>The problem it looks at.</b> Many citizens are entitled to government "
        "healthcare schemes but do not know which scheme applies to them, what "
        "benefit they get, or how to apply. The information is scattered, and "
        "ordinary form-based portals are hard for non-technical people."))
    story.append(P("<b>What it proposes:</b>", H2))
    story.extend(bullets([
        "<b>A conversational chatbot.</b> The citizen asks questions in normal "
        "language and the bot explains government healthcare services in an easy way.",
        "<b>Personalized recommendations.</b> Suggestions are based on the "
        "citizen's demographic details, not one generic list for everyone.",
        "<b>Learning from feedback.</b> The system is described as improving its "
        "answers by analysing user interactions and feedback.",
        "<b>Real-time updates.</b> The bot is meant to stay current when new "
        "medical services or policies are announced.",
        "<b>Security.</b> Strong security measures are said to protect sensitive "
        "citizen information.",
        "<b>Citizen participation.</b> The chatbot encourages citizens to take "
        "part in managing their healthcare by giving useful information.",
    ]))
    story.append(P(
        "<b>Domain:</b> government <b>healthcare</b> services for citizens in "
        "<b>Tamil Nadu</b>. The public abstract does not publish a decision-level "
        "benchmark, a clause-level audit trail, or a reproducible evaluation "
        "protocol for eligibility decisions."))

    # ---------- 2 ----------
    story.append(P("2. What the Indian base paper does well", H1))
    story.append(P("We should be fair first. The base paper has real strengths:"))
    story.extend(bullets([
        "<b>Easy for common people.</b> A chatbot is friendlier than a long form, "
        "especially for citizens who are not comfortable with technology.",
        "<b>Personalization.</b> Using the citizen's profile is the right idea; a "
        "generic answer helps nobody.",
        "<b>Feedback loop.</b> The intention to learn from real interactions is "
        "useful for improving over time.",
        "<b>Keeping up to date.</b> Real-time updates matter because schemes and "
        "policies change.",
        "<b>Focus on trust.</b> Security of personal data is treated as important.",
        "<b>Citizen-first aim.</b> The goal is to make access inclusive, not just "
        "to build a portal.",
    ]))

    # ---------- 3 ----------
    story.append(P("3. Drawbacks (gaps) in the Indian base paper", H1))
    story.append(P(
        "These are not mistakes. They are limits of what the public description "
        "covers. They are exactly the gaps our paper tries to close."))
    story.extend(numbered([
        "<b>Only healthcare schemes.</b> The work is about health services, not "
        "the full range of welfare: pensions, food, farming, housing, employment, "
        "scholarships, and so on.",
        "<b>Only Tamil Nadu.</b> The scope is one state. A national citizen may "
        "face completely different central schemes.",
        "<b>It recommends; it does not decide.</b> A chatbot can say \"you may be "
        "eligible\", but it does not give a reproducible yes/no decision that an "
        "officer can audit.",
        "<b>No exact benefit amount.</b> The public description does not show a "
        "rule-based calculation of how much money the citizen will receive.",
        "<b>No answer for incomplete records.</b> Real applications often miss a "
        "document or a detail. The base paper has no honest \"we need more "
        "information\" outcome that names what is missing.",
        "<b>No clause-level proof.</b> It does not cite the exact rule or clause "
        "that decided the case, so the citizen cannot check the reasoning.",
        "<b>No independent verification.</b> The answer comes from one path. If "
        "that path is wrong, nothing catches it.",
        "<b>No advice and no appeal path.</b> It cannot say \"change this one thing "
        "and you will qualify\", cannot say whether a missing paper would change "
        "the result, and does not guide the citizen to the appeal authority.",
        "<b>It stops at the decision.</b> After the money is sanctioned and paid, "
        "it has nothing to say about whether the money actually reached the citizen.",
        "<b>No open benchmark or leaderboard.</b> There is no public answer key "
        "that other teams or models can be scored on for Indian welfare decisions.",
        "<b>Claims are not publicly evidenced.</b> Because the paper is closed "
        "access, the public abstract does not give measured accuracy, test-set "
        "size, or reproducible results for the personalization, feedback, "
        "real-time update, and security claims.",
    ]))

    # ---------- 4 ----------
    story.append(P("4. What we improved - gap by gap", H1))
    rows = [
        ["Healthcare only",
         "35 Indian welfare schemes in 21 categories: pension, food, farming, "
         "housing, employment, scholarships, insurance, energy, women, health, "
         "and more.",
         "Welfare decisions, not only health."],
        ["Tamil Nadu only",
         "Central schemes across India plus one state scheme (Maharashtra).",
         "Pan-India scope."],
        ["Chatbot recommends",
         "A deterministic rule engine returns <b>eligible / ineligible / "
         "needs_info</b>; the chatbot only explains.",
         "A decision you can audit."],
        ["No exact amount",
         "The benefit is computed in Python code from the scheme's rule, never "
         "guessed by a model.",
         "<b>0.0</b> entitlement error."],
        ["No incomplete-record answer",
         "A third verdict, <b>needs_info</b>, names the missing field or document "
         "and shows the verdict if it were complete.",
         "Honest about missing papers."],
        ["No proof",
         "Every verdict prints the exact <b>clause IDs</b> (e.g. PMKISAN-C3) that "
         "decided it.",
         "Citizen or officer can check it."],
        ["No verification",
         "A second, independent agent re-derives the decision by a different code "
         "path; disagreement becomes needs_info.",
         "Verification worth <b>1.78</b> points."],
        ["No advice or appeal",
         "Counterfactual advisor (smallest change to qualify, verified by "
         "re-running rules), document-gap analyzer, and appeal generation.",
         "Tells the citizen what to do next."],
        ["Stops after the decision",
         "A 7-agent <b>money-trace</b> module checks whether the payment reached "
         "the citizen, detects mule rings, and drafts an escalation notice.",
         "Covers the money after payment."],
        ["No open benchmark",
         "241 questions, 29 edge cases, 25 counterfactuals, a shared scorer, an "
         "ablation harness, and a public leaderboard.",
         "Others can be scored on the same items."],
        ["Security was only a claim",
         "Role-based logins (beneficiary / official) with PBKDF2 password hashing "
         "and signed tokens; per-role complaint scoping.",
         "Security is actually built in."],
    ]
    story.append(make_table(
        ["Base-paper gap", "What YojanaBench does", "Result / proof"],
        rows, [3.5 * cm, 9.1 * cm, 4.0 * cm]))

    # ---------- 5 ----------
    story.append(P("5. A real Indian example: PM-KISAN", H1))
    story.append(P(
        "<b>The citizen.</b> Ramesh is a small farmer in Maharashtra. He owns "
        "cultivable land, is not an institutional landholder, and does not pay "
        "income tax. He has his land record (Khatauni / 7-12 extract), Aadhaar "
        "card, and bank passbook."))
    story.append(P("<b>What the base paper's chatbot can do:</b>", H2))
    story.append(P(
        "It can explain PM-KISAN, suggest it as a relevant scheme based on his "
        "profile, and answer follow-up questions. This is useful, but it is "
        "advice, not a checkable decision. It does not prove the answer with the "
        "exact clause, compute the instalment amount under an explicit rule, or "
        "say what happens if one document is missing."))
    story.append(P("<b>What YojanaBench does with the same case:</b>", H2))
    story.extend(bullets([
        "<b>Clause checks.</b> PMKISAN-C1 (is a landholding farmer) = true; "
        "PMKISAN-C2 (not an institutional landholder) = true; PMKISAN-C3 (not an "
        "income-tax payer) = true. Verdict: <b>eligible</b>.",
        "<b>Exact money.</b> Rule PMKISAN-E1 gives <b>Rs. 2,000 per instalment</b>, "
        "three instalments a year, so <b>Rs. 6,000 per year</b> - computed in code, "
        "not guessed.",
        "<b>Documents.</b> It lists PMKISAN-D1 (land record), PMKISAN-D2 (Aadhaar), "
        "and PMKISAN-D3 (bank passbook).",
        "<b>Appeal path.</b> District Agriculture Officer within 30 days, then the "
        "State Nodal Officer (PM-KISAN) within 60 days.",
        "<b>If the land record is missing.</b> The verdict becomes <b>needs_info</b>, "
        "it names PMKISAN-D1, and it shows \"verdict if complete: eligible\".",
        "<b>If Ramesh were an income-tax payer.</b> The verdict becomes "
        "<b>ineligible</b> because PMKISAN-C3 fails, and no amount is computed.",
    ]))
    story.append(Spacer(1, 2))
    story.append(callout(
        "<b>In one line:</b> the base paper says <i>\"you may be eligible, here is "
        "some information\"</i>. Our system says <i>\"you are eligible, you will "
        "get Rs. 6,000 a year, these are the clauses that decided it, these papers "
        "are needed, and here is where to appeal\"</i> - and it can prove each part.",
        bg=colors.HexColor("#eaf5ee"), border=GREEN))

    # ---------- 6 ----------
    story.append(P("6. Our results in simple numbers", H1))
    story.append(P(
        "All numbers below are on our own 241-question benchmark over 35 Indian "
        "schemes, fully offline."))
    rows2 = [
        ["Verdict accuracy", "<b>99.4%</b>",
         "The decision (eligible / ineligible / needs_info) is right almost every time."],
        ["Entitlement error", "<b>0.0</b>",
         "The money amount is exactly right, not just approximately right."],
        ["Document F1", "<b>1.0</b>",
         "The list of required documents is exactly right."],
        ["Calibration error", "<b>0.036</b>",
         "The system's confidence matches how often it is correct."],
        ["Edge-case accuracy", "<b>96.6%</b>",
         "Boundary ages, incomes, category swaps and missing-document cases."],
        ["Remove verification", "<b>-1.78 points</b>",
         "The second check is genuinely useful."],
        ["LLM-style arithmetic", "Money error <b>1235.49</b>",
         "Verdicts stay the same, but the amount is ruined - so code must do the maths."],
        ["Cost / speed", "<b>Zero cost</b>, seconds",
         "No model, no API key, no network; runs on a laptop."],
    ]
    story.append(make_table(
        ["Metric", "Our result", "What it means"],
        rows2, [4.0 * cm, 4.2 * cm, 8.4 * cm]))

    # ---------- 7 ----------
    story.append(P("7. Our own honest limitations", H1))
    story.append(P(
        "A fair comparison must include our weak points too:"))
    story.extend(bullets([
        "The scheme rules are our reading of the official rules, not the official "
        "text. Amounts and ceilings are simplified and should be checked before "
        "real use.",
        "Some benchmark questions are generated by the same engine being tested, "
        "so those are circular. The hand-written questions are the independent test.",
        "On free-text wording, our system is weak: it decides correctly but "
        "paraphrases loosely.",
        "34 of 35 schemes are central; only one is a state scheme (Maharashtra). "
        "The benchmark is English-only, with Hindi and Marathi aliases only in the "
        "assistant layer.",
        "The money-trace ledger is synthetic (20 transactions), so it fixes the "
        "interface but cannot estimate a real fraud rate.",
        "The base paper may have internal results that are not public; our "
        "criticism is limited to what its public abstract actually shows.",
    ]))

    # ---------- 8 ----------
    story.append(P("8. One-line conclusion", H1))
    story.append(callout(
        "The Indian base paper makes scheme access <b>friendlier</b>. Our paper "
        "makes it <b>accountable</b>: the same friendly conversation now ends in an "
        "exact, offline, clause-cited decision that handles missing papers, gives "
        "verified advice, supports appeals, and traces the money after payment.",
        bg=colors.HexColor("#eaf5ee"), border=GREEN))

    # ---------- References ----------
    story.append(P("References", H1))
    story.append(P(
        "[Base paper] A. Ramathilagam, T. Vignesh Abranantham, S. Nova, and "
        "E. Pandian, \"AI-Driven Conversational Agent for Enhancing Government "
        "Schemes,\" in Proc. Int. Conf. Computational Innovations and Engineering "
        "Sustainability (ICCIES), 2025, doi: 10.1109/ICCIES63851.2025.11033042."))
    story.append(P(
        "[Our paper] M. Patil, P. Landge, S. Nakhate, and O. Bhavsar, "
        "\"AI-Driven Conversational Agent for Enhancing Government Schemes: A "
        "Rule-Grounded and Auditable Framework,\" 2026 (submission draft)."))
    story.append(P(
        "[Scheme data] PM-KISAN scheme schema, YojanaBench corpus "
        "(data/schemes/PMKISAN-2023.json).", SMALL))

    doc.build(story)
    print("wrote", OUT)


if __name__ == "__main__":
    build()
