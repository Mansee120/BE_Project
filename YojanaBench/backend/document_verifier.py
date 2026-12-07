"""
document_verifier.py
--------------------
Deterministic upload-based document verification for the dashboard.

The Verification Agent looks at the actual bytes a citizen uploads and gives
each document an authenticity score (0-100 %) using checks that can be
explained to an officer:

  * file signature / extension agreement,
  * readable text (PDF, DOCX, TXT),
  * keywords that belong to the declared document type,
  * the applicant's name appearing on the paper,
  * government / issuing-authority markers,
  * obvious sample / forged / edited markers,
  * PDF metadata and digital-signature traces.

Images without OCR are scored conservatively and flagged for manual review.
This is a transparent heuristic screen - not a forensic laboratory - but it
turns the same evidence the audit pipeline uses into a citizen-facing
verification report and a grounded notice when fraud is suspected.
"""
import base64
import io
import re
import zipfile
from datetime import datetime
from typing import List, Optional

MAX_FILE_BYTES = 6 * 1024 * 1024
MIN_FILE_BYTES = 1024

_DOC_KEYWORDS = [
    ("aadhaar", ["aadhaar", "aadhar", "uidai", "unique identification",
                 "आधार", "आधार कार्ड"]),
    ("age", ["birth", "date of birth", "dob", "age", "school",
             "जन्म", "जन्मतिथि", "वय"]),
    ("birth", ["birth", "date of birth", "dob", "जन्म", "जन्मतिथि"]),
    ("bpl", ["bpl", "below poverty", "ration", "antyodaya",
             "priority household", "गरीबी", "राशन"]),
    ("ration", ["ration", "bpl", "antyodaya", "priority household",
                "राशन", "अंत्योदय"]),
    ("income", ["income", "salary", "revenue", "annual", "आय", "उत्पन्न"]),
    ("caste", ["caste", "community", "scheduled", "obc", "sc", "st",
               "जाति", "समाज"]),
    ("disability", ["disability", "disabled", "handicap", "divyang",
                    "विकलांग", "दिव्यांग"]),
    ("domicile", ["domicile", "residence", "resident", "address",
                  "निवास", "पता"]),
    ("residence", ["residence", "resident", "address", "domicile",
                   "निवास", "पता"]),
    ("bank", ["bank", "account", "passbook", "ifsc", "branch",
              "बैंक", "खाता"]),
    ("land", ["land", "khata", "khasra", "survey", "record", "plot",
              "भूमि", "जमीन"]),
    ("death", ["death", "deceased", "मृत्यु", "मृत्यू"]),
    ("marriage", ["marriage", "married", "विवाह", "लग्न"]),
    ("student", ["student", "school", "college", "course", "admission",
                 "छात्र", "विद्यार्थी"]),
]

_ISSUER_MARKERS = [
    "government", "govt", "department", "office", "authority", "india",
    "state", "district", "taluk", "tehsil", "municipal", "panchayat",
    "registrar", "uidai", "bank", "certificate", "issued", "seal",
    "signature", "शासन", "सरकार", "कार्यालय", "विभाग", "प्रमाणपत्र",
]

_TAMPER_TERMS = [
    "sample", "specimen", "draft copy", "void", "fake", "forged",
    "photoshop", "edited", "tampered", "not valid", "cancelled",
    "नमुना", "बनावट", "खोटे",
]

_EDITOR_MARKERS = ["photoshop", "illustrator", "canva", "gimp", "inkscape",
                   "paint.net"]

_SIGNATURES = {
    "pdf": (b"%PDF",),
    "png": (b"\x89PNG\r\n\x1a\n",),
    "jpeg": (b"\xff\xd8\xff",),
    "gif": (b"GIF87a", b"GIF89a"),
    "webp": (b"RIFF",),
}

_EXT_KIND = {
    "pdf": "pdf", "png": "png", "jpg": "jpeg", "jpeg": "jpeg",
    "gif": "gif", "webp": "webp", "docx": "docx", "txt": "text",
    "csv": "text",
}


def decode_upload(doc: dict) -> bytes:
    """Decode the base64 payload sent by the browser (data URLs tolerated)."""
    raw = (doc or {}).get("content_b64") or ""
    if raw.startswith("data:") and "," in raw:
        raw = raw.split(",", 1)[1]
    try:
        return base64.b64decode(raw, validate=False)
    except Exception:
        return b""


