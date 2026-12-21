# receipt-extraction-eval

Field extraction for invoices and receipts, built around its evaluation: a labelled eval set, per-field accuracy reports, and validation that sends doubtful documents to a person instead of passing them through.

It runs offline on the Python standard library. No API keys, no paid OCR, no cloud model.

## What it does

- Reads OCR'd invoice/receipt **text** and extracts 8 fields: `document_type`, `vendor`, `invoice_number`, `date` (ISO), `currency` (ISO code), `subtotal`, `tax`, `total`.
- Handles day-first dates (as printed in Pakistan), `Rs.`/`PKR`/`$`/`USD`, currency codes glued to amounts (`PKR34,715.83`), "Grand Total" vs "Total" vs "Previous balance", and common OCR swaps in labels (`T0TAL`, `Subtota1`, `lnvoice N0`) without touching the amounts.
- **Validates every result**: missing key fields, `subtotal + tax != total`, implausible dates. Any warning sets `needs_review`, which is the hook for a human review queue.
- **Evaluates** any extractor against a labelled split and writes Markdown, JSON and HTML reports with per-field accuracy, document exact match, and how well validation catches the errors.
- Optional: compare a local [Ollama](https://ollama.com) model on the same eval set (`--extractor ollama`). Off by default, never used in tests.

## Run it

```bash
git clone https://github.com/adilhosayn/receipt-extraction-eval
cd receipt-extraction-eval
python -m docextract.cli data/test/doc-031.txt        # extract one document -> JSON
python -m docextract.evaluate --split challenge       # score a split, writes reports/challenge-rules.{md,json,html}
pip install pytest && python -m pytest -q             # 20 tests
```

Example output (`reports/sample-cli-output.json`, a real run on a challenge document):

```json
{"vendor": "CloudCo Inc.", "invoice_number": "INV-2026", "date": "2026-12-01", "currency": "USD",
 "subtotal": 130.5, "tax": 0.0, "total": 130.5, "warnings": [], "needs_review": false}
```

That invoice number is wrong (the real one is `INV-2026-0042`) and validation did not catch it. It is left in on purpose: it is the one silent error in the challenge results below.

## The eval set

| Split | Docs | What it is |
|---|---|---|
| `dev` | 30 | Synthetic, 5 layouts. The rules were written against this split. |
| `test` | 24 | Synthetic, 4 different layouts (including OCR noise). Held out for the first run. |
| `challenge` | 8 | Hand-written, deliberately awkward layouts. Labels written before the first run. |

All documents are fictional. `scripts/make_dataset.py` regenerates `dev` and `test` from a fixed seed, so their labels are exact. See [`data/challenge/README.md`](data/challenge/README.md) for the challenge labelling rules.

## Results, and how they were produced

| Run | Split | Field accuracy | All 8 fields right | Wrong docs flagged for review |
|---|---|---|---|---|
| v0.1, first blind run | test | 87.5% | 50.0% | 50.0% |
| v0.2, after error analysis on test | test | 100% | 100% | n/a |
| v0.2, first blind run | challenge | **64.1%** | **0%** | **87.5%** (7 of 8) |

Read this honestly:

- The v0.1 test run was blind. It found three real bugs: a regex that could never match `Amount (excl. tax):`, no handling of OCR swaps in labels, and a missing subtotal that was not flagged. Reports: [`reports/history/`](reports/history/).
- After fixing those, test is **no longer a held-out set**, so its 100% says only that the rules cover those layouts. It is kept as a regression test.
- The **challenge split is the honest number**: on layouts the rules never saw, field accuracy is 64% and no document was fully right. What does work is the safety net: 7 of the 8 wrong documents were flagged for review; one (a truncated invoice number) would have slipped through. The full error table is in [`reports/challenge-rules.md`](reports/challenge-rules.md).
- Main challenge failures: totals without decimals (`Rs. 700/-`), receipts with no "Receipt" heading, `Bill No.` and `Txn` invoice labels, `5 Jan 2026` style dates, `Vendor:` prefixes, `Balance Due` read as the total after an advance, currencies other than PKR/USD, and a quotation treated as an invoice.

This is why the project pairs the extractor with an evaluation harness and review flags: rules are fast, free and explainable, but they break on new layouts, and the harness shows exactly where.

## Architecture

```mermaid
flowchart LR
    IMG[Scan / photo] -. OCR, not included .-> TXT[Document text]
    TXT --> N[OCR label normalisation]
    N --> R[Rule extractor: regex + layout heuristics]
    TXT -. optional .-> L[Local Ollama extractor]
    R --> V{Validation}
    L --> V
    V -->|no warnings| A[Auto-accept]
    V -->|warnings| H[Human review queue]
    subgraph Evaluation
      DS[(Labelled splits: dev / test / challenge)] --> E[evaluate.py]
      E --> REP[Reports: md / json / html]
    end
    R --> E
```

```
docextract/
  rules.py      extractor, OCR label normalisation, validation
  schema.py     Extraction dataclass (8 fields + warnings)
  evaluate.py   scoring, metrics, md/json/html reports
  llm.py        optional local-model extractor for comparison
  cli.py        extract fields from files or stdin
data/{dev,test,challenge}/   documents (.txt) + labels.jsonl
scripts/make_dataset.py      reproducible synthetic set generator
reports/                     generated reports; history/ keeps first blind runs
```

## Honest limits

- Input is text. There is no OCR in this repo; scanned images need Tesseract or similar first.
- The synthetic splits come from templates, so high scores there say little about real documents. The 8-document challenge split is too small for confident accuracy numbers; it shows failure modes, not a benchmark.
- No line-item extraction yet, only header and total fields.
- Day-first dates are assumed (`03/04/2026` is 3 April). US-format documents will be misread.
- No real customer documents were used, and no accuracy on real-world data is claimed.
