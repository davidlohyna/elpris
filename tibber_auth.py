#!/usr/bin/env python3
"""One-shot Tibber Data API login.

Listens on localhost:5001/callback, opens the authorize URL in your browser,
catches the redirect and exchanges the code immediately, so the code can't
expire or get copied wrong. Reads CLIENT_ID and CLIENT_SECRET from .env.
"""
import json
import secrets
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

REDIRECT_URI = "http://localhost:5001/callback"
SCOPE = "openid profile email offline_access data-api-user-read data-api-homes-read data-api-prices-read"


def load_env(path=".env"):
    env = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    return env


env = load_env()
CLIENT_ID, CLIENT_SECRET = env["CLIENT_ID"], env["CLIENT_SECRET"]
STATE = secrets.token_urlsafe(16)
result = {}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        if url.path != "/callback":
            self.send_response(404)
            self.end_headers()
            return
        q = urllib.parse.parse_qs(url.query)
        result.update({k: v[0] for k, v in q.items()})
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"Got it, you can close this tab and go back to the terminal.")

    def log_message(self, *args):
        pass


def exchange(code):
    body = urllib.parse.urlencode({
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": REDIRECT_URI,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
    }).encode()
    req = urllib.request.Request(
        "https://thewall.tibber.com/connect/token",
        data=body,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


auth_url = "https://thewall.tibber.com/connect/authorize?" + urllib.parse.urlencode({
    "response_type": "code",
    "client_id": CLIENT_ID,
    "redirect_uri": REDIRECT_URI,
    "scope": SCOPE,
    "state": STATE,
}, quote_via=urllib.parse.quote)

server = HTTPServer(("localhost", 5001), Handler)
print("Opening browser. If it doesn't open, visit:\n" + auth_url + "\n")
webbrowser.open(auth_url)
while "code" not in result and "error" not in result:
    server.handle_request()

if "error" in result:
    print("Authorize step failed:", result)
elif result.get("state") != STATE:
    print("State mismatch, ignoring this redirect.")
else:
    status, text = exchange(result["code"])
    print("Token endpoint HTTP", status)
    try:
        print(json.dumps(json.loads(text), indent=2))
    except ValueError:
        print(text)