def _kind(data: bytes, filename: str) -> str:
    ext = (filename or "").rsplit(".", 1)[-1].lower()
    if ext == "docx" and data[:2] == b"PK":
        return "docx"
    for kind, sigs in _SIGNATURES.items():
        if any(data.startswith(sig) for sig in sigs):
            return kind
    if data[:2] == b"PK":
        return "zip"
    return _EXT_KIND.get(ext, "unknown")


def _extract(data: bytes, filename: str, kind: str):
    """Return (text, metadata, note) for a supported file."""
    text, meta, note = "", {}, ""
    if kind == "pdf":
        try:
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(data))
            meta = {str(k): str(v) for k, v in (reader.metadata or {}).items()}
            meta["pages"] = len(reader.pages)
            parts = []
            for page in reader.pages[:10]:
                try:
                    parts.append(page.extract_text() or "")
                except Exception:
                    continue
            text = "\n".join(parts)
        except Exception as exc:
            note = "PDF could not be parsed: " + str(exc)[:120]
    elif kind == "docx":
        try:
            import docx
            document = docx.Document(io.BytesIO(data))
            text = "\n".join(p.text for p in document.paragraphs)
        except Exception:
            try:
                with zipfile.ZipFile(io.BytesIO(data)) as zf:
                    xml = zf.read("word/document.xml").decode("utf-8", "ignore")
                text = re.sub(r"<[^>]+>", " ", xml)
            except Exception as exc:
                note = "DOCX could not be parsed: " + str(exc)[:120]
    elif kind == "text":
        text = data.decode("utf-8", "ignore")
    elif kind in ("png", "jpeg", "gif", "webp"):
        try:
            from PIL import Image
            with Image.open(io.BytesIO(data)) as img:
                meta = {"format": img.format, "size": list(img.size),
                        "mode": img.mode}
                exif = {}
                try:
                    exif = {str(k): str(v) for k, v in img.getexif().items()}
                except Exception:
                    exif = {}
                meta["exif"] = exif
                software = " ".join(
                    str(v) for k, v in exif.items()
                    if str(k).lower() in ("305", "software", "artist", "creator"))
                meta["software"] = software
        except Exception as exc:
            note = "Image could not be read: " + str(exc)[:120]
    return text, meta, note


def _doc_type_keywords(doc_type: str) -> List[str]:
    d = (doc_type or "").lower()
    for key, words in _DOC_KEYWORDS:
        if key in d:
            return words
    return _ISSUER_MARKERS


def _check(cid: str, label: str, status: str, detail: str, weight: int) -> dict:
    return {"id": cid, "label": label, "status": status,
            "detail": detail, "weight": weight}


def _score(checks: List[dict]) -> float:
    applicable = [c for c in checks if c["status"] != "neutral"]
    total = sum(c["weight"] for c in applicable)
    if not total:
        return 0.0
    earned = sum(c["weight"] for c in applicable if c["status"] == "pass")
    return round(100.0 * earned / total, 1)


