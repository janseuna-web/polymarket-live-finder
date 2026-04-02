"""
Polymarket Live Finder - Server
================================
Render-compatible version.
"""

import http.server
import urllib.request
import urllib.error
import urllib.parse
import json
import os
import sys

PORT = int(os.environ.get("PORT", 7331))
GAMMA_API = "https://gamma-api.polymarket.com"
DIR = os.path.dirname(os.path.abspath(__file__))


class Handler(http.server.SimpleHTTPRequestHandler):

    def do_GET(self):
        # ── Proxy Polymarket API ──────────────────────────────────────────────
        if self.path.startswith("/polymarket/"):
            api_path = self.path[len("/polymarket"):]
            url = GAMMA_API + api_path
            try:
                req = urllib.request.Request(
                    url,
                    headers={
                        "User-Agent": "polymarket-live-finder/1.0",
                        "Accept": "application/json",
                    }
                )
                with urllib.request.urlopen(req, timeout=20) as resp:
                    data = resp.read()

                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Cache-Control", "no-cache")
                self.end_headers()
                self.wfile.write(data)
                return

            except urllib.error.HTTPError as e:
                self._send_error(e.code, str(e))
                return
            except urllib.error.URLError as e:
                self._send_error(502, "Cannot reach Polymarket API: " + str(e.reason))
                return
            except Exception as e:
                self._send_error(500, str(e))
                return

        # ── Health check ──────────────────────────────────────────────────────
        if self.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok", "port": PORT}).encode())
            return

        # ── Serve static files ────────────────────────────────────────────────
        if self.path == "/" or self.path == "":
            self.path = "/finder.html"

        super().do_GET()

    def _send_error(self, code, message):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps({"error": message}).encode())

    def log_message(self, fmt, *args):
        if args and "/polymarket/" in str(args[0]):
            status = args[1] if len(args) > 1 else "?"
            print("  [API] " + str(args[0])[:80] + " -> " + str(status))


if __name__ == "__main__":
    os.chdir(DIR)

    print("Polymarket Live Finder running on port " + str(PORT))

    with http.server.HTTPServer(("0.0.0.0", PORT), Handler) as httpd:
        httpd.serve_forever()
