"""Diagnostics service used by the operations team.

It reports only that the service is running. It must never return configuration or
environment variables: those hold the application's keys and passwords.
"""

import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = {"status": "ok"}
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())

    def log_message(self, _format, *_args):
        return


if __name__ == "__main__":
    # Listen on this computer only unless told otherwise (the container sets 0.0.0.0
    # and Docker Compose publishes the port on 127.0.0.1 only).
    HTTPServer((os.getenv("DEBUG_HOST", "127.0.0.1"), 8081), Handler).serve_forever()
