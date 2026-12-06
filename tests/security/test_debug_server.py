"""Unannounced flaw: the diagnostics service leaks the environment (secrets).

The original debug_server.py answered every GET with dict(os.environ), and
docker-compose.yml published port 8081 on every network interface, so anyone who
could reach the machine could read BEACHBOARD_SECRET_KEY, BEACHBOARD_EXPORT_KEY and
MAIL_RELAY_PASSWORD with: curl http://<host>:8081/
"""

import json
import re
import threading
import urllib.request
from http.server import HTTPServer
from pathlib import Path

from beachboard.debug_server import Handler

PROJECT_DIR = Path(__file__).resolve().parents[2]


def fetch_diagnostics():
    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.handle_request, daemon=True)
    thread.start()
    try:
        url = f"http://127.0.0.1:{server.server_port}/"
        with urllib.request.urlopen(url, timeout=5) as response:
            return response.read().decode()
    finally:
        thread.join(timeout=5)
        server.server_close()


def test_diagnostics_do_not_return_secrets(monkeypatch):
    monkeypatch.setenv("BEACHBOARD_SECRET_KEY", "canary-secret-key")
    monkeypatch.setenv("BEACHBOARD_EXPORT_KEY", "canary-export-key")
    monkeypatch.setenv("MAIL_RELAY_PASSWORD", "canary-relay-password")

    body = fetch_diagnostics()

    assert "canary-" not in body, "diagnostics response contains environment secrets"
    assert json.loads(body)["status"] == "ok"  # the health check itself still works


def test_diagnostics_port_published_on_localhost_only():
    compose = (PROJECT_DIR / "docker-compose.yml").read_text()
    mappings = re.findall(r'-\s*"([^"]*8081[^"]*)"', compose)
    assert mappings, "no port mapping found for the diagnostics service"
    for mapping in mappings:
        assert mapping.startswith("127.0.0.1:"), f"port {mapping} is reachable from other machines"
