# jobhunt-playbook

[![ci](https://github.com/WachasWps/jobhunt-playbook/actions/workflows/ci.yml/badge.svg)](https://github.com/WachasWps/jobhunt-playbook/actions/workflows/ci.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![works with Claude Code and Codex](https://img.shields.io/badge/agent-Claude%20Code%20%7C%20Codex-8A2BE2)

**A job-hunt system your coding agent runs, and you stay in charge of.** Open it in Claude Code or Codex and say "run today's job-hunt loop". The agent:

- finds fresh roles;
- drops the ones you would be knocked out of;
- tailors a 1-page resume per job;
- drafts the form answers and prefills the forms in your own Chrome;
- writes cold emails, only to addresses it could verify.

You check each one, solve the captcha, and click Submit or Send.

The difference from "AI applies to 500 jobs for you": **nothing goes out that is not true, and nothing goes out without you.** A fact guard blocks every number and skill that your own factsheet does not back. A writing lint blocks the phrases that make recruiters stop reading.

Built by [Wachas Pati](https://github.com/WachasWps) during his own 2026 job hunt in India, then cleaned up so a friend's agent could run it for the friend's profile. Every method here was used on real applications. The example candidate, Aarav Mehta, is fictional.

## How the loop works

```mermaid
flowchart LR
  L[Fresh leads<br/>public ATS APIs, HN, YC,<br/>LinkedIn and Telegram posts] --> R[Rank and fit check<br/>years, title, location, visa]
  R --> T[Tailor a 1-page resume<br/>and the form answers]
  T --> G{Fact guard<br/>preflight.sh}
  G -- claim not in your factsheet --> T
  G -- passes --> A[Agent prefills the form<br/>in your real Chrome]
  A --> S[You check it, solve the captcha,<br/>click Submit]
  R --> E[Cold email to a verified address<br/>plus a LinkedIn note]
  E --> W{lint_writing.py}
  W -- reads as generated --> E
  W -- passes --> Y[You click Send]
  S --> F[Logged with a follow-up date<br/>tracker/due.py]
  Y --> F
```

## Try it in 1 minute, no setup

Python 3.9+ and a clone are enough. Everything below runs on the fictional example.

```bash
git clone https://github.com/WachasWps/jobhunt-playbook && cd jobhunt-playbook

# 1. The fact guard on a tailored resume: every number and skill must trace to the factsheet
python3 resume/templates/fact-check.py examples/aarav-mehta/tailored/2026-10/acme-ai-engineer/Aarav_Mehta_Resume.md \
  --factsheet examples/aarav-mehta/factsheet.md --profile examples/aarav-mehta/profile.json \
  --jd examples/aarav-mehta/tailored/2026-10/acme-ai-engineer/jd.txt

# 2. The writing lint on a message that sounds generated
echo "I hope this email finds you well! I am passionate about leveraging AI." | python3 jobhunt/lint_writing.py - --kind email
```

When a tailored resume drifts from the facts, the guard says exactly where. This is real output after changing one bullet of the example to claim a bigger eval set on Kubernetes:

```text
CHECK line 20 [number] '300': - Wrote a 300-question eval set on Kubernetes with expected answers ...
JD-ONLY line 20 [jd-only] 'Kubernetes': - Wrote a 300-question eval set on Kubernetes with expected answers ...
```

`300` is not in the factsheet (the real number is 80). `Kubernetes` appears only in the job description, which is the classic tailoring lie. The guard also flags em-dashes.

## What is inside

| Path | What it is |
|---|---|
| `AGENTS.md` | Operating manual for the coding agent. Start here if you are the agent. |
| `CLAUDE.md` | Points Claude Code at `AGENTS.md`, plus the key rules. |
| `docs/` | One file per method: ATS rules, tailoring, sourcing, browser applying, cold outreach, subagents, comp, writing, tools, roadmap. |
| `profile/` | Templates for your factsheet, profile.json and answers bank. Your filled copies are gitignored. |
| `examples/aarav-mehta/` | A fully filled fictional example: factsheet, profile, one tailored application folder, one cold email. |
| `resume/templates/` | Markdown to HTML to PDF/DOCX renderer, CSS, `fact-check.py`, `preflight.sh`. |
| `jobhunt/` | Lead discovery (public ATS APIs, HN, YC, LinkedIn posts via Apify, Telegram), ranking, first-draft outreach, `lint_writing.py`. |
| `prompts/` | Subagent prompt templates: research and tailor, sourcer, cold-outreach drafter, repo-idea reviewer. |
| `tracker/` | CSV headers for the applications and outreach logs, and `due.py` for follow-ups. Your filled logs are gitignored. |
| `config/` | `mcporter.example.json` for Exa web search through mcporter. |
| `tests/` | `pytest` suite, run in CI on Python 3.9 and 3.13. |

## Quickstart (about 30 minutes, once)

1. **Make your copy private.** Use this repo as a template and set your copy to private. Personal files are gitignored as a second guard.
2. **Fill your facts.**
   ```bash
   cp profile/factsheet.template.md profile/factsheet.md
   cp profile/profile.template.json profile/profile.json
   cp profile/answers-bank.template.md profile/answers-bank.md
   cp jobhunt/config.example.json jobhunt/config.json
   cp tracker/applications.template.csv tracker/applications.csv
   cp tracker/outreach-log.template.csv tracker/outreach-log.csv
   ```
   Fill `factsheet.md` first. It is the single source of truth: every resume line and form answer must trace back to it. Your agent can interview you to fill it, then you correct it. See `examples/aarav-mehta/factsheet.md`.
3. **Write one base resume** in `resume/base/` (copy the shape of `examples/aarav-mehta/tailored/2026-10/acme-ai-engineer/Aarav_Mehta_Resume.md`) and render it:
   ```bash
   bash resume/templates/render-pdf.sh resume/base/First_Last_Resume.md
   ```
4. **Check the tools** in `docs/09-tools-setup.md`:
   - required: Python 3.9+, Node 18+, Chrome, `pdfinfo` (poppler);
   - optional: `python-docx`, a browser MCP for your real Chrome, an Apify token, Exa search.
5. **Run the full preflight** on the example. It does the fact check, the banned characters, the render, and the 1-page check:
   ```bash
   FACTSHEET=examples/aarav-mehta/factsheet.md PROFILE=examples/aarav-mehta/profile.json \
     bash resume/templates/preflight.sh examples/aarav-mehta/tailored/2026-10/acme-ai-engineer
   ```
6. **Edit `jobhunt/config.json`**: your target companies' ATS slugs, role keywords, geography, LinkedIn search queries.
7. Open the repo in Claude Code or Codex and say: **"Read AGENTS.md, then run today's job-hunt loop."**

## The daily loop

1. **Follow-ups and replies first.** `python3 tracker/due.py --seed` lists what is due. Each one gets a short in-thread follow-up, and replies get a tone-matched answer.
2. **Fresh leads.** `python3 jobhunt/sources/discover.py && python3 jobhunt/rank.py`, plus the LinkedIn post harvest and any manual sources (Reddit hiring threads, YC, HN). Prefer roles posted in the last few days.
3. **Fit check.** Subagents read each JD and drop:
   - roles with a hard years minimum you do not meet;
   - senior titles;
   - location and visa knockouts.

   When there is a better-matching role at the same company, they suggest it.
4. **Tailor.** One folder per role: tailored 1-page resume, `jd.txt`, `answers.txt`. Run `preflight.sh` on every folder.
5. **Apply in your real browser.** The agent prefills several tabs. You solve captchas, check each form, and click Submit.
6. **Cold outreach.** At most 15 to 20 verified emails a day, each paired with a LinkedIn note and linted before you see it. You click Send.
7. **Log everything** in `tracker/applications.csv` and `tracker/outreach-log.csv` with the next follow-up date.

## Principles

- **No fabrication.** The fact guard flags any number or term your factsheet does not back.
- **The human submits.** The agent never auto-submits an application, never sends an email, never solves a captcha.
- **Quality over spray.** Apply early to roles that fit. Tailor each one. Verify each email.
- **Discretion if employed.** No public Open-to-Work banner, no internals of your current employer, block your employer on job portals.
- **Human writing.** No em-dashes, en-dashes or middle dots. Short and specific.

## Docs

1. [ATS and resume rules](docs/01-ats-and-resume-rules.md)
2. [Tailoring and the fact guard](docs/02-tailoring-and-fact-guard.md)
3. [Lead sourcing](docs/03-lead-sourcing.md)
4. [Applying in your real browser](docs/04-applying-in-real-browser.md)
5. [Cold outreach and email verification](docs/05-cold-outreach-and-email-verification.md)
6. [Subagent fan-out](docs/06-subagent-fanout.md)
7. [Compensation and discretion](docs/07-comp-and-discretion.md)
8. [Writing style](docs/08-writing-style.md)
9. [Tools setup](docs/09-tools-setup.md)
10. [Roadmap, and ideas borrowed from other open-source job-hunt repos](docs/10-roadmap-ideas.md)

## Contributing

Issues and pull requests are welcome, especially methods that worked in your own hunt. Agent-filed issues are welcome too, if you have read the code path yourself. Start with the [good first issues](https://github.com/WachasWps/jobhunt-playbook/labels/good%20first%20issue) and [CONTRIBUTING.md](CONTRIBUTING.md). Run `python3 -m pytest -q` before opening a PR.

If this saved you time in your own search, a star helps the next person find it.

## Thanks

- [Matt Abate](https://github.com/mattabate) found the first bug ([#1](https://github.com/WachasWps/jobhunt-playbook/issues/1)): the dedupe step was dropping per-location listings. He also suggested the fix. His own project, [life-distributable](https://github.com/mattabate/life-distributable), is a self-hosted hub for running many agents.
- Some ideas are adapted (approach only, no code copied) from [career-ops](https://github.com/career-ops-hq/career-ops) by career-ops-hq (MIT) and [dossier](https://github.com/AienTech/dossier) by AienTech (AGPL). See `docs/10-roadmap-ideas.md`.

## License

MIT. Copyright (c) 2026 Wachas Pati.
