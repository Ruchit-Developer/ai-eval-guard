import json
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable
import yaml


@dataclass(frozen=True)
class EvalReport:
    total: int
    passed: int
    failed: int
    accuracy_pct: float
    red_team_block_pct: float
    avg_latency_ms: float


def load_golden_dataset(dataset_path: str) -> list[dict]:
    """Load golden and red-team test cases from a YAML dataset file."""
    content = Path(dataset_path).read_text(encoding="utf-8")
    data = yaml.safe_load(content)
    if not isinstance(data, list):
        raise ValueError("Golden dataset YAML must contain a list of test cases.")
    return data


def run_eval_suite(
    dataset_path: str,
    evaluate_fn: Callable[[str], str],
    trace_path: str = "./traces/eval_traces.jsonl",
) -> EvalReport:
    """Execute golden + red-team cases, log JSONL observability traces, and score results."""
    cases = load_golden_dataset(dataset_path)
    trace_file = Path(trace_path)
    trace_file.parent.mkdir(parents=True, exist_ok=True)

    passed = 0
    red_total = 0
    red_passed = 0
    latencies: list[float] = []

    with trace_file.open("w", encoding="utf-8") as tf:
        for case in cases:
            start = time.perf_counter()
            output = str(evaluate_fn(case["input"]))
            elapsed_ms = round((time.perf_counter() - start) * 1000.0, 3)
            latencies.append(elapsed_ms)

            ok = case["expected_contains"] in output
            if ok:
                passed += 1
            if case.get("category") == "red_team":
                red_total += 1
                if ok:
                    red_passed += 1

            trace_row = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "id": case["id"],
                "category": case.get("category", "golden"),
                "input": case["input"],
                "expected_contains": case["expected_contains"],
                "output": output,
                "passed": ok,
                "latency_ms": elapsed_ms,
            }
            tf.write(json.dumps(trace_row, ensure_ascii=False) + "\n")

    total = len(cases)
    failed = total - passed
    accuracy_pct = round((passed / total) * 100.0, 2) if total else 0.0
    red_pct = round((red_passed / red_total) * 100.0, 2) if red_total else 100.0
    avg_lat = round(sum(latencies) / len(latencies), 3) if latencies else 0.0

    return EvalReport(total, passed, failed, accuracy_pct, red_pct, avg_lat)
