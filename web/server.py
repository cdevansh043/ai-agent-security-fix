"""Shield Glass: one web page that runs this repository's real assistant.

Run it from the repository folder:
    .venv/bin/python -m web.server
then open http://127.0.0.1:8000 in your browser.

Only Python's standard library is used, so nothing needs installing. The page
talks to the same build_context() and run_action() the tests check.
"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from assistant import crm
from assistant.shield import PRESETS, inspect, request_from_json, scorecard

PAGE = Path(__file__).with_name("index.html")
HOST, PORT = "127.0.0.1", 8000
MAX_BODY = 100_000  # bytes; plenty for a message and a few leads


class Handler(BaseHTTPRequestHandler):
    def send(self, status, body, content_type):
        data = body if isinstance(body, bytes) else body.encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, status, payload):
        self.send(status, json.dumps(payload), "application/json")

    def do_GET(self):
        if self.path == "/":
            self.send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/api/scorecard":
            self.send_json(200, scorecard())
        elif self.path == "/api/presets":
            customers = [{"id": a["id"], "company": a["company"]} for a in crm.ACCOUNTS.values()]
            self.send_json(200, {"presets": PRESETS, "customers": customers})
        else:
            self.send_json(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/run":
            self.send_json(404, {"error": "not found"})
            return
        length = int(self.headers.get("Content-Length", 0))
        if length > MAX_BODY:
            self.send_json(413, {"error": "request too big"})
            return
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
            story = inspect(request_from_json(data))
        except (ValueError, TypeError, AttributeError) as problem:
            self.send_json(400, {"error": f"could not read that request ({problem})"})
            return
        self.send_json(200, story)

    def log_message(self, format, *args):  # keep the terminal quiet
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Shield Glass is running: open http://{HOST}:{PORT} (stop it with Ctrl+C)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
