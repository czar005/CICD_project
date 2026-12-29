"""Small training API. All prices are integer rubles."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit


def response(path, rate, release):
    url = urlsplit(path)
    if url.path == "/healthz":
        return 200, {"status": "ok", "release": release}
    if url.path != "/quote":
        return 404, {"error": "unknown route"}
    weights = parse_qs(url.query, keep_blank_values=True).get("kg", [])
    if len(weights) != 1 or weights[0] not in {str(n) for n in range(1, 51)}:
        return 400, {"error": "kg must be an integer from 1 to 50"}
    if rate == "offline":
        return 503, {"error": "tariff unavailable", "release": release}
    return 200, {"cost_rub": 200 + int(rate) * int(weights[0]), "release": release}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, payload = response(self.path, os.getenv("RATE", "30"), os.getenv("RELEASE", "dev"))
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    ThreadingHTTPServer((os.getenv("HOST", "127.0.0.1"), 8080), Handler).serve_forever()
