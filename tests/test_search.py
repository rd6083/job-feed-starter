import json, os, threading, urllib.error, urllib.request
from http.server import HTTPServer

import pytest

from api.jobs import handler
from jobfeed.feed import fresher_feed, is_fresher, load, search

JOBS = load(os.path.join(os.path.dirname(__file__), "..", "data", "jobs.json"))
NO_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # ignore HTTP_PROXY when calling 127.0.0.1


def test_search_city_alias_any_case():
    r = search(JOBS, city="bangalore")
    assert r and all(j["city"] == "Bengaluru" for j in r)
    assert r == search(JOBS, city="BENGALURU")


def test_search_role_any_case_fresher_only():
    r = search(JOBS, city="Pune", role_contains="ANALYST")
    assert r and all("analyst" in j["title"].lower() and is_fresher(j) for j in r)


def test_search_newest_first():
    dates = [j["posted_on"] for j in search(JOBS)]
    assert len(set(dates)) > 1 and dates == sorted(dates, reverse=True)


def test_fresher_only_is_a_subset_of_all_posts():
    fresher = {j["id"] for j in search(JOBS)}
    everything = {j["id"] for j in search(JOBS, fresher_only=False)}
    assert fresher < everything
    assert fresher == {j["id"] for j in fresher_feed(JOBS)}


def test_search_tolerates_missing_or_null_dates():
    dated = {"company": "A", "title": "Analyst", "city": "pune", "experience": "Fresher", "posted_on": "2026-11-02"}
    no_date = dict(dated, company="B"); del no_date["posted_on"]
    null_date = dict(dated, company="C", posted_on=None)
    assert [j["company"] for j in search([no_date, null_date, dated], city="Pune")] == ["A", "B", "C"]


def test_http_endpoint():
    server = HTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        # expected IDs were worked out from data/jobs.json independently of search(), newest first
        for path, expected in [("/jobs?city=Pune&q=analyst", ["J156"]),
                               ("/jobs?city=New%20Delhi&q=Software+Engineer",
                                ["J028", "J002", "J276", "J171", "J124", "J274"])]:
            with NO_PROXY.open(base + path, timeout=5) as resp:
                assert resp.headers["Content-Type"] == "application/json"
                assert [j["id"] for j in json.load(resp)] == expected
        with pytest.raises(urllib.error.HTTPError) as err:
            NO_PROXY.open(base + "/nope", timeout=5)
        assert err.value.code == 404
        err.value.close()
    finally:
        server.shutdown()
        server.server_close()
