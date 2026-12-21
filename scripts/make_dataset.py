"""Generate the synthetic eval set (fixed seed, so it is reproducible).

Every document is fictional and rendered from a template, so its labels are exact.
dev uses templates 0-4; test uses templates 5-8, which the extraction rules were not
tuned on. Run: python scripts/make_dataset.py
"""
from __future__ import annotations

import json
import random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "data"
VENDORS = ["Karachi Office Supplies", "Lahore Print House", "Blue Pine Traders", "Indus Hardware Co",
           "Margalla Cafe", "Northwind Stationers", "Ravi Electronics", "Saffron Kitchen",
           "Clifton Pharmacy", "Gulberg Tech Repairs", "Acme Cloud Services", "Hilltop Bakers"]
ITEMS = ["A4 paper ream", "Printer toner", "USB-C cable", "Desk lamp", "Coffee beans 1kg", "Notebook",
         "Stapler", "HDMI cable", "Chicken karahi", "Naan", "Mint lemonade", "Paracetamol 500mg",
         "Screen repair", "Keyboard", "Cloud hosting (monthly)", "Cake 2lb"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def money(x: float, sep: bool = True) -> str:
    return f"{x:,.2f}" if sep else f"{x:.2f}"


def fmt_date(d: date, style: int) -> str:
    return [d.strftime("%Y-%m-%d"), d.strftime("%d/%m/%Y"), f"{d.day:02d}-{MONTHS[d.month-1]}-{d.year}",
            f"{MONTHS[d.month-1]} {d.day}, {d.year}", d.strftime("%d.%m.%Y")][style]


def make_doc(rng: random.Random, template: int, n: int) -> tuple[str, dict]:
    vendor = rng.choice(VENDORS)
    d = date(2025, 1, 1) + timedelta(days=rng.randrange(0, 700))
    currency = rng.choice(["PKR", "PKR", "PKR", "USD"])
    lines = [(rng.choice(ITEMS), rng.randint(1, 5), round(rng.uniform(80, 9000) if currency == "PKR" else rng.uniform(2, 120), 2))
             for _ in range(rng.randint(1, 5))]
    subtotal = round(sum(q * p for _, q, p in lines), 2)
    rate = rng.choice([0, 0.05, 0.13, 0.16, 0.17, 0.18])
    tax = round(subtotal * rate, 2)
    total = round(subtotal + tax, 2)
    inv = rng.choice(["INV", "SI", "RCPT", "BILL"]) + rng.choice(["-", "/", ""]) + str(rng.randint(1000, 99999))
    sym = {"PKR": rng.choice(["Rs.", "PKR", "Rs"]), "USD": rng.choice(["$", "USD"])}[currency]
    doc_type = "receipt" if template in (1, 3, 6) else "invoice"
    items_txt = "\n".join(f"{name:<26}{q:>3} x {money(p)}  {money(q*p)}" for name, q, p in lines)

    if template == 0:
        text = f"""{vendor}
TAX INVOICE
Invoice No: {inv}
Date: {fmt_date(d, 0)}
--------------------------------
{items_txt}
--------------------------------
Subtotal: {sym} {money(subtotal)}
Sales Tax ({int(rate*100)}%): {sym} {money(tax)}
Total: {sym} {money(total)}"""
    elif template == 1:
        text = f"""*** {vendor.upper()} ***
Receipt #{inv}
{fmt_date(d, 1)}  {rng.randint(9,22):02d}:{rng.randint(0,59):02d}
{items_txt}
SUB TOTAL      {money(subtotal)}
GST            {money(tax)}
TOTAL {sym}     {money(total)}
Thank you for shopping!"""
    elif template == 2:
        text = f"""INVOICE
From: {vendor}
Bill To: Demo Customer, Islamabad
Invoice Number {inv}    Invoice Date {fmt_date(d, 2)}
Description / Qty / Rate / Amount
{items_txt}
Net amount: {money(subtotal)} {currency}
Tax: {money(tax)} {currency}
Amount Due: {money(total)} {currency}"""
    elif template == 3:
        text = f"""{vendor}
Cash Memo No. {inv}
Dated {fmt_date(d, 3)}
{items_txt}
Total before tax {sym}{money(subtotal)}
Tax {sym}{money(tax)}
Grand Total {sym}{money(total)}
Paid: CASH"""
    elif template == 4:
        text = f"""Invoice {inv} | {vendor}
Issued: {fmt_date(d, 4)}
{items_txt}
Subtotal ............ {money(subtotal, False)}
VAT/GST ............. {money(tax, False)}
TOTAL DUE ........... {sym} {money(total, False)}"""
    # ---- held-out templates (test split) ----
    elif template == 5:
        text = f"""{vendor}
Ref: {inv}
Invoice date: {fmt_date(d, 3)}
Payment terms: 15 days
{items_txt}
Amount (excl. tax): {sym} {money(subtotal)}
Tax @ {int(rate*100)}%: {sym} {money(tax)}
Total payable: {sym} {money(total)}"""
    elif template == 6:
        text = f"""{vendor}
STRN 32-77-{rng.randint(1000,9999)}  Tel 042-{rng.randint(1000000,9999999)}
Receipt No {inv}
Date {fmt_date(d, 2)}
{items_txt}
Items: {len(lines)}
Sub-total {money(subtotal)}
FBR POS fee 1.00
Tax {money(tax)}
Total {sym} {money(total)}
Cash {money(total + rng.choice([0, 50, 100]))}"""
    elif template == 7:
        text = f"""INVOICE #{inv}
{vendor}
Date of issue: {fmt_date(d, 1)}   Due date: {fmt_date(d + timedelta(days=30), 1)}
{items_txt}
Subtotal {sym}{money(subtotal)}
Tax {sym}{money(tax)}
Total {sym}{money(total)}
Previous balance {sym}{money(round(rng.uniform(100, 5000), 2))}"""
    else:  # template 8: OCR-ish noise
        noisy = items_txt.replace("0", "O", 1)
        text = f"""{vendor}
lnvoice N0: {inv}
Date: {fmt_date(d, 0)}
{noisy}
Subtota1: {money(subtotal)}
Tax: {money(tax)}
T0TAL: {sym} {money(total)}"""

    if template == 6:
        # The POS fee is printed but this template's total excludes it, like some real POS slips; label is printed total
        pass
    label = {"id": f"doc-{n:03d}", "template": template, "document_type": doc_type, "vendor": vendor,
             "invoice_number": inv, "date": d.isoformat(), "currency": currency,
             "subtotal": subtotal, "tax": tax, "total": total}
    return text, label


def main() -> None:
    rng = random.Random(619)
    n = 0
    for split, templates, per in (("dev", range(0, 5), 6), ("test", range(5, 9), 6)):
        out = ROOT / split
        out.mkdir(parents=True, exist_ok=True)
        for f in out.glob("*"):
            f.unlink()
        labels = []
        for t in templates:
            for _ in range(per):
                n += 1
                text, label = make_doc(rng, t, n)
                (out / f"{label['id']}.txt").write_text(text + "\n", encoding="utf-8")
                labels.append(label)
        (out / "labels.jsonl").write_text("".join(json.dumps(l) + "\n" for l in labels), encoding="utf-8")
        print(f"{split}: {len(labels)} documents")


if __name__ == "__main__":
    main()
