#!/usr/bin/env python3
"""Flag the patterns that make an email, DM or form answer read as generated. Standard library only.

The rules are the ones in docs/08-writing-style.md, so the doc and the check cannot drift apart.

  python3 jobhunt/lint_writing.py outreach/riya-email.txt --kind email
  python3 jobhunt/lint_writing.py answers.txt
  pbpaste | python3 jobhunt/lint_writing.py - --kind dm

Prints one line per problem as file:line: [rule] message, then a summary. Exit 1 when anything is
found, so it can gate a send script or run in preflight.sh. It checks style, not truth: run
resume/templates/fact-check.py for claims.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

BANNED_CHARS = {"\u2014": "em-dash", "\u2013": "en-dash", "\u00b7": "middle dot"}  # escaped so this file passes its own check

BUZZWORDS = [
    "leverage", "leveraging", "synergy", "cutting-edge", "passionate", "spearheaded", "dynamic", "robust",
    "seamless", "seamlessly", "innovative", "game-changing", "game changer", "delve", "tapestry", "landscape",
]
FILLER = [
    r"i hope (this|my) (email|message|note) finds you( well)?",
    r"i am writing to express my interest",
    r"i came across your profile and was (really )?impressed",
    r"in today's fast-paced world",
    r"at your earliest convenience",
    r"looking forward to hearing from you",
]
PATTERNS = [
    ("not-only", r"\bnot only\b.{0,80}\bbut also\b", 'drop "not only X but also Y", say both plainly'),
    ("not-just", r"\bit'?s not just\b", 'drop "it\'s not just X, it\'s Y"'),
    ("exclamation", r"!", "no exclamation marks"),
]
# kind -> (max words, max characters); None means no limit
LIMITS = {"email": (110, None), "dm": (None, 300), "answer": (None, None), "any": (None, None)}


def _word_re(words: list[str]) -> re.Pattern:
    return re.compile(r"\b(" + "|".join(re.escape(w) for w in words) + r")\b", re.IGNORECASE)


BUZZ_RE = _word_re(BUZZWORDS)
FILLER_RE = re.compile("|".join(FILLER), re.IGNORECASE)


def lint(text: str, kind: str = "any") -> list[tuple[int, str, str]]:
    """-> [(line number, rule, message)], line 0 for whole-message problems."""
    found: list[tuple[int, str, str]] = []
    for n, line in enumerate(text.splitlines(), start=1):
        for ch, name in BANNED_CHARS.items():
            if ch in line:
                found.append((n, "banned-char", f"{name} in: {line.strip()[:70]}"))
        for m in BUZZ_RE.finditer(line):
            found.append((n, "buzzword", f'"{m.group(0)}" reads as filler, say the concrete thing'))
        for m in FILLER_RE.finditer(line):
            found.append((n, "filler", f'cut "{m.group(0)}"'))
        for rule, pattern, message in PATTERNS:
            if re.search(pattern, line, re.IGNORECASE):
                found.append((n, rule, message))
        if kind == "email" and (line.lstrip().startswith("#") or "**" in line):
            found.append((n, "formatting", "no headers or bold inside an email"))

    words = len(re.findall(r"\b\w[\w'-]*\b", text))
    max_words, max_chars = LIMITS[kind]
    if max_words and words > max_words:
        found.append((0, "length", f"{words} words, keep a {kind} under {max_words} (aim for 60 to 90)"))
    if max_chars and len(text.strip()) > max_chars:
        found.append((0, "length", f"{len(text.strip())} characters, a LinkedIn note allows {max_chars}"))
    if kind == "email":
        questions = text.count("?")
        if questions != 1:
            found.append((0, "one-question", f"{questions} questions, ask exactly one thing they can answer"))
    return found


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("files", nargs="+", help="text files, or - for stdin")
    ap.add_argument("--kind", choices=sorted(LIMITS), default="any", help="adds length and shape checks")
    args = ap.parse_args(argv)

    total = 0
    for name in args.files:
        text = sys.stdin.read() if name == "-" else Path(name).read_text(encoding="utf-8")
        for line, rule, message in lint(text, args.kind):
            total += 1
            where = f"{name}:{line}" if line else name
            print(f"{where}: [{rule}] {message}")
    print(f"FAIL: {total} problem(s)" if total else "OK: reads like a person wrote it")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