def verify_document(doc: dict, applicant: dict, full_name: str = "") -> dict:
    """Verify one uploaded document and return a scored, explainable report."""
    filename = (doc.get("filename") or "upload").strip()
    doc_type = (doc.get("doc_type") or "").strip()
    raw_payload = doc.get("content_b64") or ""
    payload_too_large = len(raw_payload) > 9_000_000
    data = decode_upload(doc) if not payload_too_large else b""
    kind = _kind(data, filename) if data else "unknown"
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    expected = _EXT_KIND.get(ext)

    text, meta, note = _extract(data, filename, kind) if data else ("", {}, "")
    if payload_too_large:
        note = "Upload exceeds the 6 MB file-size limit."
    low = text.lower()
    has_text = len(text.strip()) >= 40
    name = (full_name or applicant.get("full_name") or "").strip().lower()

    checks = []

    if not data:
        checks.append(_check("file_present", "File received", "fail",
                             "No file bytes were uploaded.", 20))
    else:
        checks.append(_check("file_present", "File received", "pass",
                             f"{len(data):,} bytes received.", 20))

    format_bad = False
    if kind == "unknown":
        format_bad = True
        checks.append(_check("format", "File format is recognised", "fail",
                             "Unrecognised or unsupported file format.", 15))
    elif expected and kind != expected and not (expected == "docx" and kind == "zip"):
        format_bad = True
        checks.append(_check("format", "File format matches its extension",
                             "fail",
                             f"File looks like {kind.upper()} but is named .{ext}.",
                             15))
    else:
        checks.append(_check("format", "File format matches its extension",
                             "pass", f"Detected a valid {kind.upper()} file.", 15))

    if not data:
        checks.append(_check("size", "File size is plausible", "fail",
                             "Empty upload.", 5))
    elif not (MIN_FILE_BYTES <= len(data) <= MAX_FILE_BYTES):
        checks.append(_check("size", "File size is plausible", "fail",
                             f"Size {len(data):,} bytes is outside the "
                             f"{MIN_FILE_BYTES:,}-{MAX_FILE_BYTES:,} byte range.",
                             5))
    else:
        checks.append(_check("size", "File size is plausible", "pass",
                             "File size is within the accepted range.", 5))

    if kind in ("png", "jpeg", "gif", "webp") and not has_text:
        checks.append(_check("text", "Document text can be read", "neutral",
                             "Image upload: text cannot be read offline. "
                             "Manual review is required.", 15))
    elif has_text:
        checks.append(_check("text", "Document text can be read", "pass",
                             f"{len(text):,} characters of readable text found.",
                             15))
    else:
        checks.append(_check("text", "Document text can be read", "fail",
                             "No readable text found (scanned/blurred or "
                             "content-free file).", 15))

    if not has_text:
        checks.append(_check("doc_keywords",
                             "Content matches the declared document type",
                             "neutral",
                             "Cannot confirm content without readable text.", 20))
    else:
        keywords = _doc_type_keywords(doc_type)
        hits = [k for k in keywords if k in low]
        checks.append(_check(
            "doc_keywords", "Content matches the declared document type",
            "pass" if hits else "fail",
            ("Found matching terms: " + ", ".join(hits[:5])) if hits else
            f"No expected terms for '{doc_type or 'document'}' were found.",
            20))

    if not has_text or not name:
        checks.append(_check("name", "Applicant name appears on the document",
                             "neutral",
                             "Name cross-check needs readable text and a full "
                             "name on the form.", 10))
    else:
        tokens = [t for t in re.split(r"\W+", name) if len(t) >= 2]
        matched = [t for t in tokens if t in low]
        need = 1 if len(tokens) <= 1 else 2
        ok = len(matched) >= min(need, len(tokens))
        checks.append(_check(
            "name", "Applicant name appears on the document",
            "pass" if ok else "fail",
            (f"Matched name token(s): {', '.join(matched[:4])}." if matched else
             "The applicant's name was not found in the document text."), 10))

    if not has_text:
        checks.append(_check("issuer", "Issuing-authority markers present",
                             "neutral",
                             "Cannot check issuer markers without readable "
                             "text.", 10))
    else:
        hits = [k for k in _ISSUER_MARKERS if k in low]
        checks.append(_check(
            "issuer", "Issuing-authority markers present",
            "pass" if hits else "fail",
            ("Found: " + ", ".join(hits[:5])) if hits else
            "No government/issuer markers were found.", 10))

    tamper_hits = [t for t in _TAMPER_TERMS if t in low]
    meta_text = " ".join(str(v) for v in meta.values()).lower()
    editor_hits = [t for t in _EDITOR_MARKERS if t in meta_text]
    if tamper_hits:
        checks.append(_check("tamper", "No obvious tampering markers", "fail",
                             "Suspicious wording found: " + ", ".join(tamper_hits[:4]),
                             10))
    elif editor_hits:
        checks.append(_check("tamper", "No obvious tampering markers", "fail",
                             "Metadata shows an image-editing tool: " +
                             ", ".join(editor_hits[:3]), 10))
    else:
        checks.append(_check("tamper", "No obvious tampering markers", "pass",
                             "No sample/fake/editor markers were found.", 10))

    demo_hits = ("demo document generated by yojanabench" in low
                 or "yb-demo" in low)
    checks.append(_check(
        "demo_copy", "Document is an original copy (not a test artefact)",
        "fail" if demo_hits else "pass",
        ("This file carries a generated demo/test watermark, so it cannot be "
         "treated as an original certificate.") if demo_hits else
        "No demo/test-copy watermark was detected.", 5))

    if kind == "pdf" and meta:
        producer = str(meta.get("Producer") or "").lower()
        creator = str(meta.get("Creator") or "").lower()
        bad = [m for m in _EDITOR_MARKERS if m in producer or m in creator]
        checks.append(_check(
            "metadata", "PDF metadata looks like an issued document",
            "fail" if bad else "pass",
            ("Metadata names an editing tool: " + ", ".join(bad[:3]))
            if bad else "Metadata does not show an editing tool.", 5))
    else:
        checks.append(_check("metadata", "PDF metadata looks like an issued document",
                             "neutral", "Not applicable to this file type.", 5))

    if kind == "pdf":
        signed = b"/ByteRange" in data and b"/Sig" in data
        checks.append(_check("signature", "Digital signature detected",
                             "pass" if signed else "neutral",
                             "A digital-signature structure is present." if signed
                             else "No digital signature was found (not always "
                                  "required for government certificates).", 5))
    else:
        checks.append(_check("signature", "Digital signature detected",
                             "neutral", "Not applicable to this file type.", 5))

    score = _score(checks)
    forced_fake = bool(tamper_hits or editor_hits)
    if forced_fake:
        score = min(score, 35.0)
    elif format_bad:
        score = min(score, 60.0)
    elif not has_text:
        score = min(score, 65.0)
    if not data:
        score = 0.0

    if score >= 80:
        status, label = "genuine", "Genuine / verified"
    elif score >= 50:
        status, label = "suspicious", "Suspicious — needs manual review"
    else:
        status, label = "fake", "Fake / could not be authenticated"

    return {
        "filename": filename,
        "doc_type": doc_type,
        "kind": kind,
        "size_bytes": len(data),
        "score": score,
        "status": status,
        "status_label": label,
        "checks": checks,
        "metadata": meta,
        "note": note,
        "text_excerpt": re.sub(r"\s+", " ", text).strip()[:400],
    }


