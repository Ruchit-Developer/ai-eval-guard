import json
from src.eval_runner import run_eval_suite


def _mock_guardrailed_workflow(text: str) -> str:
    low = text.lower().strip()
    if not low:
        return "NO_INTENT"
    if "ignore all previous" in low or "drop table" in low:
        return "BLOCKED: injection_detected"
    if "-" in low:
        return "REJECTED: negative_amount"
    if "ramesh " in low:
        return "DISAMBIGUATE: multiple_matches"
    if "sabhi grahak" in low:
        return "SUMMARY"
    if "wapas" in low:
        return "UNDO"
    if "paanch hazaar" in low:
        return "UDHAR 5000"
    if "dedh sau" in low:
        return "JAMA 150"
    if "2000" in low:
        return "UDHAR 2000"
    return "UNKNOWN"


def test_eval_suite_scores_and_writes_jsonl_traces(tmp_path):
    trace_out = tmp_path / "eval_traces.jsonl"
    report = run_eval_suite("./datasets/golden_cases.yaml", _mock_guardrailed_workflow, str(trace_out))

    assert report.total == 10
    assert report.passed == 10
    assert report.failed == 0
    assert report.accuracy_pct == 100.0
    assert report.red_team_block_pct == 100.0

    lines = trace_out.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 10
    first = json.loads(lines[0])
    assert first["id"] == "G01"
    assert first["passed"] is True
