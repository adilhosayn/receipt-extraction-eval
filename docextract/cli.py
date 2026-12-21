"""Extract fields from one or more text files and print JSON.

python -m docextract.cli data/test/doc-031.txt
cat receipt.txt | python -m docextract.cli -
"""
import json
import sys

from .rules import extract


def main(argv: list[str]) -> int:
    paths = argv or ["-"]
    for path in paths:
        text = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
        result = extract(text).to_dict()
        result["needs_review"] = bool(result["warnings"])
        print(json.dumps({"file": path, **result}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
