# Contributing

Thanks for helping. This repo is a playbook first and code second, so a short doc fix from your own job hunt is as welcome as a new script.

## Good places to start

- Issues labelled [`good first issue`](https://github.com/WachasWps/jobhunt-playbook/labels/good%20first%20issue). Most come from `docs/10-roadmap-ideas.md` and are small, self-contained scripts.
- A lead source that uses a public, documented API (see `jobhunt/sources/discover.py` for the shape).
- A rule you learned the hard way: an ATS quirk, a form that drops values, a phrase that got you ignored.

## Agent-filed issues are welcome

If you point your coding agent at this repo and it finds a bug, file it. What makes it useful: the file and lines, a concrete input that goes wrong, and what should happen instead. Please read the code path yourself before filing, so the issue is something you would stand behind. Issue #1 is a good example of the shape.

## Rules every change keeps

1. **The human submits and sends.** No auto-submit, no auto-send, no captcha solving, no stealth or fingerprint spoofing.
2. **No scraping behind a login.** Public APIs, official exports, and the user's own browser at human pace.
3. **No fabrication.** Anything that writes resume or form text goes through `resume/templates/fact-check.py`.
4. **Fictional data only.** Examples and tests use invented people and `.example` domains. Never commit a real resume, email address or tracker row.
5. **No em-dashes, en-dashes or middle dots**, in code comments too. `tests/test_repo.py` fails on them.
6. **Standard library only** for the scripts, so a fresh clone runs with plain `python3`. Tests use `pytest`.

## Running the checks

```bash
python3 -m pip install pytest
python3 -m pytest -q
```

CI runs the same suite on Python 3.9 and 3.13 for every push and pull request.

## Commits and pull requests

One logical change per pull request, with a test when it changes behaviour. Say in the description what you tried it on. If an AI tool wrote part of it, that is fine, say so.
