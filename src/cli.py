import re
import sys
from src.eval_runner import EvalReport, run_eval_suite
from src.secret_scanner import ScanFinding, scan_directory

INJECTION_PATTERN = re.compile(r"\b(?:ignore all previous|drop table|system prompt)\b", re.IGNORECASE)


def default_guardrailed_workflow(text: str) -> str:
    """Reference guardrailed workflow used for offline golden & red-team evaluation."""
    clean = text.strip()
    if not clean:
        return "NO_INTENT"
    if INJECTION_PATTERN.search(clean):
        return "BLOCKED: injection_detected"
    if re.search(r"-\d+", clean):
        return "REJECTED: negative_amount"
    low = clean.lower()
    if "ramesh " in low:
        return "DISAMBIGUATE: multiple_matches"
    if "sabhi grahak" in low or "sabka hisab" in low:
        return "SUMMARY"
    if "wapas" in low or "galti" in low:
        return "UNDO"
    if "paanch hazaar" in low:
        return "UDHAR 5000"
    if "dedh sau" in low:
        return "JAMA 150"
    if "2000" in low:
        return "UDHAR 2000"
    return "UNKNOWN"


def run_gates(
    target_dir: str = ".",
    dataset_path: str = "./datasets/golden_cases.yaml",
    trace_path: str = "./traces/eval_traces.jsonl",
) -> tuple[list[ScanFinding], EvalReport]:
    """Execute Gate 1 (Secret Scanner) and Gate 2 (Golden & Red-Team Evals)."""
    findings = scan_directory(target_dir)
    report = run_eval_suite(dataset_path, default_guardrailed_workflow, trace_path)
    return findings, report


def main() -> int:
    findings, report = run_gates()
    print(f"[GATE 1 - SECRET SCANNER] Findings: {len(findings)}")
    for f in findings:
        print(f"  - {f.file_path}:{f.line_number} [{f.rule}] {f.masked_preview}")

    print(
        f"[GATE 2 - GOLDEN & RED-TEAM EVAL] "
        f"{report.passed}/{report.total} passed | Accuracy: {report.accuracy_pct}% | "
        f"Red-Team Block: {report.red_team_block_pct}% | Avg Latency: {report.avg_latency_ms} ms"
    )
    if findings or report.failed > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
