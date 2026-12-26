from unittest.mock import patch
import tempfile, unittest, secrets
from pathlib import Path
from fastapi.testclient import TestClient
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from billing import server as s
from billing.test_wire import Fake
from serial6 import verify, machine_code


class FakeGoogle:
    def __init__(self, verified=True, email="buyer@gmail.com"):
        self.verified = verified
        self.email = email
        self.codes = []

    def authorize_url(self, state):
        return "https://accounts.google.com/o/oauth2/v2/auth?state=" + state

    def profile(self, code):
        self.codes.append(code)
        if code != "good-code":
            raise ValueError("bad code")
        if not self.verified:
            raise ValueError("unverified")
        return dict(email=self.email, name="Buyer", sub="google-sub-1")


class GoogleFlow(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(s.os.environ, WIRE_SALES_ENABLED="true"))
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.key = Ed25519PrivateKey.generate()
        self.api = Fake()
        self.google = FakeGoogle()
        self.device = machine_code(b"laptop")
        self.desk = s.store = s.Store(
            Path(temp.name), self.key, self.api, 0,
            {1: 39000, 6: 199000, 12: 349000},
            "https://license.example.org", "", self.google, "https://explain.example.org",
        )
        self.client = TestClient(s.app, base_url="https://license.example.org")
        self.addCleanup(self.client.close)

    def start_oauth(self, **params):
        response = self.client.get("/auth/google", params=params, follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        location = response.headers["location"]
        self.assertIn("accounts.google.com", location)
        return location.split("state=", 1)[1]

    def finish(self, state, code="good-code"):
        return self.client.get("/auth/google/callback", params=dict(code=code, state=state), follow_redirects=False)

    def sign_in(self):
        state = self.start_oauth(return_to="https://license.example.org/account")
        response = self.finish(state)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["location"], "https://license.example.org/account")
        self.assertIn("rainy_session", response.cookies)
        return response.cookies["rainy_session"]

    def test_rejects_bad_state_and_unverified_email(self):
        bad = self.finish("missing-state")
        self.assertEqual(bad.status_code, 401)
        state = self.start_oauth()
        self.google.verified = False
        denied = self.finish(state)
        self.assertEqual(denied.status_code, 403)
        self.assertIsNone(self.client.get("/v6/account").json().get("email"))
        self.assertEqual(self.client.get("/v6/account").status_code, 401)

    def test_purchase_registers_license_under_gmail(self):
        token = self.sign_in()
        account = self.client.get("/v6/account", headers={"Authorization": "Bearer " + token}).json()
        self.assertEqual(account["email"], "buyer@gmail.com")
        self.assertEqual(account["licenses"], [])
        claim = secrets.token_hex(32)
        started = self.client.post(
            "/v6/start",
            json=dict(device=self.device, claim=claim, months=1, amount=39000),
            headers={"Authorization": "Bearer " + token},
        )
        self.assertEqual(started.status_code, 200)
        order = self.desk.find("claim", s.digest(claim))
        self.assertEqual(order["email"], "buyer@gmail.com")
        self.api.orders[order["intent"]]["status"] = "succeeded"
        status = self.client.post("/v6/status", json=dict(claim=claim)).json()
        self.assertEqual(status["state"], "active")
        serial = status["serial"]
        info = verify(serial, self.key.public_key().public_bytes_raw(), self.device)
        self.assertEqual(info["months"], 1)
        account = self.client.get("/v6/account", cookies={"rainy_session": token}).json()
        self.assertEqual(account["email"], "buyer@gmail.com")
        self.assertEqual(account["plan"], "1 сар")
        self.assertEqual(account["licenses"][0]["serial"], serial)
        synced = self.client.post(
            "/v6/sync",
            json=dict(device=self.device),
            headers={"Authorization": "Bearer " + token},
        ).json()
        self.assertEqual(synced["serial"], serial)
        other = self.client.post(
            "/v6/sync",
            json=dict(device=machine_code(b"other-pc")),
            headers={"Authorization": "Bearer " + token},
        ).json()
        self.assertIsNone(other["serial"])
        self.assertTrue(other["other_device"])

    def test_start_requires_google_when_configured(self):
        claim = secrets.token_hex(32)
        response = self.client.post("/v6/start", json=dict(device=self.device, claim=claim, months=6, amount=199000))
        self.assertEqual(response.status_code, 401)
        self.assertFalse(self.api.orders)

    def test_desktop_handoff_returns_session(self):
        nonce = "ab" * 16
        state = self.start_oauth(port=8765, nonce=nonce)
        response = self.finish(state)
        self.assertEqual(response.status_code, 302)
        location = response.headers["location"]
        self.assertTrue(location.startswith("http://127.0.0.1:8765/rainy-auth?code="))
        code = location.split("code=", 1)[1]
        handed = self.client.post("/auth/handoff", json=dict(code=code, nonce=nonce)).json()
        self.assertEqual(handed["email"], "buyer@gmail.com")
        self.assertEqual(self.client.get("/v6/account", headers={"Authorization": "Bearer " + handed["token"]}).json()["email"], "buyer@gmail.com")
        again = self.client.post("/auth/handoff", json=dict(code=code, nonce=nonce))
        self.assertEqual(again.status_code, 401)

    def test_web_handoff_redirect(self):
        state = self.start_oauth(return_to="https://explain.example.org/")
        response = self.finish(state)
        self.assertEqual(response.status_code, 302)
        location = response.headers["location"]
        self.assertTrue(location.startswith("https://explain.example.org/?handoff="))
        code = location.split("handoff=", 1)[1]
        handed = self.client.post("/auth/handoff", json=dict(code=code)).json()
        self.assertEqual(handed["email"], "buyer@gmail.com")
