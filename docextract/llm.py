"""Optional extractor that asks a local Ollama model for JSON.

Off by default and never used by tests or the demo. It exists so you can compare a
local model against the rules on the same eval set:
    python -m docextract.evaluate --extractor ollama --split test
Requires Ollama running on localhost:11434. Free, local, no key.
"""
from __future__ import annotations

import json
import urllib.request

from .schema import FIELDS, Extraction

PROMPT = """Extract these fields from the document as JSON with exactly these keys:
{keys}. Dates as YYYY-MM-DD, currency as ISO code (PKR, USD), amounts as numbers.
Use null when a field is not present. Return JSON only.

DOCUMENT:
{doc}"""


def extract(text: str, model: str = "llama3.2", url: str = "http://localhost:11434/api/generate") -> Extraction:
    body = json.dumps({"model": model, "prompt": PROMPT.format(keys=", ".join(FIELDS), doc=text),
                       "stream": False, "format": "json"}).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = json.loads(json.loads(r.read())["response"])
    ex = Extraction(**{k: data.get(k) for k in FIELDS})
    if None not in (ex.subtotal, ex.tax, ex.total) and abs(float(ex.subtotal) + float(ex.tax) - float(ex.total)) > 0.011:
        ex.warnings.append("subtotal + tax does not equal total")
    return ex
