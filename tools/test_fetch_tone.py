import io
import unittest
import urllib.error
from unittest.mock import patch

import fetch_tone


class FetchTone(unittest.TestCase):
    def test_retries_transient_github_errors(self):
        calls = {"n": 0}

        class Response:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self, limit=None):
                return b"Permission is hereby granted"

        def fake_urlopen(url, timeout=40):
            calls["n"] += 1
            if calls["n"] < 3:
                raise urllib.error.HTTPError(url, 503, "Backend.max_conn reached", hdrs=None, fp=io.BytesIO())
            return Response()

        with patch("fetch_tone.urllib.request.urlopen", side_effect=fake_urlopen), \
             patch("fetch_tone.time.sleep"):
            data = fetch_tone.fetch("https://example.test/LICENSE", 40)
        self.assertEqual(calls["n"], 3)
        self.assertIn(b"Permission is hereby granted", data)
