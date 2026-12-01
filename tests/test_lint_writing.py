"""jobhunt/lint_writing.py: the bundled example email passes, a generated-sounding one does not."""
import re
from pathlib import Path

from lint_writing import lint

EXAMPLE = (Path(__file__).resolve().parent.parent / "examples/aarav-mehta/cold-email.md").read_text(encoding="utf-8")


def example_email_body() -> str:
    return re.search(r"^Hi Riya,$.*?(?=^\*\(Body)", EXAMPLE, re.MULTILINE | re.DOTALL).group(0)


def rules(text, kind="any"):
    return {rule for _, rule, _ in lint(text, kind)}


def test_the_example_cold_email_passes_as_an_email():
    assert lint(example_email_body(), "email") == []


def test_a_generated_sounding_email_is_flagged_for_each_tell():
    body = (
        "Hi Riya,\n\n"
        "I hope this email finds you well. I am passionate about leveraging cutting-edge AI \u2014 "
        "it's not just code, it's craft!\n\n**Why me?** Can we talk? Are you free?\n\n"
        "Looking forward to hearing from you."
    )
    assert rules(body, "email") >= {
        "filler", "buzzword", "banned-char", "not-just", "exclamation", "formatting", "one-question",
    }


def test_a_linkedin_note_over_300_characters_is_too_long():
    note = "Hi Riya, saw your post about the backend role. " * 8
    assert "length" in rules(note, "dm")
    assert "length" not in rules(note[:280], "dm")


def test_line_numbers_point_at_the_problem():
    found = lint("fine line\nwe leverage things\n")
    assert found == [(2, "buzzword", '"leverage" reads as filler, say the concrete thing')]
