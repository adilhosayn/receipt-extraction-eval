# Challenge split

Eight hand-written documents with layouts the rules never saw: rupee totals without
decimals ("Rs. 700/-"), a discount line, an AED invoice, tax-inclusive receipts,
"Balance Due" after an advance, a quotation that is not an invoice, a billing-period
date range, and OCR noise. Labelling conventions:

- `currency` is the currency the document is in; when none is printed on a Pakistani
  shop slip the label is PKR (the extractor is expected to say it does not know).
- `total` is the invoice total, not the balance after advances.
- `date` is the issue date, not a billing period or validity date.
- A quotation is labelled `document_type: quotation` with `date: null` (no issue date).
- `null` means the field is not on the document.

These labels were written before the extractor was run on this split.
