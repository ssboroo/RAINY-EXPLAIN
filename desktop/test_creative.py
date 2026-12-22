import json
import tempfile
import unittest
from pathlib import Path

from timeline_model import build_timeline, track_rows, to_json
from creative_engine import heuristic_plan, validate_plan, export_canvas_html, engine_status

class TestCreativeEngine(unittest.TestCase):
    def test_timeline(self):
        clips=build_timeline(["Нээлт", "Сүүлчийн хэсэг"],{0:"image.png"},{1:"dub.wav"})
        self.assertEqual(len(clips),2)
        self.assertEqual(clips[1].start,4)
        self.assertEqual(clips[0].visual,"image")
        self.assertEqual(len(track_rows(clips,"background.mp3")),4)
        self.assertEqual(json.loads(to_json(clips))["fps"],30)

    def test_invalid(self):
        with self.assertRaises(ValueError):build_timeline([])
        with self.assertRaises(ValueError):build_timeline(["scene"],seconds_per_scene=-1)
        with self.assertRaises(ValueError):validate_plan({"scenes":[]},1)

    def test_offline_canvas(self):
        with tempfile.TemporaryDirectory() as directory:
            outfile=Path(directory)/"video.html"
            export_canvas_html(outfile,"Кофе",["Сайн байна уу?"])
            html=outfile.read_text(encoding="utf8")
            self.assertIn("Сайн байна уу?",html)
            self.assertIn("<canvas",html)
            self.assertNotIn("__RAINY_SCENES__",html)
            self.assertNotIn("https://",html)
        self.assertTrue(engine_status()["canvas"])

    def test_plan_security(self):
        result=validate_plan({"scenes":[{
            "title":"<script>alert(1)</script>",
            "subtitle":"текст","effect":"unknown","accent":"not-a-color"
        }]},1)
        self.assertEqual(result[0]["effect"],"particles")
        self.assertEqual(result[0]["accent"],"#72f0d2")
        self.assertEqual(len(heuristic_plan("тест",["a","b"])),2)

if __name__=="__main__":
    unittest.main()