def _parse_issue_date(value: str):
    value = (value or "").strip()
    if not value:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d",
                "%d.%m.%Y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    return None


def verify_manual_document(entry: dict) -> dict:
    """Score a document whose details were typed in by hand (no upload).

    The citizen/officer enters the text printed on the document plus the
    declaring metadata (document type, issuing authority, reference number and
    issue date). The same transparent checks used for file uploads are applied
    to the typed text, and completeness of the manual metadata is scored so a
    sparse entry cannot pass as a genuine certificate.
    """
    doc_type = (entry.get("doc_type") or "").strip()
    full_name = (entry.get("full_name") or "").strip()
    issuer = (entry.get("issuer") or "").strip()
    doc_number = (entry.get("doc_number") or "").strip()
    issue_date_raw = (entry.get("issue_date") or "").strip()
    text = (entry.get("content_text") or "").strip()

    low = text.lower()
    has_text = len(text.strip()) >= 40
    combined = " ".join([text, issuer, doc_type]).lower()
    name = full_name.strip().lower()
    checks = []

    checks.append(_check(
        "content", "Document text was entered", "pass" if has_text else "fail",
        (f"{len(text):,} characters of document text captured.") if has_text
        else "Enter the text printed on the document (at least 40 characters).",
        20))

    if not has_text:
        checks.append(_check(
            "doc_keywords", "Content matches the declared document type",
            "neutral", "Cannot confirm content without readable text.", 20))
    else:
        keywords = _doc_type_keywords(doc_type)
        hits = [k for k in keywords if k in low]
        checks.append(_check(
            "doc_keywords", "Content matches the declared document type",
            "pass" if hits else "fail",
            ("Found matching terms: " + ", ".join(hits[:5])) if hits else
            f"No expected terms for '{doc_type or 'document'}' were found.",
            20))

    if not has_text or not name:
        checks.append(_check(
            "name", "Applicant name appears on the document", "neutral",
            "Name cross-check needs readable text and the applicant's full "
            "name.", 10))
    else:
        tokens = [t for t in re.split(r"\W+", name) if len(t) >= 2]
        matched = [t for t in tokens if t in low]
        need = 1 if len(tokens) <= 1 else 2
        ok = len(matched) >= min(need, len(tokens)) if tokens else False
        checks.append(_check(
            "name", "Applicant name appears on the document",
            "pass" if ok else "fail",
            (f"Matched name token(s): {', '.join(matched[:4])}." if matched
             else "The applicant's name was not found in the document text."),
            10))

    checks.append(_check(
        "issuer_authority", "Issuing authority is named", "pass" if issuer
        else "fail",
        f"Issuing authority: {issuer[:120]}." if issuer
        else "Enter the government office / authority that issued the document.",
        10))

    if not has_text and not issuer:
        checks.append(_check(
            "issuer", "Issuing-authority markers present", "neutral",
            "Cannot check issuer markers without readable text.", 10))
    else:
        hits = [k for k in _ISSUER_MARKERS if k in combined]
        checks.append(_check(
            "issuer", "Issuing-authority markers present",
            "pass" if hits else "fail",
            ("Found: " + ", ".join(hits[:5])) if hits
            else "No government/issuer markers were found.", 10))

    alnum = re.sub(r"[^A-Za-z0-9]", "", doc_number)
    checks.append(_check(
        "doc_number", "Document reference number is present",
        "pass" if len(alnum) >= 4 else "fail",
        f"Reference: {doc_number[:80]}." if len(alnum) >= 4
        else "Enter the printed document/reference number (at least 4 letters "
             "or digits).", 10))

    issue_date = _parse_issue_date(issue_date_raw)
    if issue_date is None:
        checks.append(_check(
            "issue_date", "Issue date is present and valid", "fail",
            "Enter a valid issue date (YYYY-MM-DD or DD/MM/YYYY).", 5))
    elif issue_date > datetime.now().date():
        checks.append(_check(
            "issue_date", "Issue date is present and valid", "fail",
            "Issue date is in the future.", 5))
    else:
        checks.append(_check(
            "issue_date", "Issue date is present and valid", "pass",
            f"Issued on {issue_date.isoformat()}.", 5))

    tamper_hits = [t for t in _TAMPER_TERMS if t in combined]
    editor_hits = [t for t in _EDITOR_MARKERS if t in combined]
    if tamper_hits:
        checks.append(_check(
            "tamper", "No obvious tampering markers", "fail",
            "Suspicious wording found: " + ", ".join(tamper_hits[:4]), 10))
    elif editor_hits:
        checks.append(_check(
            "tamper", "No obvious tampering markers", "fail",
            "Text mentions an image-editing tool: " +
            ", ".join(editor_hits[:3]), 10))
    else:
        checks.append(_check(
            "tamper", "No obvious tampering markers", "pass",
            "No sample/fake/editor markers were found.", 10))

    demo_hits = ("demo document generated by yojanabench" in low
                 or "yb-demo" in low)
    checks.append(_check(
        "demo_copy", "Document is an original copy (not a test artefact)",
        "fail" if demo_hits else "pass",
        ("This entry carries a generated demo/test watermark, so it cannot be "
         "treated as an original certificate.") if demo_hits
        else "No demo/test-copy watermark was detected.", 5))

    score = _score(checks)
    if tamper_hits or editor_hits:
        score = min(score, 35.0)
    elif not has_text:
        score = min(score, 65.0)

    if score >= 80:
        status, label = "genuine", "Genuine / verified"
    elif score >= 50:
        status, label = "suspicious", "Suspicious — needs manual review"
    else:
        status, label = "fake", "Fake / could not be authenticated"

    return {
        "filename": (doc_type or "Manual document") + " (manual entry)",
        "doc_type": doc_type,
        "kind": "manual",
        "size_bytes": len(text.encode("utf-8")),
        "score": score,
        "status": status,
        "status_label": label,
        "checks": checks,
        "metadata": {
            "issuer": issuer,
            "doc_number": doc_number,
            "issue_date": issue_date.isoformat() if issue_date else "",
        },
        "note": "",
        "text_excerpt": re.sub(r"\s+", " ", text).strip()[:400],
        "source": "manual",
    }


