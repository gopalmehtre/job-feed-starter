from fastapi.testclient import TestClient

from jobfeed.api import app
from jobfeed.feed import search

JOBS = [
    {"company": "Acme", "title": "Data Analyst", "city": "pune", "experience": "0-2 yrs", "posted_on": "2026-11-10", "url": "https://x/1"},
    {"company": "Acme", "title": "DATA ANALYST", "city": "PUNE", "experience": "0-2 yrs", "posted_on": "2026-11-10", "url": "https://x/1?utm_source=feed"},
    {"company": "Kite", "title": "Senior Analyst", "city": "Pune", "experience": "5+ years", "posted_on": "2026-11-20", "url": "https://x/2"},
    {"company": "Orbit", "title": "Backend Engineer", "city": "bangalore", "experience": "Fresher", "posted_on": "2026-11-15", "url": "https://x/3"},
    {"company": "Lotus", "title": "Business Analyst", "city": "Pune", "experience": "1-3 years", "posted_on": "2026-11-25", "url": "https://x/4"},
]

def urls(jobs):
    return [j["url"] for j in jobs]

def test_search_defaults_to_clean_fresher_feed_newest_first():
    assert urls(search(JOBS)) == ["https://x/4", "https://x/3", "https://x/1"]

def test_search_city_ignores_case_and_aliases():
    assert urls(search(JOBS, city="PUNE")) == ["https://x/4", "https://x/1"]
    assert urls(search(JOBS, city="Bangalore")) == ["https://x/3"]
    assert urls(search(JOBS, city=" bengaluru ")) == ["https://x/3"]

def test_search_role_contains_is_case_insensitive_substring():
    assert urls(search(JOBS, role_contains="ANALYST")) == ["https://x/4", "https://x/1"]
    assert search(JOBS, role_contains="nurse") == []

def test_search_fresher_only_false_includes_senior_posts():
    assert urls(search(JOBS, city="Pune", role_contains="analyst", fresher_only=False)) == ["https://x/4", "https://x/2", "https://x/1"]

def test_search_empty_filters_mean_no_filter_and_input_is_not_changed():
    before = [dict(j) for j in JOBS]
    assert search(JOBS, city="", role_contains="  ") == search(JOBS)
    assert JOBS == before

def test_jobs_endpoint_filters_and_sorts():
    r = TestClient(app).get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert r.status_code == 200
    jobs = r.json()
    assert jobs, "expected Pune analyst posts in data/jobs.json"
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in jobs)
    dates = [j["posted_on"] for j in jobs]
    assert dates == sorted(dates, reverse=True)
