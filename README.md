# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
Run the tests: `pip install pytest && pytest -q`. Three tests fail today. See `ISSUE.md`.

## Backend track
`pip install -r requirements.txt`, then `uvicorn jobfeed.api:app --reload` and open
`http://127.0.0.1:8000/jobs?city=Pune&q=analyst` (JSON, newest first). Params: `city`, `q`, `fresher_only` (default `true`).
What changed and why: see `NOTES.md`.