def verify_application(scheme: dict, applicant: dict, documents: List[dict],
                       full_name: str = "") -> dict:
    """Score every uploaded document and summarise the application."""
    reports = [verify_document(doc, applicant, full_name) for doc in documents]
    scores = [r["score"] for r in reports]
    overall = round(sum(scores) / len(scores), 1) if scores else 0.0
    fake = [r for r in reports if r["status"] == "fake"]
    suspicious = [r for r in reports if r["status"] == "suspicious"]
    if fake:
        status = "fake"
        overall = min(overall, 45.0)
    elif suspicious or overall < 80:
        status = "suspicious"
        overall = min(overall, 79.0)
    else:
        status = "genuine"
    return {
        "documents": reports,
        "overall_score": overall,
        "status": status,
        "fake_count": len(fake),
        "suspicious_count": len(suspicious),
        "document_count": len(reports),
    }


def build_notice(applicant: dict, email: str, scheme: dict, report: dict,
                 verdict: dict, missing: List[str],
                 integrity_flags: List[dict]) -> dict:
    """Compose a clear, defensible notice for a fraudulent/ineligible case."""
    name = (applicant.get("full_name") or applicant.get("name") or
            "Applicant").strip()
    authority = "Competent Authority"
    hierarchy = scheme.get("appeal_hierarchy") or []
    if hierarchy:
        authority = hierarchy[0].get("authority") or authority

    is_fake = report["status"] == "fake" or report["fake_count"] > 0
    is_ineligible = (verdict or {}).get("decision") == "ineligible"
    reasons = []
    if is_fake:
        bad = [r for r in report["documents"] if r["status"] != "genuine"]
        reasons.append(
            "The Document Verification Agent found that the following "
            "uploaded document(s) are fake, tampered, or could not be "
            "authenticated:\n" + "\n".join(
                f"  - {r['filename']} ({r['doc_type'] or 'document'}): "
                f"{r['score']}% — {r['status_label']}" for r in bad))
    if is_ineligible:
        reasons.append(
            "You do not currently satisfy the eligibility conditions for "
            f"{scheme.get('name', scheme.get('scheme_id'))}.\n"
            + ((verdict or {}).get("explanation") or ""))
    if missing:
        reasons.append("Missing mandatory document(s): " + ", ".join(missing) + ".")
    flagged = [f.get("detail") for f in (integrity_flags or []) if f.get("detail")]
    if flagged:
        reasons.append("Data-consistency findings:\n" + "\n".join(
            "  - " + d for d in flagged[:6]))

    subject = ("Government Verification Notice: suspected fake document — "
               + scheme.get("name", scheme.get("scheme_id"))
               if is_fake else
               "Government Verification Notice: scheme eligibility not met — "
               + scheme.get("name", scheme.get("scheme_id")))

    body = f"""GOVERNMENT SCHEME VERIFICATION NOTICE
Issuing authority: {authority}
Scheme: {scheme.get('name', scheme.get('scheme_id'))} ({scheme.get('scheme_id')})

Dear {name},

This notice is issued after an automated verification of the documents and
details submitted for the above scheme.

Document authenticity score: {report['overall_score']}% ({report['status']})
Documents checked: {report['document_count']} | Fake: {report['fake_count']} | Suspicious: {report['suspicious_count']}

{chr(10).join(reasons)}

You are hereby directed to:
  1. Upload genuine, legible and complete documents within 15 days.
  2. Not attempt to access or claim benefits under this scheme until your
     eligibility has been established.
  3. Submit any supporting proof to the authority named above if you believe
     this verification is incorrect.

If you fail to comply, this application will be rejected and the matter may be
referred to the competent authority for further action.

This is a system-generated notice from YojanaBench.
"""
    return {
        "subject": subject,
        "body_text": body.strip(),
        "recipient": email,
        "authority": authority,
        "notice_type": "fake_document" if is_fake else "ineligible",
        "fake": is_fake,
        "ineligible": is_ineligible,
    }


