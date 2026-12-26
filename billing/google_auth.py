"""Google OAuth 2.0 helpers. Tests replace exchange() and profile()."""
import json, urllib.parse, urllib.request

AUTH = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN = "https://oauth2.googleapis.com/token"
USERINFO = "https://openidconnect.googleapis.com/v1/userinfo"
SCOPE = "openid email profile"


class GoogleAuth:
    def __init__(self, client_id, client_secret, redirect):
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect = redirect

    def authorize_url(self, state):
        query = urllib.parse.urlencode(dict(
            client_id=self.client_id,
            redirect_uri=self.redirect,
            response_type="code",
            scope=SCOPE,
            state=state,
            access_type="online",
            prompt="select_account",
        ))
        return AUTH + "?" + query

    def exchange(self, code):
        body = urllib.parse.urlencode(dict(
            code=code,
            client_id=self.client_id,
            client_secret=self.client_secret,
            redirect_uri=self.redirect,
            grant_type="authorization_code",
        )).encode()
        req = urllib.request.Request(TOKEN, body, {"Content-Type": "application/x-www-form-urlencoded"})
        with urllib.request.urlopen(req, timeout=20) as response:
            data = json.loads(response.read(8192))
        token = data.get("access_token")
        if not token:
            raise ValueError("Google token missing")
        return token

    def profile(self, code):
        token = self.exchange(code)
        req = urllib.request.Request(USERINFO, headers={"Authorization": "Bearer " + token})
        with urllib.request.urlopen(req, timeout=20) as response:
            data = json.loads(response.read(8192))
        email = str(data.get("email") or "").strip().lower()
        verified = data.get("email_verified")
        if verified not in (True, "true", "True", 1, "1"):
            raise ValueError("unverified")
        if "@" not in email or len(email) > 254:
            raise ValueError("email")
        return dict(email=email, name=str(data.get("name") or "")[:120], sub=str(data.get("sub") or "")[:64])
