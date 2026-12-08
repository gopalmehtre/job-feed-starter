"""Endpoint tests. Skipped (not errors) when FastAPI isn't installed, so a missing
web package can never stop the other tests in this folder from running."""
import pytest

pytest.importorskip("fastapi")
try:
    from fastapi.testclient import TestClient
except (ImportError, RuntimeError) as e:  # the test client also needs httpx
    pytest.skip(f"FastAPI test client unavailable: {e}", allow_module_level=True)

from jobfeed.api import app

client = TestClient(app)

def test_jobs_endpoint_filters_and_sorts_newest_first():
    r = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert r.status_code == 200
    jobs = r.json()
    assert jobs, "expected Pune analyst posts in data/jobs.json"
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in jobs)
    dates = [j["posted_on"] for j in jobs]
    assert dates == sorted(dates, reverse=True)

def test_jobs_endpoint_no_match_is_empty_list_and_bad_flag_is_422():
    assert client.get("/jobs", params={"city": "Atlantis"}).json() == []
    assert client.get("/jobs", params={"fresher_only": "maybe"}).status_code == 422
