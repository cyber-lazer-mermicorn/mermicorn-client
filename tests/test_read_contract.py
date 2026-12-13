#!/usr/bin/env python3
"""Independent local HTTP acceptance checks for the real collection/CSV paths."""
import json
import os
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

sys.path.insert(0, os.getcwd())
from mermicorn_client import MermicornClient


class Server(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        mode, _, endpoint = urlsplit(self.path).path[1:].partition('/')
        resource = endpoint.rsplit('/', 1)[-1]
        csv = endpoint.startswith('api/export/csv/')
        status, kind, body = 200, 'application/json', b''
        if self.headers.get('X-API-Key') != 'fixture-key':
            status, body = 401, b'{"error":"fixture auth"}'
        elif mode == 'unavailable':
            status, kind, body = 503, 'text/plain', b'not available'
        elif mode == 'forbidden':
            status, body = 403, b'{"detail":"forbidden"}'
        elif mode == 'invalid-utf8':
            kind, body = 'text/csv', b'\xff'
        elif mode == 'malformed':
            body = b'{invalid'
        elif mode == 'wrong-shape':
            body = json.dumps({resource: 'not a list'}).encode()
        elif mode == 'missing':
            body = b'{"unexpected":[]}'
        elif mode == 'error-envelope':
            body = json.dumps({resource: [], 'error': 'failed'}).encode()
        elif csv:
            kind, body = 'text/csv', b'id,name\n1,fixture\n' if mode == 'nonempty' else b''
        elif mode == 'nonempty':
            body = json.dumps({resource: [{'id': 1}]}).encode()
        else:
            body = json.dumps({resource: []}).encode()
        self.send_response(status)
        self.send_header('Content-Type', kind)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class ReadContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), Server)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=3)

    def client(self, mode):
        return MermicornClient(api_url=f'http://127.0.0.1:{self.server.server_port}/{mode}', api_key='fixture-key')

    def expect_error(self, call, status=None):
        with self.assertRaises(RuntimeError) as observed:
            call()
        err = observed.exception
        self.assertEqual(type(err).__name__, 'MermicornReadError')
        self.assertEqual(err.status, status)
        self.assertNotIn('fixture-key', str(err))

    def test_nonempty_collection(self):
        for resource in ('coins', 'vehicles', 'deals', 'champions', 'products', 'teams'):
            with self.subTest(resource=resource):
                self.assertEqual(getattr(self.client('nonempty'), resource).list(), [{'id': 1}])

    def test_empty_collection(self):
        for resource in ('coins', 'vehicles', 'deals', 'champions', 'products', 'teams'):
            with self.subTest(resource=resource):
                self.assertEqual(getattr(self.client('empty'), resource).list(), [])

    def test_resource_unavailable(self):
        self.expect_error(self.client('unavailable').coins.list, 503)

    def test_team_forbidden(self):
        self.expect_error(self.client('forbidden').teams.list, 403)

    def test_resource_json_http_error(self):
        self.expect_error(self.client('forbidden').products.list, 403)

    def test_team_unavailable(self):
        self.expect_error(self.client('unavailable').teams.list, 503)

    def test_missing_collection(self):
        self.expect_error(self.client('missing').deals.list)

    def test_wrong_collection_type(self):
        self.expect_error(self.client('wrong-shape').vehicles.list)

    def test_malformed_team_response(self):
        self.expect_error(self.client('malformed').teams.list)

    def test_error_envelope_not_empty(self):
        self.expect_error(self.client('error-envelope').champions.list)

    def test_csv_empty(self):
        self.assertEqual(self.client('empty').export.csv('coins'), '')

    def test_csv_nonempty(self):
        self.assertEqual(self.client('nonempty').export.csv('coins'), 'id,name\n1,fixture\n')

    def test_csv_http_failure(self):
        self.expect_error(lambda: self.client('unavailable').export.csv('coins'), 503)

    def test_csv_invalid_encoding(self):
        self.expect_error(lambda: self.client('invalid-utf8').export.csv('coins'))

    def test_raw_error_envelope_unchanged(self):
        self.assertEqual(self.client('unavailable').coins._request('GET'), {'error': {'status': 503, 'message': 'HTTP request failed'}})


if __name__ == '__main__':
    unittest.main(verbosity=2)
