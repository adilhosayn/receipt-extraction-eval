# Extraction report: `challenge` split

Documents: 8  
Micro field accuracy: 64.1%  
Document exact match (all 8 fields right): 0.0%  
Flagged for human review: 7  
Wrong documents caught by validation: 87.5%  
Auto-accepted documents that were fully correct: 0.0%

| Field | Accuracy |
|---|---|
| document_type | 50.0% |
| vendor | 75.0% |
| invoice_number | 25.0% |
| date | 62.5% |
| currency | 25.0% |
| subtotal | 100.0% |
| tax | 100.0% |
| total | 75.0% |

## Errors

| Doc | Template | Field | Expected | Predicted | Flagged |
|---|---|---|---|---|---|
| doc-c01 | -1 | document_type | receipt | invoice | yes |
| doc-c01 | -1 | invoice_number | 4471 | None | yes |
| doc-c01 | -1 | date | 2026-03-12 | None | yes |
| doc-c01 | -1 | total | 700.0 | None | yes |
| doc-c02 | -1 | currency | AED | None | yes |
| doc-c03 | -1 | invoice_number | 88213 | None | yes |
| doc-c03 | -1 | currency | PKR | None | yes |
| doc-c04 | -1 | vendor | Kohistan Solar Pvt Ltd | Vendor: Kohistan Solar Pvt Ltd | yes |
| doc-c04 | -1 | invoice_number | KS-0091 | None | yes |
| doc-c04 | -1 | date | 2026-01-05 | None | yes |
| doc-c04 | -1 | currency | PKR | None | yes |
| doc-c04 | -1 | total | 197730.0 | 147730.0 | yes |
| doc-c05 | -1 | document_type | receipt | invoice | yes |
| doc-c05 | -1 | invoice_number | 1029 | None | yes |
| doc-c05 | -1 | currency | PKR | None | yes |
| doc-c06 | -1 | document_type | quotation | invoice | yes |
| doc-c06 | -1 | vendor | Metro Interiors | QUOTATION (not an invoice) | yes |
| doc-c06 | -1 | date | None | 2026-08-01 | yes |
| doc-c06 | -1 | currency | PKR | None | yes |
| doc-c07 | -1 | invoice_number | INV-2026-0042 | INV-2026 | no |
| doc-c08 | -1 | document_type | receipt | invoice | yes |
| doc-c08 | -1 | invoice_number | 55102 | None | yes |
| doc-c08 | -1 | currency | PKR | None | yes |
