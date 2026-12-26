import io
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from creative_engine import canvas_frames, engine_status, timeline
from interchange import external_render, projects
from templates import apply
from workspace import fresh, normalize


class CodeEngines(unittest.TestCase):
    def test_missing_optional_engine_has_clear_error(self):
        doc = fresh("Кофе", ["Шинэхэн кофе."])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(ValueError) as raised:
                external_render("not-an-engine", root / "out.mp4", doc, (root, [30]), lambda: None, lambda n: None)
            self.assertTrue(str(raised.exception))

    def test_html_engines_keep_mongolian_and_timing(self):
        doc = normalize(apply("tech-saas"))
        lengths = [36] * len(doc["scenes"])
        source = projects(doc, lengths)
        for name in ("HyperFrames/index.html", "GiveMotion/index.html"):
            html = source[name]
            self.assertIn('lang="mn"', html)
            self.assertIn("Noto Sans", html)
            self.assertIn("overflow-wrap:anywhere", html)
            for line in doc["scenes"]:
                self.assertIn(line["subtitle"], html)
            self.assertIn('data-duration="1.2"', html)
        self.assertIn("Manim", source["README.txt"])
        self.assertIn("@motion-canvas/2d", source["MotionCanvas/src/scene.ts"])
        self.assertIn("Багууд өдөр бүр", source["Code2Video/storyboard.json"])
        self.assertIn("Ажлын урсгалаа нэг дор", source["timeline.json"])

    def test_canvas_and_motion_canvas_render_mongolian_frames(self):
        lines = ["Шинэхэн кофе.", "Хямдрал 20%."]
        movie = timeline("Кофе", lines, size=(640, 360), lengths=[10, 10])
        for motion in (False, True):
            with self.subTest(motion=motion):
                with canvas_frames(movie, motion=motion) as frame:
                    first, last = frame(0), frame(15)
                self.assertEqual(first[:8], b"\x89PNG\r\n\x1a\n")
                self.assertNotEqual(first, last)
                with Image.open(io.BytesIO(last)) as image:
                    self.assertEqual(image.size, (640, 360))
                    low, high = image.convert("L").getextrema()
                    self.assertGreater(high - low, 30)

    def test_engine_status_reports_optional_tools(self):
        status = engine_status()
        for key in ("canvas", "motion-canvas", "manim", "hyperframes", "givemotion", "code2video"):
            self.assertIn(key, status)
            self.assertIsInstance(status[key], bool)


if __name__ == "__main__":
    unittest.main()
