#!/usr/bin/env python3
"""List the follow-ups due today, and seed missing follow-up dates. Standard library only.

Reads tracker/applications.csv and tracker/outreach-log.csv (copies of the *.template.csv headers).
A row is due when it has no outcome yet and its next_followup is today or earlier. A row that already
had 2 follow-ups with no outcome is not due again: it is listed as "set outcome=cold" instead.

  python3 tracker/due.py                 # what is due today
  python3 tracker/due.py --seed          # fill empty next_followup dates, then list
  python3 tracker/due.py --today 2026-12-01 --dir examples/tracker

Seeding rules (docs/10, idea 5): +7 days after an application, +5 days after a cold email or DM.
Every date is YYYY-MM-DD. A row with a date the script cannot read is reported, never guessed.
"""
from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAX_FOLLOWUPS = 2
# file name -> (column holding the send date, days until the first follow-up, label)
LOGS = {
    "applications.csv": ("date_applied", 7, "application"),
    "outreach-log.csv": ("date", 5, "outreach"),
}


@dataclass
class Item:
    when: date
    kind: str
    who: str
    followups: int
    link: str
    action: str  # "follow up" or "set outcome=cold"


def _date(text: str) -> date | None:
    try:
        return date.fromisoformat((text or "").strip())
    except ValueError:
        return None


def _count(text: str) -> int:
    try:
        return int((text or "0").strip() or 0)
    except ValueError:
        return 0


def _who(kind: str, row: dict) -> str:
    if kind == "application":
        return f"{row.get('company', '')} | {row.get('role', '')}"
    person = row.get("person") or row.get("to") or "?"
    return f"{row.get('company', '')} | {person} ({row.get('channel', '')})"


def read(path: Path) -> tuple[list[str], list[dict]]:
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader.fieldnames or []), list(reader)


def write(path: Path, fields: list[str], rows: list[dict]) -> None:
    tmp = path.with_suffix(".csv.tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    tmp.replace(path)  # atomic on POSIX: a crash never leaves a half-written log


def seed(rows: list[dict], sent_col: str, days: int) -> tuple[int, list[str]]:
    """Fill empty next_followup on open rows. Returns (rows filled, problems)."""
    filled, problems = 0, []
    for n, row in enumerate(rows, start=2):  # line 1 is the header
        if (row.get("outcome") or "").strip() or (row.get("next_followup") or "").strip():
            continue
        sent = _date(row.get(sent_col, ""))
        if sent is None:
            problems.append(f"line {n}: no readable {sent_col} ({row.get(sent_col, '')!r}), not seeded")
            continue
        row["next_followup"] = (sent + timedelta(days=days)).isoformat()
        filled += 1
    return filled, problems


def due(rows: list[dict], kind: str, today: date) -> tuple[list[Item], list[str]]:
    items, problems = [], []
    for n, row in enumerate(rows, start=2):
        if (row.get("outcome") or "").strip():
            continue
        raw = (row.get("next_followup") or "").strip()
        if not raw:
            continue
        when = _date(raw)
        if when is None:
            problems.append(f"line {n}: next_followup {raw!r} is not YYYY-MM-DD")
            continue
        if when > today:
            continue
        count = _count(row.get("followups", ""))
        action = "set outcome=cold" if count >= MAX_FOLLOWUPS else "follow up"
        items.append(Item(when, kind, _who(kind, row), count, row.get("url") or row.get("to") or "", action))
    return items, problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dir", type=Path, default=HERE, help="folder holding the tracker CSVs")
    ap.add_argument("--today", type=_date, default=date.today(), help="YYYY-MM-DD, defaults to today")
    ap.add_argument("--seed", action="store_true", help="fill empty next_followup dates and save the CSVs")
    args = ap.parse_args(argv)
    if args.today is None:
        ap.error("--today must be YYYY-MM-DD")

    items: list[Item] = []
    found = False
    for name, (sent_col, days, kind) in LOGS.items():
        path = args.dir / name
        if not path.exists():
            continue
        found = True
        fields, rows = read(path)
        if args.seed:
            filled, problems = seed(rows, sent_col, days)
            for p in problems:
                print(f"{name} {p}", file=sys.stderr)
            if filled:
                write(path, fields, rows)
                print(f"{name}: seeded {filled} follow-up date(s)")
        got, problems = due(rows, kind, args.today)
        for p in problems:
            print(f"{name} {p}", file=sys.stderr)
        items += got

    if not found:
        print(f"No tracker CSVs in {args.dir}. Copy the *.template.csv files first (see README).", file=sys.stderr)
        return 2
    if not items:
        print(f"Nothing due on {args.today}.")
        return 0
    items.sort(key=lambda i: (i.action != "follow up", i.when))
    print(f"{len(items)} due on or before {args.today}:")
    for i in items:
        print(f"  {i.when}  {i.kind:<11}  {i.action:<16}  {i.who}  (followups so far: {i.followups})  {i.link}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
