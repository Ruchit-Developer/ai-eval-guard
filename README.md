# AI Eval Guard

An open-source Python **guardrail, golden-dataset evaluation, and red-teaming suite** for AI-assisted workflows.

## Why It Exists
AI-generated code and non-deterministic AI workflows fail in production when they leak `.env` secrets, skip edge-case testing, or lack observability. **AI Eval Guard** enforces two deterministic gates before shipping:

1. **Gate 1 — Static Secret & Hygiene Scanner (`./src/secret_scanner.py`):**
   * Scans repositories for leaked API tokens (`sk_`, `AIza`, `ghp_`, `xoxb-`), hardcoded local user paths, and missing `.gitignore` protections—masking matched tokens in logs.
2. **Gate 2 — Golden Dataset & Red-Team Eval Runner (`./src/eval_runner.py`):**
   * Evaluates AI workflows against `./datasets/golden_cases.yaml` (standard support/operations intents + adversarial prompt injection, negative values, and ambiguity traps).
   * Outputs accuracy %, red-team block rate, average latency (ms), structured **JSONL observability traces** (`./traces/eval_traces.jsonl`), and includes a **`Promptfoo`**-compatible config (`./promptfooconfig.yaml`).

## Quickstart (Isolated Virtual Environment)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Run Offline Test Suite (`pytest`)
```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

### Run Both Gates via CLI
```powershell
.\.venv\Scripts\python.exe -m src.cli
```

## License
MIT License — free and open source.
