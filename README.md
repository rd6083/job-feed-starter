# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
Run the tests: `pip install pytest && pytest -q`. Three tests fail today. See `ISSUE.md`.

**Update (submission):** the line above describes the starter. Now all tests pass with `pytest -q`; run the API with `python api/jobs.py` and open `http://localhost:8000/jobs?city=Pune&q=analyst`. Live: https://job-feed-starter-tau.vercel.app/jobs?city=Pune&q=analyst. Changes and limits are in `NOTES.md`.
