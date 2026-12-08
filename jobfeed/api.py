"""HTTP API: GET /jobs?city=Pune&q=analyst  ->  JSON list, newest first.
Run locally: uvicorn jobfeed.api:app --reload"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from jobfeed.feed import load, search

app = FastAPI(title="Fresher job feed")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET"])

JOBS = load()  # 325 posts: small enough to load once at startup


@app.get("/")
def root():
    return {"try": "/jobs?city=Pune&q=analyst", "docs": "/docs"}


@app.get("/jobs")
def jobs(city: str | None = None, q: str | None = None, fresher_only: bool = True):
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
