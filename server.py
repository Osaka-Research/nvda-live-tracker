#!/usr/bin/env python3
"""Serves the NVDA tracker frontend and proxies Yahoo Finance so the
browser never needs a key or has to fight Yahoo's CORS policy."""

import json
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

STATIC_DIR = Path(__file__).parent / "static"
YAHOO_URL = "https://query1.finance.yahoo.com/v8/finance/chart/NVDA?interval=1m&range=1d"


def fetch_quote():
    req = urllib.request.Request(YAHOO_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.load(resp)
    meta = data["chart"]["result"][0]["meta"]
    price = meta["regularMarketPrice"]
    prev_close = meta["previousClose"]
    change = price - prev_close
    change_pct = (change / prev_close) * 100
    return {
        "symbol": meta["symbol"],
        "price": price,
        "prevClose": prev_close,
        "change": round(change, 2),
        "changePct": round(change_pct, 2),
        "dayHigh": meta.get("regularMarketDayHigh"),
        "dayLow": meta.get("regularMarketDayLow"),
        "volume": meta.get("regularMarketVolume"),
        "currency": meta.get("currency"),
        "asOf": meta.get("regularMarketTime"),
    }


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass  # keep the terminal quiet

    def do_GET(self):
        if self.path == "/api/quote":
            try:
                quote = fetch_quote()
                body = json.dumps(quote).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)
            except Exception as exc:
                body = json.dumps({"error": str(exc)}).encode()
                self.send_response(502)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(body)
            return

        # static file serving
        rel = self.path.lstrip("/") or "index.html"
        file_path = (STATIC_DIR / rel).resolve()
        if STATIC_DIR not in file_path.parents and file_path != STATIC_DIR:
            self.send_error(403)
            return
        if not file_path.is_file():
            self.send_error(404)
            return
        content_type = {
            ".html": "text/html",
            ".css": "text/css",
            ".js": "application/javascript",
        }.get(file_path.suffix, "application/octet-stream")
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.end_headers()
        self.wfile.write(file_path.read_bytes())


if __name__ == "__main__":
    port = 8765
    print(f"NVDA tracker running at http://localhost:{port}")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
