"""Run the actual k6 workload against a disposable local HTTP stub."""

import os
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ProductStub(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/productapi/products":
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"[]")


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), ProductStub) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            env = dict(os.environ, BASE_URL=f"http://127.0.0.1:{server.server_port}",
                       RATE="2", DURATION="3s", PRE_ALLOCATED_VUS="2", MAX_VUS="4",
                       K6_NO_USAGE_REPORT="true")
            subprocess.run(["k6", "run", "tests/k6-smoke.js"], cwd=ROOT, env=env,
                           check=True, timeout=60)
        finally:
            server.shutdown()
            thread.join()
