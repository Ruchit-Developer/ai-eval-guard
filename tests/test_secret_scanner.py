from src.secret_scanner import scan_directory


def test_clean_repo_passes_with_zero_findings(tmp_path):
    (tmp_path / ".gitignore").write_text(".env\n.venv/\n", encoding="utf-8")
    (tmp_path / ".env.example").write_text("SARVAM_API_KEY=your_sarvam_api_key_here\n", encoding="utf-8")
    (tmp_path / "app.py").write_text("print('clean')\n", encoding="utf-8")

    assert scan_directory(str(tmp_path)) == []


def test_scanner_catches_leaked_key_and_local_path_with_masking(tmp_path):
    (tmp_path / ".gitignore").write_text(".env\n", encoding="utf-8")
    fake_key = "sk_live_" + "1234567890abcd"
    fake_path = "C:\\\\Us" + "ers\\\\demo\\\\file.txt"
    (tmp_path / "leak.py").write_text(f'KEY = "{fake_key}"\nPATH = "{fake_path}"\n', encoding="utf-8")

    findings = scan_directory(str(tmp_path))
    rules = {f.rule for f in findings}
    assert "API_KEY_TOKEN" in rules
    assert "LOCAL_USER_PATH" in rules
    assert all("1234567890abcd" not in f.masked_preview for f in findings)


def test_scanner_flags_missing_env_gitignore(tmp_path):
    (tmp_path / "app.py").write_text("x = 1\n", encoding="utf-8")
    findings = scan_directory(str(tmp_path))
    assert len(findings) == 1
    assert findings[0].rule == "MISSING_ENV_GITIGNORE"
