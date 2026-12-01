"""discover.dedupe: one listing per office survives, true duplicates do not (regression for issue #1)."""
from discover import dedupe


def job(title="Software Engineer", location="Bengaluru", url="https://boards.example/acme/1", company="Acme"):
    return {"company": company, "title": title, "location": location, "url": url}


def test_same_title_in_two_offices_keeps_both():
    us = job(location="New York", url="https://boards.example/acme/1")
    india = job(location="Bengaluru", url="https://boards.example/acme/2")
    assert dedupe([us, india]) == [us, india]


def test_the_same_listing_twice_is_kept_once():
    first = job()
    assert dedupe([first, job()]) == [first]


def test_a_tracking_query_string_does_not_make_a_new_listing():
    first = job(url="https://boards.example/acme/1?utm_source=hn")
    again = job(location="Bengaluru, India", url="https://boards.example/acme/1?gh_src=x")
    assert dedupe([first, again]) == [first]


def test_case_and_missing_fields_do_not_crash_or_split():
    a = {"company": "ACME", "title": "software engineer", "location": None, "url": ""}
    b = {"company": "acme", "title": "Software Engineer", "location": "", "url": None}
    assert dedupe([a, b]) == [a]