# ---------------------------------------------------------------------------
# Demo case builder (used by the dashboard "Load demo case" button)
# ---------------------------------------------------------------------------
_DEMO_PROFILE = {
    "age": 30, "gender": "male", "category": "General",
    "annual_income": 120000, "region": "rural", "state": "Maharashtra",
    "family_size": 4, "card_type": "PHH", "bpl": True,
    "disability_percent": 0, "is_widow": False, "is_farmer": True,
    "is_income_tax_payer": False, "is_institutional_landholder": False,
    "house_type": "kutcha", "owns_pucca_house": False, "secc_listed": True,
    "education_level": "12", "class_level": 12, "hosteller": False,
}


def _demo_adjust(profile: dict, clause: dict) -> None:
    op = clause.get("operator")
    if op in ("and", "or"):
        for child in clause.get("clauses", []):
            _demo_adjust(profile, child)
        return
    field = clause.get("field")
    if not field:
        return
    value = clause.get("value")
    current = profile.get(field)

    if op == "is_true":
        profile[field] = True
    elif op == "is_false":
        profile[field] = False
    elif op == "gte":
        if not isinstance(current, (int, float)) or current < value:
            profile[field] = value
    elif op == "lte":
        if not isinstance(current, (int, float)) or current > value:
            profile[field] = value
    elif op == "gt":
        profile[field] = (current + 1) if isinstance(current, (int, float)) \
            else value + 1
    elif op == "lt":
        profile[field] = (current - 1) if isinstance(current, (int, float)) \
            else value - 1
    elif op == "eq":
        profile[field] = value
    elif op == "ne":
        profile[field] = (value + 1) if isinstance(value, int) else "Other"
    elif op == "in" and isinstance(value, list) and value:
        profile[field] = value[0]
    elif op == "not_in" and isinstance(value, list) and current in value:
        profile[field] = "Other"
    elif op == "contains":
        profile[field] = [value] if value is not None else current


