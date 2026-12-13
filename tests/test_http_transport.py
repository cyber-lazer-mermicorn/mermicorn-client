"""Exercise the existing clients across a real local HTTP transport."""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit, unquote

import pytest

from mermicorn_client import MermicornClient


class Service(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def reply(self, status, body, kind="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        self.reply(200, json.dumps({"path": self.path, "data": json.loads(body),
                                    "authorized": self.headers.get("X-API-Key") == "fixture-key"}).encode())

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path == "/api/search":
            self.reply(200, json.dumps({"query": parse_qs(url.query)["q"][0]}).encode())
        elif url.path.startswith("/api/export/csv/"):
            self.reply(200, unquote(url.path.removeprefix("/api/export/csv/")).encode(), "text/csv")
        elif url.path == "/health" or url.path == "/api/coins":
            self.reply(502, b"temporary unavailable", "text/plain")
        else:
            self.reply(404, b'{"detail": "not found"}')


@pytest.fixture
def client():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Service)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield MermicornClient(api_url=f"http://127.0.0.1:{server.server_port}/", api_key="fixture-key")
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)


@pytest.mark.parametrize("service,params", [
    ("coins", {"name":"Morgan", "year":1889, "grade":"VF-30", "price":52.0}),
    ("vehicles", {"year":2024,"make":"Example","model":"Test","price":1000,"mileage":0}),
    ("deals", {"destination":"Tokyo","price":899.0,"dates":"Mar 15-22","source":"fixture"}),
    ("champions", {"name":"Fixture","tier":"A","win_rate":51.2}),
    ("products", {"name":"Test","price":9.99,"description":"","tags":[]}),
])
def test_resource_writes_reach_transport(client, service, params):
    result = getattr(client, service).add(**params)
    assert result == {"path": f"/api/{service}", "data": params, "authorized": True}


def test_empty_json_object_is_sent(client):
    assert client._request("POST", "/fixture", {}) == {
        "path": "/fixture", "data": {}, "authorized": True}


def test_search_preserves_query(client):
    query = "a & b / ? + ☀"
    assert client.search.search(query) == {"query": query}


def test_csv_preserves_table_component(client):
    assert client.export.csv("coins & medals") == "coins & medals"


def test_non_json_http_error_is_structured(client):
    for result in (client.health(), client.coins._request("GET")):
        assert result == {"error": {"status": 502, "message": "HTTP request failed"}}
