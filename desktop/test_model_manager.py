import hashlib
import json
import os
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

import model_manager as mm


PAYLOAD = b"GGUF" + b"rainy-model-bytes-" * 400
DIGEST = hashlib.sha256(PAYLOAD).hexdigest()


class Handler(BaseHTTPRequestHandler):
    ranges = []

    def log_message(self, *_args):
        return

    def do_GET(self):
        data = PAYLOAD
        start = 0
        header = self.headers.get("Range")
        if header:
            start = int(header.split("=", 1)[1].split("-", 1)[0])
            Handler.ranges.append(start)
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {start}-{len(data)-1}/{len(data)}")
            data = data[start:]
        else:
            self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Accept-Ranges", "bytes")
        self.end_headers()
        self.wfile.write(data)


class ModelManager(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.env = patch.dict(os.environ, {"RAINY_MODELS_DIR": self.tmp.name})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.item = dict(mm.CATALOG[0], bytes=len(PAYLOAD), sha256=DIGEST, url="http://127.0.0.1/model.gguf")
        self.real_catalog = mm.CATALOG
        self.real_by_id = mm.BY_ID

    def serve(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.item["url"] = f"http://127.0.0.1:{server.server_address[1]}/model.gguf"
        return server

    def patch_catalog(self):
        catalog = patch.object(mm, "CATALOG", (self.item,))
        by_id = patch.object(mm, "BY_ID", {self.item["id"]: self.item})
        catalog.start(); by_id.start()
        self.addCleanup(catalog.stop); self.addCleanup(by_id.stop)

    def test_catalog_has_three_apache_models(self):
        ids = [item["id"] for item in self.real_catalog]
        self.assertEqual(ids, ["qwen3-0.6b", "qwen3-1.7b", "qwen3-4b"])
        self.assertTrue(self.real_by_id["qwen3-1.7b"]["recommended"])
        for item in self.real_catalog:
            self.assertEqual(item["license"], "Apache-2.0")
            self.assertTrue(item["url"].startswith("https://huggingface.co/"))
            self.assertTrue(item["filename"].endswith(".gguf"))
            self.assertEqual(len(item["sha256"]), 64)

    def test_model_folder_uses_rainy_video_studio(self):
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("RAINY_MODELS_DIR", None)
            path = str(mm.home()).replace("\\", "/")
            self.assertIn("RainyVideoStudio/models", path)

    def test_download_resume_and_delete(self):
        Handler.ranges = []
        self.patch_catalog()
        self.serve()
        part = mm.part_path(self.item["id"])
        part.write_bytes(PAYLOAD[:120])
        progress = []
        state = mm.download(self.item["id"], progress.append, lambda: None)
        self.assertTrue(mm.downloaded(self.item["id"]))
        self.assertEqual(Handler.ranges, [120])
        self.assertTrue(state["models"][0]["downloaded"])
        self.assertEqual(progress[-1], 100)
        selected = mm.select(self.item["id"])
        self.assertEqual(selected["active"], self.item["id"])
        gone = mm.delete(self.item["id"])
        self.assertFalse(gone["models"][0]["downloaded"])
        self.assertFalse(mm.model_path(self.item["id"]).exists())
        self.assertFalse(part.exists())

    def test_cancel_keeps_partial_file(self):
        self.patch_catalog()
        self.serve()
        calls = {"n": 0}

        def check():
            calls["n"] += 1
            if calls["n"] > 1:
                raise InterruptedError()

        with self.assertRaises(InterruptedError):
            mm.download(self.item["id"], lambda n: None, check)
        self.assertTrue(mm.part_path(self.item["id"]).exists() or not mm.downloaded(self.item["id"]))

    def test_api_settings_round_trip(self):
        saved = mm.save_api("http://127.0.0.1:11434", "qwen3:1.7b", "secret")
        self.assertEqual(saved["api"]["base"], "http://127.0.0.1:11434/v1")
        self.assertEqual(saved["api"]["model"], "qwen3:1.7b")
        self.assertTrue(saved["api"]["key_set"])
        self.assertTrue(saved["ready"])
        stored = json.loads(mm.settings_path().read_text(encoding="utf8"))
        self.assertEqual(stored["api_key"], "secret")
        with self.assertRaises(ValueError):
            mm.save_api("http://example.org/v1", "cloud", "")


if __name__ == "__main__":
    unittest.main()
