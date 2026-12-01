"""tracker/due.py: seeding follow-up dates, listing what is due, and the stop after two follow-ups."""
import csv
from datetime import date
from pathlib import Path

import due

APP_FIELDS = (Path(__file__).resolve().parent.parent / "tracker/applications.template.csv").read_text().strip().split(",")
TODAY = date(2026, 12, 1)


def app(**kw):
    row = dict.fromkeys(APP_FIELDS, "")
    row.update(kw)
    return row


def write_apps(folder, rows):
    with (folder / "applications.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=APP_FIELDS)
        w.writeheader()
        w.writerows(rows)


def test_seed_adds_seven_days_and_skips_closed_or_dated_rows():
    rows = [
        app(company="A", date_applied="2026-11-20"),
        app(company="B", date_applied="2026-11-20", outcome="rejected"),
        app(company="C", date_applied="2026-11-20", next_followup="2026-12-10"),
        app(company="D", date_applied="last week"),
    ]
    filled, problems = due.seed(rows, "date_applied", 7)
    assert filled == 1 and rows[0]["next_followup"] == "2026-11-27"
    assert rows[1]["next_followup"] == "" and rows[2]["next_followup"] == "2026-12-10"
    assert len(problems) == 1 and "line 5" in problems[0] and "last week" in problems[0]


def test_due_lists_open_rows_on_or_before_today_and_stops_after_two_followups():
    rows = [
        app(company="Early", role="AI Engineer", next_followup="2026-11-28", followups="0"),
        app(company="Today", role="Backend", next_followup="2026-12-01", followups="1"),
        app(company="Later", role="Backend", next_followup="2026-12-02"),
        app(company="Done", role="Backend", next_followup="2026-11-01", outcome="interview"),
        app(company="Twice", role="Backend", next_followup="2026-11-30", followups="2"),
        app(company="Typo", role="Backend", next_followup="12/01/2026"),
    ]
    items, problems = due.due(rows, "application", TODAY)
    assert [(i.who.split(" |")[0], i.action) for i in items] == [
        ("Early", "follow up"),
        ("Today", "follow up"),
        ("Twice", "set outcome=cold"),
    ]
    assert len(problems) == 1 and "12/01/2026" in problems[0]


def test_cli_seeds_the_file_in_place_and_prints_what_is_due(tmp_path, capsys):
    write_apps(tmp_path, [app(company="Acme", role="AI Engineer", date_applied="2026-11-20")])
    assert due.main(["--dir", str(tmp_path), "--today", "2026-12-01", "--seed"]) == 0
    out = capsys.readouterr().out
    assert "seeded 1" in out and "Acme | AI Engineer" in out and "follow up" in out
    with (tmp_path / "applications.csv").open() as f:
        assert next(csv.DictReader(f))["next_followup"] == "2026-11-27"


def test_cli_without_tracker_files_explains_what_to_copy(tmp_path, capsys):
    assert due.main(["--dir", str(tmp_path)]) == 2
    assert "template" in capsys.readouterr().err
