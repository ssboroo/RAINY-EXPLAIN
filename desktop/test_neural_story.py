import io
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from creative_engine import canvas_frames, heuristic_plan, timeline
from engine import DEFAULT_VOICE, RECORD_VOICE, VOICES
from templates import apply
from workspace import normalize


class NeuralAndStory(unittest.TestCase):
    def test_voice_catalog(self):
        self.assertEqual(DEFAULT_VOICE, 0)
        self.assertEqual(VOICES[0], "Rainy · Байгалийн Эмэгтэй (Neural)")
        self.assertEqual(VOICES[1], "Rainy · Байгалийн Эрэгтэй (Neural)")
        self.assertEqual(RECORD_VOICE, 8)
        self.assertTrue(all(name.startswith("Rainy") for name in VOICES[:8]))

    def test_neural_falls_back_when_edge_fails(self):
        import neural
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "fallback.wav"
            with patch.object(neural, "_edge_wav", side_effect=RuntimeError("offline")):
                if not neural.ready(0):
                    self.skipTest("Rainy voice pack is not staged")
                source = neural.synthesize("Сайн байна уу.", 0, dest)
            self.assertEqual(source, "rainy")
            with wave.open(str(dest)) as wav:
                self.assertGreater(wav.getnframes(), 1000)

    def test_neural_voice_when_online(self):
        import neural
        if not neural.neural_ready():
            self.skipTest("edge-tts is not installed")
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "yesui.wav"
            try:
                neural._edge_wav("Сайн байна уу.", "mn-MN-YesuiNeural", dest)
            except Exception as exc:
                self.skipTest("Neural voice service unavailable: " + str(exc))
            with wave.open(str(dest)) as wav:
                self.assertEqual(wav.getnchannels(), 1)
                self.assertGreater(wav.getnframes(), 1000)

    def test_story_keywords_respect_word_boundaries(self):
        import json
        import subprocess
        script = (
            "const fs=require('fs');"
            "global.window=global;"
            "eval(fs.readFileSync('desktop/web/story_scene.js','utf8'));"
            "const s=StoryScene.subjectOf;"
            "console.log(JSON.stringify({"
            "ger:s('Гэр талд байна'),"
            "light:s('Хотын гэрэл аслаа'),"
            "sky:s('Тэнгэр цэлмэг байна'),"
            "plane:s('Цаасан онгоц уулын дээгүүр нислээ.')"
            "}));"
        )
        result = json.loads(subprocess.check_output(["node", "-e", script], cwd=Path(__file__).resolve().parents[1], text=True))
        self.assertEqual(result, {"ger": "ger", "light": "city", "sky": "plane", "plane": "plane"})

    def test_plane_prompt_uses_parallax_story(self):
        plan = heuristic_plan("Нислэг", ["Цаасан онгоц уулын дээгүүр нислээ."])
        self.assertEqual(plan[0]["recipe"], "story-parallax")
        doc = normalize(apply("story-parallax"))
        movie = timeline(doc["title"], [s["subtitle"] for s in doc["scenes"]], doc["scenes"],
                         lengths=[12] * len(doc["scenes"]), size=(1280, 720))
        with canvas_frames(movie) as frame:
            png = frame(8)
        with Image.open(io.BytesIO(png)) as image:
            self.assertEqual(image.size, (1280, 720))
            low, high = image.convert("L").getextrema()
            self.assertGreater(high - low, 40)

    def test_webgl_scenes_are_not_black(self):
        for template_id in ("world-globe", "science-orbit", "product-glass"):
            doc = normalize(apply(template_id))
            movie = timeline(doc["title"], [s["subtitle"] for s in doc["scenes"]], doc["scenes"],
                             lengths=[10] * len(doc["scenes"]), size=(640, 360))
            with canvas_frames(movie) as frame:
                png = frame(6)
            with Image.open(io.BytesIO(png)) as image:
                low, high = image.convert("L").getextrema()
                self.assertGreater(high, 30)
                self.assertGreater(high - low, 20)


if __name__ == "__main__":
    unittest.main()
