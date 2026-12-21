import pytest

from docextract.rules import extract, find_currency, find_date, ocr_normalise


def test_full_invoice():
    ex = extract("""Blue Pine Traders
TAX INVOICE
Invoice No: INV-1234
Date: 2025-03-09
Subtotal: Rs. 1,000.00
Sales Tax (17%): Rs. 170.00
Total: Rs. 1,170.00""")
    assert (ex.vendor, ex.invoice_number, ex.date, ex.currency) == ("Blue Pine Traders", "INV-1234", "2025-03-09", "PKR")
    assert (ex.subtotal, ex.tax, ex.total) == (1000.0, 170.0, 1170.0)
    assert not ex.needs_review


@pytest.mark.parametrize("text,iso", [
    ("Date: 09/03/2025", "2025-03-09"),        # day-first, as printed in Pakistan
    ("Invoice Date 20-Jan-2025", "2025-01-20"),
    ("Dated Mar 7, 2026", "2026-03-07"),
    ("Issued: 01.12.2025", "2025-12-01"),
    ("Date of issue: 05/06/2026   Due date: 05/07/2026", "2026-06-05"),
])
def test_dates(text, iso):
    assert find_date(text) == iso


@pytest.mark.parametrize("text,code", [("Total $12.00", "USD"), ("Grand Total USD112.08", "USD"),
                                       ("Total Rs. 700", "PKR"), ("PKR34,715.83", "PKR"), ("Total 450.00", None)])
def test_currency(text, code):
    assert find_currency(text) == code


def test_grand_total_beats_plain_total_and_previous_balance_ignored():
    ex = extract("Shop\nReceipt #AB-1001\nDate: 2025-01-01\nSubtotal 100.00\nTax 10.00\nTotal 110.00\nPrevious balance 900.00")
    assert ex.total == 110.0


def test_inconsistent_arithmetic_is_flagged_not_trusted():
    ex = extract("Shop\nInvoice No: INV-1001\nDate: 2025-01-01\nSubtotal Rs. 100.00\nTax Rs. 10.00\nTotal Rs. 150.00")
    assert ex.needs_review and "subtotal + tax does not equal total" in ex.warnings


def test_missing_fields_are_flagged():
    assert "missing total" in extract("Just some text").warnings


def test_ocr_normalise_fixes_labels_but_not_amounts():
    assert ocr_normalise("T0TAL: Rs. 1,000.00") == "ToTAL: Rs. 1,000.00"
    assert ocr_normalise("Subtota1: 26,043.05") == "Subtotal: 26,043.05"
    assert ocr_normalise("lnvoice N0: BILL41383") == "invoice No: BILL41383"
    assert ocr_normalise("Tax PKR0.00") == "Tax PKR0.00"
    assert ocr_normalise("USD18,770.11") == "USD18,770.11"


def test_ocr_noisy_receipt():
    ex = extract("Ravi Electronics\nlnvoice N0: BILL41383\nDate: 2025-08-09\nSubtota1: 26,043.05\nTax: 1,302.15\nT0TAL: Rs. 27,345.20")
    assert (ex.invoice_number, ex.subtotal, ex.total) == ("BILL41383", 26043.05, 27345.2)
