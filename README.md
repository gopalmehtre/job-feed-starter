# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
The task is in `ISSUE.md`. What broke, what changed and why: `NOTES.md`.

## Run it
```
pip install -r requirements.txt
pytest -q                                    # 16 tests (the 3 original failures now pass)
python -m uvicorn jobfeed.api:app --reload   # then open the URL below
```
`http://127.0.0.1:8000/jobs?city=Pune&q=analyst` returns JSON, newest first.
Params: `city` (aliases like "bangalore" work), `q` (part of the job title), `fresher_only` (default `true`). Interactive docs: `/docs`.
