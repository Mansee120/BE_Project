"""Tests for Data Analysis DOCX generation + emailing it as an attachment."""
import base64
import email
import io

import pytest
from fastapi.testclient import TestClient

from backend import config, data_report_docx
from backend.app import app

client = TestClient(app)

# 1x1 transparent PNG
_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")
_DATA_URL = "data:image/png;base64," + base64.b64encode(_PNG).decode("ascii")

PAYLOAD = {
    "date": "2026-12-07",
    "scheme_name": "Test Scheme",
    "values": {
        "total": 100, "eligible": 23, "not_eligible": 77, "other": 0,
        "eligible_pct": 23.0, "not_eligible_pct": 77.0, "other_pct": 0.0,
        "received_pct": 23.0, "traced_pct_of_received": 78.3,
        "sanctioned": 5000000, "money_received_estimate": 1150000,
        "money_remaining": 3850000, "remaining_pct": 77.0,
        "projected_sanction": 1150000, "amount_per": 50000,
        "last_year_eligible": 20, "last_year_sanctioned": 4500000,
        "last_year_scaled_sanction": 5175000,
    },
    "charts": [
        {"title": "Figure 1 — People breakdown (donut chart)",
         "caption": "Share of applicants by verdict.",
         "image_data_url": _DATA_URL,
         "legend": [{"label": "Eligible", "display": "23 (23.0%)"},
                    {"label": "Not eligible", "display": "77 (77.0%)"}]},
    ],
}


@pytest.fixture(autouse=True)
def isolated_outbox(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "OUTBOX_DIR", str(tmp_path / "outbox"))
    monkeypatch.setattr(config, "RUNTIME_DIR", str(tmp_path))
    monkeypatch.setattr(config, "NOTIFICATION_LOG_PATH", str(tmp_path / "log.json"))


def test_fmt_inr_indian_grouping():
    assert data_report_docx.fmt_inr(5000000) == "₹50,00,000"
    assert data_report_docx.fmt_inr(12345678) == "₹1,23,45,678"
    assert data_report_docx.fmt_inr(999) == "₹999"
    assert data_report_docx.fmt_inr(None) == "—"


def test_build_docx_contains_title_summary_and_chart():
    docx_docx = pytest.importorskip("docx")
    raw = data_report_docx.build_docx(PAYLOAD)
    assert raw.startswith(b"PK")  # docx is a zip package
    doc = docx_docx.Document(io.BytesIO(raw))
    text = "\n".join(p.text for p in doc.paragraphs)
    assert "Data Analysis Report" in text
    assert "Figure 1" in text
    table_text = "\n".join(c.text for t in doc.tables for r in t.rows for c in r.cells)
    assert "₹50,00,000" in table_text          # sanctioned, Indian grouping
    assert "Eligible" in table_text            # chart legend label
    assert "23 (23.0%)" in table_text          # chart legend value


def test_download_docx_endpoint():
    r = client.post("/api/data-analysis/docx", json=PAYLOAD)
    assert r.status_code == 200, r.text
    assert "wordprocessingml" in r.headers["content-type"]
    assert r.headers["content-disposition"].startswith("attachment;")
    assert r.content.startswith(b"PK")


def test_email_docx_attaches_file_to_outbox_message(tmp_path):
    r = client.post("/api/data-analysis/email-docx",
                    json={**PAYLOAD, "to": "officer@district.gov.in"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["filename"].endswith(".docx")
    assert body["delivery"]["attachments"] == [body["filename"]]
    eml_files = list((tmp_path / "outbox").glob("*.eml"))
    assert len(eml_files) == 1
    msg = email.message_from_bytes(eml_files[0].read_bytes())
    attachments = [p for p in msg.walk() if p.get_content_disposition() == "attachment"]
    assert len(attachments) == 1
    assert attachments[0].get_filename() == body["filename"]
    assert attachments[0].get_payload(decode=True).startswith(b"PK")


def test_email_docx_rejects_bad_recipient():
    r = client.post("/api/data-analysis/email-docx",
                    json={**PAYLOAD, "to": "not-an-email"})
    assert r.status_code == 400
