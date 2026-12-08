"""GET /jobs?city=Pune&q=analyst -> JSON list of fresher posts, newest first.

Local: python api/jobs.py   (then open http://localhost:8000/jobs?city=Pune&q=analyst)
Vercel: picked up as a Python function; vercel.json rewrites /jobs here.
"""
import json, os, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)  # so both `python api/jobs.py` and Vercel can import jobfeed from the repo root
from jobfeed.feed import load, search

JOBS = load(os.path.join(ROOT, "data", "jobs.json"))


class handler(BaseHTTPRequestHandler):  # Vercel's Python runtime looks for this exact name
    def do_GET(self):
        url = urlparse(self.path)
        if url.path.rstrip("/") not in ("/jobs", "/api/jobs"):
            return self._send(404, {"error": "try GET /jobs?city=Pune&q=analyst"})
        params = parse_qs(url.query)
        results = search(JOBS, city=params.get("city", [None])[0], role_contains=params.get("q", [None])[0])
        self._send(200, results)

    def _send(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"Serving on http://localhost:{port}/jobs?city=Pune&q=analyst")
    HTTPServer(("127.0.0.1", port), handler).serve_forever()
