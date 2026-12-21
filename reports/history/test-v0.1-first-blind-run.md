# Extraction report: `test` split

Documents: 24  
Micro field accuracy: 87.5%  
Document exact match (all 8 fields right): 50.0%  
Flagged for human review: 6  
Wrong documents caught by validation: 50.0%  
Auto-accepted documents that were fully correct: 66.7%

| Field | Accuracy |
|---|---|
| document_type | 100.0% |
| vendor | 100.0% |
| invoice_number | 75.0% |
| date | 100.0% |
| currency | 100.0% |
| subtotal | 50.0% |
| tax | 100.0% |
| total | 75.0% |

## Errors

| Doc | Template | Field | Expected | Predicted | Flagged |
|---|---|---|---|---|---|
| doc-031 | 5 | subtotal | 573.56 | None | no |
| doc-032 | 5 | subtotal | 83.0 | None | no |
| doc-033 | 5 | subtotal | 98657.2 | None | no |
| doc-034 | 5 | subtotal | 4012.81 | None | no |
| doc-035 | 5 | subtotal | 366.85 | None | no |
| doc-036 | 5 | subtotal | 20757.14 | None | no |
| doc-049 | 8 | invoice_number | RCPT57034 | None | yes |
| doc-049 | 8 | subtotal | 75289.89 | None | yes |
| doc-049 | 8 | total | 88089.17 | None | yes |
| doc-050 | 8 | invoice_number | BILL41383 | None | yes |
| doc-050 | 8 | subtotal | 26043.05 | None | yes |
| doc-050 | 8 | total | 27345.2 | None | yes |
| doc-051 | 8 | invoice_number | BILL/75179 | None | yes |
| doc-051 | 8 | subtotal | 6021.1 | None | yes |
| doc-051 | 8 | total | 6322.16 | None | yes |
| doc-052 | 8 | invoice_number | INV93221 | None | yes |
| doc-052 | 8 | subtotal | 7361.25 | None | yes |
| doc-052 | 8 | total | 7361.25 | None | yes |
| doc-053 | 8 | invoice_number | SI/28780 | None | yes |
| doc-053 | 8 | subtotal | 383.86 | None | yes |
| doc-053 | 8 | total | 445.28 | None | yes |
| doc-054 | 8 | invoice_number | RCPT-70937 | None | yes |
| doc-054 | 8 | subtotal | 18326.66 | None | yes |
| doc-054 | 8 | total | 21442.19 | None | yes |