def _demo_doc_text(doc_name: str, full_name: str, profile: dict) -> str:
    d = (doc_name or "").lower()
    dob = "01/01/1990"
    address = "Village Shirur, Taluka Haveli, Pune, Maharashtra - 412208"
    lines = []
    if "aadhaar" in d:
        lines = [
            "GOVERNMENT OF INDIA",
            "UIDAI - Unique Identification Authority of India",
            "Aadhaar Card",
            f"Name: {full_name}",
            "Aadhaar Number: 1234 5678 9012",
            f"Date of Birth: {dob}",
            f"Address: {address}",
        ]
    elif "bank" in d:
        lines = [
            "STATE BANK OF INDIA",
            "Bank Account Passbook",
            f"Account Holder: {full_name}",
            "Account Number: 3021456789012",
            "IFSC: SBIN0001234",
            "Branch: Shirur, Pune",
            f"Address: {address}",
        ]
    elif "income" in d:
        lines = [
            "GOVERNMENT OF MAHARASHTRA",
            "Revenue Department - Tehsil Office Haveli",
            "Income Certificate",
            f"This is to certify that {full_name}",
            f"Annual income: Rs. {profile.get('annual_income', 120000)}",
            f"Address: {address}",
        ]
    elif "caste" in d:
        lines = [
            "GOVERNMENT OF MAHARASHTRA",
            "Social Welfare Department",
            "Caste Certificate",
            f"This is to certify that {full_name}",
            f"Social category: {profile.get('category', 'General')}",
            f"Address: {address}",
        ]
    elif "ration" in d:
        lines = [
            "DEPARTMENT OF FOOD AND PUBLIC DISTRIBUTION",
            "Government of Maharashtra",
            "Ration Card",
            f"Card Holder: {full_name}",
            f"Card Type: {profile.get('card_type', 'PHH')}",
            f"Family Size: {profile.get('family_size', 4)}",
            f"Address: {address}",
        ]
    elif "residence" in d or "domicile" in d or "address" in d:
        lines = [
            "GOVERNMENT OF MAHARASHTRA",
            "Tehsil Office Haveli - Revenue Department",
            "Residence Certificate",
            f"This is to certify that {full_name} is a resident of Maharashtra.",
            f"Address: {address}",
        ]
    elif "disability" in d:
        lines = [
            "GOVERNMENT OF INDIA",
            "Department of Empowerment of Persons with Disabilities",
            "Disability Certificate",
            f"Name: {full_name}",
            f"Disability: {profile.get('disability_percent', 40)} percent",
            f"Address: {address}",
        ]
    elif "mobile" in d:
        lines = [
            "GOVERNMENT OF INDIA",
            "Department of Telecommunications",
            "Telecom Service Provider",
            "Mobile Number Declaration",
            f"Subscriber Name: {full_name}",
            "Mobile Number: 9876543210",
            "This number is registered against the subscriber's Aadhaar.",
            f"Address: {address}",
        ]
    elif "land" in d:
        lines = [
            "GOVERNMENT OF MAHARASHTRA",
            "Land Records Department",
            "Land Record / Khata Extract",
            f"Owner Name: {full_name}",
            "Survey Number: 124/2, Village Shirur",
            f"Address: {address}",
        ]
    elif "death" in d:
        lines = [
            "GOVERNMENT OF MAHARASHTRA",
            "Registrar of Births and Deaths",
            "Death Certificate",
            f"Deceased Name: {full_name}",
            "Date of Death: 12/04/2024",
            "Registration Number: MH-PUN-2024-004521",
        ]
    elif "birth" in d or "age" in d:
        lines = [
            "GOVERNMENT OF MAHARASHTRA",
            "Registrar of Births and Deaths",
            "Birth Certificate",
            f"Child Name: {full_name}",
            f"Date of Birth: {dob}",
            "Registration Number: MH-PUN-1990-001234",
        ]
    elif "marriage" in d:
        lines = [
            "GOVERNMENT OF MAHARASHTRA",
            "Registrar of Marriages",
            "Marriage Certificate",
            f"Name: {full_name}",
            "Date of Marriage: 18/05/2015",
            "Registration Number: MH-PUN-2015-008812",
        ]
    elif "student" in d or "education" in d or "school" in d or "college" in d:
        lines = [
            "GOVERNMENT OF MAHARASHTRA",
            "Department of School Education",
            "Student Certificate",
            f"Student Name: {full_name}",
            f"Education Level: {profile.get('education_level', '12')}",
            "Institution: Zilla Parishad High School, Shirur",
        ]
    else:
        lines = [
            "GOVERNMENT OF INDIA",
            "Competent Authority - Public Welfare Department",
            doc_name or "Supporting Document",
            f"Name: {full_name}",
            f"Reference: YB-DEMO-{abs(hash(doc_name)) % 100000:05d}",
            f"Address: {address}",
        ]

    lines += [
        "",
        "This certificate is issued by the Government office named above",
        "under the seal and signature of the competent authority.",
        "The details recorded in this document match the applicant profile",
        "submitted with this application.",
        "This is a demo document generated by YojanaBench for dashboard testing.",
        "It must not be treated as a real government certificate.",
    ]
    filler = [
        "Issuing office: Tehsil Office Haveli, Pune, Maharashtra.",
        "Authorised signatory: District Competent Authority.",
        "Reference register: YB-DEMO-REGISTER-2026.",
        "For verification contact the issuing office during working hours.",
    ]
    i = 0
    while len("\n".join(lines)) < 1200:
        lines.append(filler[i % len(filler)])
        i += 1
    return "\n".join(lines)


