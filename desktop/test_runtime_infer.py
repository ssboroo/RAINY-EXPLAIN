import json
import unittest
from pathlib import Path
from unittest.mock import patch

import local_runtime as rt


class InferCrash(unittest.TestCase):
    def test_keeps_json_when_llama_crashes_after_writing(self):
        def crash_after_json(cmd, cwd, check, timeout=1800, logname="render.log", output=None):
            output.write(b'{"scenes":[{"effect":"coffee"}]}')
            output.flush()
            raise RuntimeError("llama-completion (3221226356) heap")

        with patch.object(rt, "execute", side_effect=crash_after_json), \
             patch.object(rt, "selected_model", return_value=Path("qwen.gguf")), \
             patch.object(rt, "local_ready", return_value=True), \
             patch.object(rt, "llama_binary", return_value=Path("llama-completion")):
            data = rt.infer("Кофе", {"type": "object"}, lambda: None)
        self.assertEqual(data["scenes"][0]["effect"], "coffee")

    def test_retries_once_when_crash_leaves_no_json(self):
        calls = {"n": 0}

        def flake(cmd, cwd, check, timeout=1800, logname="render.log", output=None):
            calls["n"] += 1
            if calls["n"] == 1:
                raise RuntimeError("llama-completion (3221226356) heap")
            output.write(json.dumps({"ok": True}).encode())
            output.flush()

        with patch.object(rt, "execute", side_effect=flake), \
             patch.object(rt, "selected_model", return_value=Path("qwen.gguf")), \
             patch.object(rt, "local_ready", return_value=True), \
             patch.object(rt, "llama_binary", return_value=Path("llama-completion")):
            data = rt.infer("Кофе", {"type": "object"}, lambda: None)
        self.assertEqual(calls["n"], 2)
        self.assertTrue(data["ok"])
