import io
import unittest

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


if __name__ == "__main__":
    unittest.main()
