# Changelog

## 0.2.0 (2026-12-01)

- `tracker/due.py`: seeds missing follow-up dates (+7 days after an application, +5 after a cold email or DM), lists everything due, and flags rows to mark `cold` after 2 follow-ups. Roadmap idea 5.
- `jobhunt/lint_writing.py`: flags the tells from `docs/08-writing-style.md` (banned characters, buzzwords, filler openers, exclamation marks, "not only... but also", length limits, exactly one question in an email). Exits 1 on any problem, so it can gate a send.
- Tests for both tools, a regression test for issue #1, a repo-wide banned-character check, and a fact-guard run on the fictional example. CI on Python 3.9 and 3.13.
- `discover.py`: deduping moved into `dedupe()` so it can be tested.
- `CONTRIBUTING.md`, issue and pull request templates.

## 0.1.1 (2026-11-18)

- `discover.py` keeps one listing per office when a company posts the same title in several locations. Issue #1, reported with the fix by Matt Abate.

## 0.1.0 (2026-10-28)

- First public version: agent operating manual, 10 method docs, resume renderer and fact guard, lead discovery and ranking, subagent prompts, a fictional worked example.
