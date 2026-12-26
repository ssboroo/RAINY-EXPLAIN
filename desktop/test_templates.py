import io
import unittest
from pathlib import Path

from PIL import Image

from creative_engine import canvas_frames, timeline
from interchange import projects
from templates import CATALOG, apply, catalog
from workspace import normalize


class ReadyTemplates(unittest.TestCase):
    def test_catalog_covers_required_formats(self):
        rows = catalog()
        ids = {row["id"] for row in rows}
        for needed in ("tech-saas", "business-kpi", "history-timeline", "science-process",
                       "education-lesson", "comparison", "story-editorial",
                       "vertical-short", "widescreen-brief"):
            self.assertIn(needed, ids)
        self.assertGreaterEqual(len(rows), 16)
        self.assertTrue(any(row["size"] == [1080, 1920] for row in rows))
        self.assertTrue(any(row["size"][0] > row["size"][1] for row in rows))
        adapted = [row for row in rows if row["license"] in ("MIT", "BSD-3-Clause")]
        self.assertGreaterEqual(len(adapted), 6)
        self.assertTrue(all(row["url"].startswith("https://github.com/") for row in adapted))

    def test_apply_and_normalize(self):
        for item in CATALOG:
            with self.subTest(item=item["id"]):
                doc = normalize(apply(item["id"]))
                self.assertEqual(doc["title"], item["title"])
                self.assertEqual(doc["size"], item["size"])
                self.assertEqual(doc["template"], item["id"])
                self.assertEqual([s["subtitle"] for s in doc["scenes"]], item["lines"])
                self.assertTrue(all(s["layout"] for s in doc["scenes"]))
                self.assertTrue(all(any("\u0400" <= ch <= "\u04ff" for ch in s["subtitle"]) for s in doc["scenes"]))
                for scene in doc["scenes"]:
                    if scene.get("layout") == "metric" and scene.get("metric"):
                        self.assertNotEqual(scene["title"], scene["metric"])
                        self.assertTrue(any("\u0400" <= ch <= "\u04ff" for ch in scene["title"]))

    def test_canvas_preview_and_engine_projects(self):
        doc = normalize(apply("history-timeline"))
        movie = timeline(doc["title"], [s["subtitle"] for s in doc["scenes"]], doc["scenes"],
                         lengths=[12] * len(doc["scenes"]), size=(640, 360))
        self.assertEqual(movie["scenes"][0]["layout"], "timeline")
        with canvas_frames(movie) as frame:
            png = frame(6)
        with Image.open(io.BytesIO(png)) as image:
            self.assertEqual(image.size, (640, 360))
            extrema = image.convert("L").getextrema()
            self.assertGreater(extrema[1] - extrema[0], 40)
        source = projects(doc, [30] * len(doc["scenes"]))
        html = source["HyperFrames/index.html"]
        self.assertIn("1206", html)
        self.assertIn("Их Монгол", html)
        self.assertIn("Noto Sans", html)
        self.assertNotIn("https://", html)
        atom = projects(normalize(apply("blindtech-atom")), [24, 24, 24])["GiveMotion/index.html"]
        self.assertIn("Натрийн атом", atom)
        self.assertIn("электрон", atom)

    def test_liquid_kpi_and_bars_render(self):
        liquid = normalize(apply("shutter-liquid-kpi"))
        self.assertEqual(liquid["recipe"], "liquid-fill")
        self.assertNotEqual(liquid["scenes"][0]["title"], liquid["scenes"][0]["metric"])
        movie = timeline(liquid["title"], [s["subtitle"] for s in liquid["scenes"]], liquid["scenes"],
                         lengths=[12] * len(liquid["scenes"]), size=(640, 360))
        with canvas_frames(movie) as frame:
            png = frame(8)
        with Image.open(io.BytesIO(png)) as image:
            self.assertEqual(image.size, (640, 360))
            self.assertGreater(image.convert("L").getextrema()[1] - image.convert("L").getextrema()[0], 40)
        bars = normalize(apply("blindtech-bars"))
        self.assertEqual(bars["recipe"], "bars-3d")
        self.assertTrue(all(scene["title"] != scene["metric"] for scene in bars["scenes"]))
        chart = timeline(bars["title"], [s["subtitle"] for s in bars["scenes"]], bars["scenes"],
                         lengths=[12] * len(bars["scenes"]), size=(640, 360))
        with canvas_frames(chart) as frame:
            drawn = frame(10)
        with canvas_frames(timeline("KPI", ["Өсөлт 38%"], lengths=[12], size=(640, 360))) as frame:
            ring = frame(10)
        self.assertNotEqual(drawn, ring)
        with canvas_frames(chart, motion=True) as frame:
            motion = frame(10)
        with Image.open(io.BytesIO(motion)) as image:
            self.assertEqual(image.size, (640, 360))

    def test_recipe_layouts_look_different(self):
        frames = {}
        for template_id in ("blindtech-bars", "story-editorial", "shutter-liquid-kpi", "tech-saas", "blindtech-atom"):
            doc = normalize(apply(template_id))
            movie = timeline(doc["title"], [s["subtitle"] for s in doc["scenes"]], doc["scenes"],
                             lengths=[10] * len(doc["scenes"]), size=(640, 360))
            with canvas_frames(movie) as frame:
                frames[template_id] = frame(7)
            source = projects(doc, [20] * len(doc["scenes"]))
            self.assertIn(doc["recipe"], source["HyperFrames/index.html"])
            self.assertIn("ThreeDScene", source["Manim/rainy.py"] if "Manim/rainy.py" in source else Path("desktop/lesson.py").read_text(encoding="utf8"))
        ids = list(frames)
        for left, right in zip(ids, ids[1:]):
            self.assertNotEqual(frames[left], frames[right])
        self.assertIn("begin_ambient_camera_rotation", Path("desktop/lesson.py").read_text(encoding="utf8"))
        self.assertIn("recipe", Path("desktop/motion-render.js").read_text(encoding="utf8"))


if __name__ == "__main__":
    unittest.main()
