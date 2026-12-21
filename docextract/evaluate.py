"""Score an extractor against a labelled split and write reports.

python -m docextract.evaluate --split dev
python -m docextract.evaluate --split test
"""
from __future__ import annotations

import argparse
import html
import json
from dataclasses import dataclass
from pathlib import Path

from . import rules
from .schema import FIELDS

ROOT = Path(__file__).resolve().parent.parent
TEXT_FIELDS = {"vendor", "invoice_number", "document_type", "currency", "date"}


def normalise(field: str, value):
    if value is None:
        return None
    if field in TEXT_FIELDS:
        return " ".join(str(value).lower().split())
    try:
        return round(float(value), 2)
    except (TypeError, ValueError):
        return None


@dataclass
class DocResult:
    id: str
    template: int
    correct: dict
    predicted: dict
    expected: dict
    needs_review: bool


def load_split(split: str) -> list[tuple[dict, str]]:
    folder = ROOT / "data" / split
    labels = [json.loads(l) for l in (folder / "labels.jsonl").read_text().splitlines() if l.strip()]
    return [(lab, (folder / f"{lab['id']}.txt").read_text(encoding="utf-8")) for lab in labels]


def run(split: str, extractor=rules.extract) -> tuple[list[DocResult], dict]:
    results = []
    for label, text in load_split(split):
        ex = extractor(text)
        pred = ex.to_dict()
        correct = {f: normalise(f, pred.get(f)) == normalise(f, label[f]) for f in FIELDS}
        results.append(DocResult(label["id"], label["template"], correct,
                                 {f: pred.get(f) for f in FIELDS}, {f: label[f] for f in FIELDS}, ex.needs_review))
    return results, summarise(results)


def summarise(results: list[DocResult]) -> dict:
    n = len(results)
    per_field = {f: sum(r.correct[f] for r in results) / n for f in FIELDS}
    all_ok = [r for r in results if all(r.correct.values())]
    wrong = [r for r in results if not all(r.correct.values())]
    flagged = [r for r in results if r.needs_review]
    return {
        "documents": n,
        "field_accuracy": per_field,
        "micro_field_accuracy": sum(sum(r.correct.values()) for r in results) / (n * len(FIELDS)),
        "document_exact_match": len(all_ok) / n,
        "flagged_for_review": len(flagged),
        # of the documents with at least one wrong field, how many did validation flag?
        "errors_caught_by_validation": (sum(r.needs_review for r in wrong) / len(wrong)) if wrong else None,
        # of the documents that passed validation, how many were fully correct?
        "precision_of_auto_accept": (sum(all(r.correct.values()) for r in results if not r.needs_review)
                                     / max(1, sum(not r.needs_review for r in results))),
    }


def pct(x) -> str:
    return "n/a" if x is None else f"{x*100:.1f}%"


def to_markdown(split: str, summary: dict, results: list[DocResult]) -> str:
    out = [f"# Extraction report: `{split}` split", "",
           f"Documents: {summary['documents']}  ", f"Micro field accuracy: {pct(summary['micro_field_accuracy'])}  ",
           f"Document exact match (all 8 fields right): {pct(summary['document_exact_match'])}  ",
           f"Flagged for human review: {summary['flagged_for_review']}  ",
           f"Wrong documents caught by validation: {pct(summary['errors_caught_by_validation'])}  ",
           f"Auto-accepted documents that were fully correct: {pct(summary['precision_of_auto_accept'])}", "",
           "| Field | Accuracy |", "|---|---|"]
    out += [f"| {f} | {pct(a)} |" for f, a in summary["field_accuracy"].items()]
    out += ["", "## Errors", "", "| Doc | Template | Field | Expected | Predicted | Flagged |", "|---|---|---|---|---|---|"]
    for r in results:
        for f, ok in r.correct.items():
            if not ok:
                out.append(f"| {r.id} | {r.template} | {f} | {r.expected[f]} | {r.predicted[f]} | {'yes' if r.needs_review else 'no'} |")
    return "\n".join(out) + "\n"


def to_html(split: str, summary: dict) -> str:
    bars = "".join(
        f"<tr><td>{f}</td><td><div style='background:#2a6;height:14px;width:{a*300:.0f}px'></div></td><td>{pct(a)}</td></tr>"
        for f, a in summary["field_accuracy"].items())
    return (f"<!doctype html><meta charset=utf-8><title>{html.escape(split)} report</title>"
            f"<body style='font-family:sans-serif'><h1>Field accuracy, {html.escape(split)} split "
            f"({summary['documents']} docs)</h1><table>{bars}</table>"
            f"<p>Document exact match: {pct(summary['document_exact_match'])}. "
            f"Flagged for review: {summary['flagged_for_review']}.</p></body>")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="dev", choices=["dev", "test", "challenge"])
    ap.add_argument("--extractor", default="rules", choices=["rules", "ollama"])
    ap.add_argument("--out", default=str(ROOT / "reports"))
    args = ap.parse_args()
    extractor = rules.extract
    if args.extractor == "ollama":
        from . import llm
        extractor = llm.extract
    results, summary = run(args.split, extractor)
    out = Path(args.out)
    out.mkdir(exist_ok=True)
    stem = f"{args.split}-{args.extractor}"
    (out / f"{stem}.json").write_text(json.dumps(summary, indent=2))
    (out / f"{stem}.md").write_text(to_markdown(args.split, summary, results))
    (out / f"{stem}.html").write_text(to_html(args.split, summary))
    print(to_markdown(args.split, summary, results))


if __name__ == "__main__":
    main()
