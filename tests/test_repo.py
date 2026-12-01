"""Repo-wide guards: no banned characters anywhere, every script compiles, the example passes the fact guard."""
import py_compile
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BANNED = ("\u2014", "\u2013", "\u00b7")
TEXT = {".md", ".txt", ".py", ".json", ".sh", ".js", ".css", ".csv", ".yml", ".yaml"}


def tracked() -> list[Path]:
    out = subprocess.run(["git", "ls-files"], cwd=REPO, capture_output=True, text=True, check=True).stdout
    return [REPO / p for p in out.splitlines() if (REPO / p).suffix in TEXT and (REPO / p).exists()]


def test_no_em_dash_en_dash_or_middle_dot_in_any_tracked_file():
    hits = [
        f"{p.relative_to(REPO)}:{n}"
        for p in tracked()
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
        if any(ch in line for ch in BANNED)
    ]
    assert hits == []


def test_every_python_script_compiles(tmp_path):
    for p in tracked():
        if p.suffix == ".py":
            py_compile.compile(str(p), cfile=str(tmp_path / "x.pyc"), doraise=True)


def test_the_fictional_example_resume_passes_the_fact_guard():
    ex = REPO / "examples/aarav-mehta"
    folder = ex / "tailored/2026-10/acme-ai-engineer"
    for target in (folder / "Aarav_Mehta_Resume.md", folder / "answers.txt"):
        run = subprocess.run(
            [sys.executable, str(REPO / "resume/templates/fact-check.py"), str(target),
             "--factsheet", str(ex / "factsheet.md"), "--profile", str(ex / "profile.json"),
             "--jd", str(folder / "jd.txt")],
            capture_output=True, text=True,
        )
        assert run.returncode == 0, run.stdout + run.stderr
