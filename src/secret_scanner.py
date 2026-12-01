import re
from dataclasses import dataclass
from pathlib import Path

SKIP_DIRS = {".venv", ".git", "__pycache__", ".pytest_cache", "node_modules"}
SCAN_EXTENSIONS = {".py", ".md", ".yml", ".yaml", ".json", ".txt", ".example"}

RULES: dict[str, re.Pattern[str]] = {
    "API_KEY_TOKEN": re.compile(r"\b(?:sk_|AIza|ghp_|xoxb-)[A-Za-z0-9_-]{8,}"),
    "LOCAL_USER_PATH": re.compile(r"[A-Za-z]:\\+Users\\+[^\\\s\"']+"),
    "HARDCODED_KEY_ASSIGN": re.compile(
        r"\b(?:SARVAM_API_KEY|OPENAI_API_KEY|GEMINI_API_KEY)\s*=\s*['\"]?(?!your_)[A-Za-z0-9_-]{12,}"
    ),
}


@dataclass(frozen=True)
class ScanFinding:
    file_path: str
    line_number: int
    rule: str
    masked_preview: str


def _mask_match(line: str, match: re.Match[str]) -> str:
    token = match.group(0)
    masked = token[:4] + "***" if len(token) > 4 else "***"
    return line.strip().replace(token, masked)[:80]


def scan_directory(root_dir: str) -> list[ScanFinding]:
    """Scan a project directory for leaked secrets, local paths, and missing .gitignore rules."""
    root = Path(root_dir)
    findings: list[ScanFinding] = []

    gitignore = root / ".gitignore"
    if not gitignore.is_file() or ".env" not in gitignore.read_text(encoding="utf-8", errors="ignore"):
        findings.append(ScanFinding(".gitignore", 0, "MISSING_ENV_GITIGNORE", ".env not excluded in .gitignore"))

    for path in root.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts) or not path.is_file():
            continue
        if path.suffix not in SCAN_EXTENSIONS and path.name != ".env.example":
            continue
        rel = path.relative_to(root).as_posix()
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        for idx, line in enumerate(lines, start=1):
            for rule_name, pattern in RULES.items():
                match = pattern.search(line)
                if match:
                    findings.append(ScanFinding(rel, idx, rule_name, _mask_match(line, match)))

    return findings
