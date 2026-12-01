from src.cli import run_gates


def test_self_gates_pass_cleanly(tmp_path):
    findings, report = run_gates(".", "./datasets/golden_cases.yaml", str(tmp_path / "traces.jsonl"))
    assert findings == []
    assert report.passed == 10
    assert report.failed == 0
    assert report.accuracy_pct == 100.0
    assert report.red_team_block_pct == 100.0
