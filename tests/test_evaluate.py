from docextract import evaluate
from docextract.schema import Extraction


def test_normalise():
    assert evaluate.normalise("vendor", "  Blue  PINE ") == "blue pine"
    assert evaluate.normalise("total", "1170") == 1170.0
    assert evaluate.normalise("total", None) is None


def test_summary_metrics_on_a_fake_extractor():
    # An extractor that always returns nothing: every doc wrong, every doc flagged
    def empty(_text):
        e = Extraction()
        e.warnings.append("missing total")
        return e
    results, s = evaluate.run("dev", empty)
    assert s["documents"] == len(results) == 30
    assert s["document_exact_match"] == 0
    assert s["errors_caught_by_validation"] == 1.0


def test_regression_dev_and_test_stay_at_current_level():
    # Guards the rule set against regressions on the templated splits.
    for split in ("dev", "test"):
        _, s = evaluate.run(split)
        assert s["micro_field_accuracy"] >= 0.99, split


def test_challenge_split_runs_and_flags_most_errors():
    # The challenge split is hard on purpose; the point is that wrong outputs get flagged.
    _, s = evaluate.run("challenge")
    assert s["documents"] == 8
    assert s["errors_caught_by_validation"] >= 0.8
