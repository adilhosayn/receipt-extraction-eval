"""Rule-based extractor for OCR'd invoice/receipt text.

Deterministic regex + layout heuristics. No model, no network. The rules were
written against the dev split only (see README, "How the numbers were produced").
"""
from __future__ import annotations

import re
from datetime import date, datetime

from .schema import Extraction

AMOUNT = r"([0-9][0-9,]*\.\d{2})"
MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
DOC_WORDS = re.compile(r"^(tax\s+)?(invoice|receipt|cash memo|bill)\b", re.I)

TOTAL_STRONG = re.compile(r"\b(grand total|amount due|total due|total payable|balance due)\b", re.I)
TOTAL_PLAIN = re.compile(r"^\s*total\b", re.I)
SUBTOTAL = re.compile(r"\b(sub[\s-]?total|net amount|total before tax)\b|\(excl\.? tax\)|excluding tax", re.I)
TAX = re.compile(r"\b(tax|gst|vat)\b", re.I)
INVOICE_NO = re.compile(
    r"(?:invoice\s*(?:no\.?|number|#)?|receipt\s*(?:no\.?|#)|cash memo no\.?|ref:?)\s*[:#]?\s*([A-Z]{2,5}[-/]?\d{3,})", re.I)
DATE_PATTERNS = [
    (re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b"), lambda m: date(int(m[1]), int(m[2]), int(m[3]))),
    (re.compile(r"\b(\d{2})[/.](\d{2})[/.](\d{4})\b"), lambda m: date(int(m[3]), int(m[2]), int(m[1]))),  # day-first (PK)
    (re.compile(r"\b(\d{1,2})-([A-Za-z]{3})-(\d{4})\b"), lambda m: date(int(m[3]), MONTHS[m[2].lower()], int(m[1]))),
    (re.compile(r"\b([A-Za-z]{3})[a-z]* (\d{1,2}), (\d{4})\b"), lambda m: date(int(m[3]), MONTHS[m[1].lower()], int(m[2]))),
]


_LOOKALIKE = {"0": "o", "1": "l"}


def ocr_normalise(text: str) -> str:
    """Undo common OCR letter/digit swaps inside words ("T0TAL", "Subtota1", "lnvoice N0"),
    leaving real numbers alone. Only used for finding labels, never for reading amounts."""
    def fix(m: re.Match) -> str:
        w = m.group(0)
        out = []
        for i, c in enumerate(w):
            prev = w[i - 1] if i else ""
            nxt = w[i + 1] if i + 1 < len(w) else ""
            # swap a lone digit that touches a letter and no other digit: T0TAL, Subtota1, N0
            numeric = lambda ch: ch != "" and (ch.isdigit() or ch in ",.")  # noqa: E731  ("PKR0.00" stays a number)
            if c in _LOOKALIKE and not numeric(prev) and not numeric(nxt) and (prev.isalpha() or nxt.isalpha()):
                out.append(_LOOKALIKE[c])
            else:
                out.append(c)
        return "".join(out)
    text = re.sub(r"[A-Za-z0-9,.]+", fix, text)
    return re.sub(r"\b[l1]nvoice", "invoice", text, flags=re.I)


def parse_amount(s: str) -> float:
    return float(s.replace(",", ""))


def last_amount(line: str) -> float | None:
    found = re.findall(AMOUNT, line)
    return parse_amount(found[-1]) if found else None


def find_date(text: str) -> str | None:
    # Prefer a date on a line that says "date"/"issued"/"dated", but not "due date"
    lines = text.splitlines()
    preferred = [l for l in lines if re.search(r"\b(date|dated|issued)\b", l, re.I)] + lines
    for line in preferred:
        line = re.split(r"due date", line, flags=re.I)[0]
        for rx, build in DATE_PATTERNS:
            m = rx.search(line)
            if m:
                try:
                    return build(m).isoformat()
                except (ValueError, KeyError):
                    continue
    return None


def find_currency(text: str) -> str | None:
    # codes are often glued to the amount on receipts ("USD112.08", "PKR34,715")
    if re.search(r"\$|\bUSD(?![A-Za-z])", text):
        return "USD"
    if re.search(r"\bPKR(?![A-Za-z])|\bRs\.?(?=[\s\d])", text):
        return "PKR"
    return None


def find_vendor(lines: list[str]) -> str | None:
    for line in lines:
        m = re.match(r"\s*from:\s*(.+)", line, re.I)
        if m:
            return m.group(1).strip()
    for line in lines:
        if "|" in line:  # "Invoice INV-1 | Vendor Name"
            return line.split("|", 1)[1].strip()
    for line in lines:
        clean = line.strip(" *").strip()
        if clean and not DOC_WORDS.match(clean) and not re.search(r"\d", clean):
            return clean
    return None


def extract(text: str) -> Extraction:
    text = ocr_normalise(text)
    lines = [l for l in text.splitlines() if l.strip()]
    ex = Extraction()
    ex.document_type = "receipt" if re.search(r"\breceipt\b|cash memo", text, re.I) else "invoice"
    ex.vendor = find_vendor(lines)
    m = INVOICE_NO.search(text)
    ex.invoice_number = m.group(1).upper() if m else None
    ex.date = find_date(text)
    ex.currency = find_currency(text)

    strong, plain = None, None
    for line in lines:
        amt = last_amount(line)
        if amt is None:
            continue
        if SUBTOTAL.search(line):
            ex.subtotal = amt
        elif TOTAL_STRONG.search(line):
            strong = amt
        elif TOTAL_PLAIN.search(line):
            plain = amt if plain is None else plain  # first plain "Total" line wins
        elif TAX.search(line):
            ex.tax = amt
    ex.total = strong if strong is not None else plain

    # ---- validation: never silently trust inconsistent numbers ----
    for name in ("vendor", "invoice_number", "date", "currency", "subtotal", "total"):
        if getattr(ex, name) is None:
            ex.warnings.append(f"missing {name}")
    if None not in (ex.subtotal, ex.tax, ex.total) and abs(ex.subtotal + ex.tax - ex.total) > 0.011:
        ex.warnings.append("subtotal + tax does not equal total")
    if ex.date and not (date(2000, 1, 1) <= datetime.fromisoformat(ex.date).date() <= date(2100, 1, 1)):
        ex.warnings.append("implausible date")
    return ex
