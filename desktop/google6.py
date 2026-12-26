"""Google sign-in for the desktop app. The browser returns to a local loopback port."""
import json, secrets, threading, urllib.parse, urllib.request, webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from licensing6 import directory, check
from serial6 import pc, save


def account_path():
    return directory() / "account.json"


def load_account():
    path = account_path()
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text("utf8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def save_account(data):
    save(account_path(), json.dumps(data).encode())


def request(origin, path, payload=None, token=""):
    if not origin.startswith("https://"):
        raise ValueError("Server")
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(
        origin + path,
        json.dumps(payload).encode() if payload is not None else None,
        headers,
    )
    with urllib.request.urlopen(req, timeout=20) as response:
        return json.loads(response.read(32768))


def sign_in(origin, timeout=180):
    nonce = secrets.token_hex(16)
    result = {}
    ready = threading.Event()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            query = urllib.parse.parse_qs(parsed.query)
            code = (query.get("code") or [""])[0]
            if parsed.path != "/rainy-auth" or not code:
                self.send_response(400)
                self.end_headers()
                return
            result["code"] = code
            body = "<meta charset='utf-8'><p>Google нэвтрэлт амжилттай. RAINY EXPLAIN цонх руу буцна уу.</p>".encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            ready.set()

        def log_message(self, *_args):
            return

    server = HTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        webbrowser.open(origin + "/auth/google?" + urllib.parse.urlencode(dict(port=port, nonce=nonce)))
        if not ready.wait(timeout):
            raise TimeoutError("Google нэвтрэлт хүлээгдсэнгүй.")
        data = request(origin, "/auth/handoff", dict(code=result["code"], nonce=nonce))
        save_account(dict(token=data["token"], email=data["email"]))
        return sync(origin)
    finally:
        server.shutdown()
        server.server_close()


def sync(origin):
    account = load_account()
    token = account.get("token") or ""
    if not token:
        raise ValueError("Google-ээр нэвтэрнэ үү.")
    data = request(origin, "/v6/sync", dict(device=pc()), token)
    account.update(email=data.get("email") or account.get("email"), plan=data.get("plan") or "", until=data.get("until") or "")
    save_account(account)
    if data.get("serial"):
        check(data["serial"])
    return data


def sign_out():
    account_path().unlink(missing_ok=True)


def summary():
    account = load_account()
    return dict(email=account.get("email") or "", plan=account.get("plan") or "", until=account.get("until") or "")