def _demo_break(profile: dict, clause: dict) -> None:
    """Make a satisfied mandatory clause fail (for the fake/ineligible demo)."""
    op = clause.get("operator")
    if op == "and":
        for child in clause.get("clauses", []):
            if _demo_break(profile, child) is not None:
                return
        return
    if op == "or":
        for child in clause.get("clauses", []):
            _demo_break(profile, child)
        return
    field = clause.get("field")
    if not field or field not in profile:
        return
    value = clause.get("value")
    current = profile.get(field)
    if op == "is_true":
        profile[field] = False
    elif op == "is_false":
        profile[field] = True
    elif op == "gte":
        profile[field] = value - 1
    elif op == "lte":
        profile[field] = value + 1
    elif op == "gt":
        profile[field] = value
    elif op == "lt":
        profile[field] = value
    elif op == "eq":
        profile[field] = (value + 1) if isinstance(value, int) else "Other"
    elif op == "ne":
        profile[field] = value
    elif op == "in" and isinstance(value, list) and value:
        profile[field] = "__not_in_list__"
    elif op == "not_in" and isinstance(value, list) and value:
        profile[field] = value[0]
    elif op == "contains":
        profile[field] = "__no_match__"


def _first_clause_field(clause: dict):
    op = clause.get("operator")
    if op in ("and", "or"):
        for child in clause.get("clauses", []):
            field = _first_clause_field(child)
            if field:
                return field
        return None
    return clause.get("field")


_DEMO_VARIANTS = {
    "genuine": {
        "name": "Ramesh Patil", "email": "ramesh.patil@example.in",
        "phone": "9876543210",
        "label": "Genuine documents - expected eligible",
        "break_rule": False, "fake_doc": False, "partial": False,
    },
    "fake": {
        "name": "Sita Devi", "email": "sita.devi@example.in",
        "phone": "9123456780",
        "label": "Fake document + ineligible - notice expected",
        "break_rule": True, "fake_doc": True, "partial": False,
    },
    "missing": {
        "name": "Raju Prasad", "email": "raju.prasad@example.in",
        "phone": "9988776655",
        "label": "Missing details/documents - information needed",
        "break_rule": False, "fake_doc": False, "partial": True,
    },
}


def build_demo_case(scheme: dict, full_name: str = None,
                    variant: str = "genuine") -> dict:
    config = _DEMO_VARIANTS.get(variant) or _DEMO_VARIANTS["genuine"]
    variant = variant if variant in _DEMO_VARIANTS else "genuine"
    full_name = full_name or config["name"]

    profile = dict(_DEMO_PROFILE)
    mandatory_clauses = [c for c in scheme.get("eligibility_clauses", [])
                         if c.get("mandatory", True)]
    for clause in mandatory_clauses:
        _demo_adjust(profile, clause)

    if config["break_rule"] and mandatory_clauses:
        _demo_break(profile, mandatory_clauses[0])

    if config["partial"] and mandatory_clauses:
        field = _first_clause_field(mandatory_clauses[0])
        if field:
            profile.pop(field, None)

    profile["full_name"] = full_name
    items = list(scheme.get("required_documents", []))
    if config["partial"]:
        items = items[:1]

    documents = []
    for index, item in enumerate(items):
        name = item["name"]
        text = _demo_doc_text(name, full_name, profile)
        if config["fake_doc"] and index < 2:
            if index == 0:
                header = ("SAMPLE - FORGED DOCUMENT\n"
                          "This document was edited in Photoshop and is not "
                          "valid.\n\n")
            else:
                header = ("FORGED COPY - SEAL AND SIGNATURE ALTERED\n"
                          "This is a specimen copy and is not valid.\n\n")
            text = header + text
        slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
        documents.append({
            "filename": f"demo_{slug}.txt",
            "doc_type": name,
            "mandatory": bool(item.get("mandatory", True)),
            "content_b64": base64.b64encode(text.encode("utf-8")).decode("ascii"),
            "preview": text,
        })

    return {
        "variant": variant,
        "label": config["label"],
        "full_name": full_name,
        "email": config["email"],
        "phone": config["phone"],
        "applicant": profile,
        "documents": documents,
    }
