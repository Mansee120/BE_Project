"""
data_report_docx.py
-------------------
Builds a Word (.docx) document from a Data Analysis payload: a labelled
summary table, then each chart (PNG rendered by the dashboard) with its
caption and a label/value table underneath, so the document stays readable
even where images do not render.

Payload shape (all values optional; missing pieces are skipped):
    {
      "date": "2026-12-07", "scheme_name": "...", "scheme_id": "...",
      "values": {
        "total": 100, "eligible": 23, ..., "sanctioned": 5000000, ...
      },
      "charts": [
        {"title": "Figure 1 — ...", "caption": "...",
         "image_data_url": "data:image/png;base64,...",
         "legend": [{"label": "Eligible", "display": "23 · 23.0%"}, ...]},
        ...
      ],
    }
"""
import base64
import binascii
import io

_MAX_IMAGE_BYTES = 5 * 1024 * 1024
DOCX_MIME = ("application/vnd.openxmlformats-officedocument."
             "wordprocessingml.document")


def fmt_inr(value) -> str:
    """Format a number Indian-style (₹50,00,000) without locale support."""
    try:
        n = float(value)
    except (TypeError, ValueError):
        return "—"
    sign = "-" if n < 0 else ""
    digits = str(int(round(abs(n))))
    if len(digits) <= 3:
        return f"{sign}₹{digits}"
    head, tail = digits[:-3], digits[-3:]
    groups = []
    while len(head) > 2:
        groups.append(head[-2:])
        head = head[:-2]
    groups.append(head)
    groups.reverse()
    return f"{sign}₹{','.join(groups)},{tail}"


def fmt_pct(value) -> str:
    try:
        return f"{float(value):.1f}%"
    except (TypeError, ValueError):
        return "—"


def _decode_image(data_url):
    """Return PNG bytes from a data URL (or bare base64), or None if invalid."""
    if not data_url or not isinstance(data_url, str):
        return None
    text = data_url.strip()
    if "," in text and text.startswith("data:"):
        text = text.split(",", 1)[1]
    try:
        raw = base64.b64decode(text, validate=True)
    except (binascii.Error, ValueError):
        return None
    if not raw or len(raw) > _MAX_IMAGE_BYTES or not raw.startswith(b"\x89PNG"):
        return None
    return raw


def _summary_rows(values: dict):
    n = lambda k: values.get(k)
    rows = [
        ("Total applicants", n("total")),
        ("Eligible", f'{n("eligible")} ({fmt_pct(n("eligible_pct"))})' if n("eligible") is not None else None),
        ("Not eligible", f'{n("not_eligible")} ({fmt_pct(n("not_eligible_pct"))})' if n("not_eligible") is not None else None),
        ("Other / needs info", f'{n("other")} ({fmt_pct(n("other_pct"))})' if n("other") is not None else None),
        ("Received money (% of total)", fmt_pct(n("received_pct"))),
        ("Money traced (% of received)", fmt_pct(n("traced_pct_of_received"))),
        ("Money sanctioned", fmt_inr(n("sanctioned")) if n("sanctioned") is not None else None),
        ("Estimated money received", fmt_inr(n("money_received_estimate")) if n("money_received_estimate") is not None else None),
        ("Money remaining / undistributed", fmt_inr(n("money_remaining")) if n("money_remaining") is not None else None),
        ("Remaining percentage", fmt_pct(n("remaining_pct"))),
        ("Projected sanction", fmt_inr(n("projected_sanction")) if n("projected_sanction") is not None else None),
        ("Amount per beneficiary", fmt_inr(n("amount_per")) if n("amount_per") is not None else None),
        ("Last year eligible (%)", fmt_pct(n("last_year_eligible"))),
        ("Last year sanctioned", fmt_inr(n("last_year_sanctioned")) if n("last_year_sanctioned") is not None else None),
    ]
    if n("last_year_scaled_sanction") is not None:
        rows.append(("Last-year scaled prediction",
                     fmt_inr(n("last_year_scaled_sanction"))))
    return [(label, str(value)) for label, value in rows if value is not None]


def _add_table(doc, headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = header
        for run in cell.paragraphs[0].runs:
            run.bold = True
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = str(value)
    return table


def build_docx(payload: dict) -> bytes:
    """Build the Data Analysis .docx and return its bytes."""
    from docx import Document
    from docx.shared import Inches, Pt

    payload = payload or {}
    values = payload.get("values") or {}
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    for section in doc.sections:
        section.top_margin = Inches(0.6)
        section.bottom_margin = Inches(0.6)
        section.left_margin = Inches(0.7)
        section.right_margin = Inches(0.7)

    title = doc.add_heading("YojanaBench — Data Analysis Report", level=0)
    for run in title.runs:
        run.font.color.rgb = None
    meta = []
    if payload.get("date"):
        meta.append(f"Date: {payload['date']}")
    if payload.get("scheme_name"):
        meta.append(f"Scheme: {payload['scheme_name']}")
    elif payload.get("scheme_id"):
        meta.append(f"Scheme: {payload['scheme_id']}")
    if meta:
        doc.add_paragraph("  |  ".join(meta))

    doc.add_heading("Summary", level=1)
    rows = _summary_rows(values)
    if rows:
        _add_table(doc, ["Measure", "Value"], rows)
    else:
        doc.add_paragraph("No summary values were included.")

    for idx, chart in enumerate(payload.get("charts") or [], start=1):
        chart = chart or {}
        heading = chart.get("title") or f"Chart {idx}"
        doc.add_heading(heading, level=1)
        image = _decode_image(chart.get("image_data_url"))
        if image:
            doc.add_picture(io.BytesIO(image), width=Inches(6.0))
        legend = chart.get("legend") or []
        if legend:
            _add_table(doc, ["Label", "Value"],
                       [(item.get("label", ""), item.get("display", ""))
                        for item in legend if isinstance(item, dict)])
        caption = chart.get("caption")
        if caption:
            p = doc.add_paragraph(str(caption))
            for run in p.runs:
                run.italic = True
                run.font.size = Pt(9)

    doc.add_paragraph("Generated by YojanaBench (academic demo project).")
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def docx_filename(payload: dict) -> str:
    date = str((payload or {}).get("date") or "report").replace("/", "-")
    return f"data-analysis-{date}.docx"
