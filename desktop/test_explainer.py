import json
import os
import tempfile
import unittest
from pathlib import Path

from director_ai import compact_prompt, plan_film
from film import build_film, list_categories, list_styles, readcheck, write_scene
from mn_voice import VOICES
import model_manager


ROOT = Path(__file__).resolve().parents[1]


class ExplainerStudio(unittest.TestCase):
    def test_all_133_styles_and_eight_categories(self):
        styles = list_styles()
        self.assertEqual(len(styles), 133)
        self.assertEqual(len({item["id"] for item in styles}), 133)
        categories = list_categories()
        self.assertEqual(len(categories), 8)
        self.assertTrue(all(item["card"] for item in styles))
        self.assertTrue((ROOT / "desktop" / "explainer" / "core" / "runtime" / "stage.js").is_file())
        self.assertTrue((ROOT / "desktop" / "explainer" / "styles" / "kurzgesagt-cosmos" / "demo" / "index.html").is_file())

    def test_qwen_17b_is_default_recommended(self):
        recommended = [item["id"] for item in model_manager.CATALOG if item["recommended"]]
        self.assertEqual(recommended, ["qwen3-1.7b"])
        self.assertEqual([item["id"] for item in model_manager.CATALOG], ["qwen3-0.6b", "qwen3-1.7b", "qwen3-4b"])

    def test_template_guided_prompt_is_compact_json(self):
        prompt = compact_prompt("Фотосинтез", "", "auto", [item["id"] for item in list_styles()])
        self.assertIn("JSON only", prompt)
        self.assertIn("No HTML", prompt)
        self.assertIn("kurzgesagt-cosmos", prompt)
        plan = plan_film("Сансар дахь гэрэл", "", "auto")
        self.assertEqual(plan["style"]["id"], "kurzgesagt-cosmos")
        self.assertGreaterEqual(len(plan["lines"]), 3)
        switched = plan_film("Сансар дахь гэрэл", "Нэг.\nХоёр.\nГурав.", "vox-halftone")
        self.assertEqual(switched["style"]["id"], "vox-halftone")

    def test_style_switch_preview_contract(self):
        styles = {item["id"]: item for item in list_styles()}
        with tempfile.TemporaryDirectory() as first_dir, tempfile.TemporaryDirectory() as second_dir:
            first = write_scene(first_dir, styles["kurzgesagt-cosmos"], "Гэрэл", ["Нарны гэрэл ургамалд тусна."], "16:9", duration=3)
            second = write_scene(second_dir, styles["vox-halftone"], "Гэрэл", ["Нарны гэрэл ургамалд тусна."], "9:16", duration=3)
            self.assertIn("ExplainerStage", first.read_text(encoding="utf8"))
            self.assertIn("physical-world.js", first.read_text(encoding="utf8"))
            self.assertIn("three-helpers.js", first.read_text(encoding="utf8"))
            self.assertIn("kurzgesagt-cosmos", first.read_text(encoding="utf8"))
            self.assertIn("vox-halftone", second.read_text(encoding="utf8"))
            report = readcheck(first, aspect="16:9", samples=4)
            self.assertTrue(report["passed"], report)

    def test_mongolian_film_export(self):
        os.environ["RAINY_TEST_TONE"] = "1"
        self.assertEqual(len(VOICES), 8)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "film.mp4"
            result = build_film("Фотосинтез", "Нарны гэрэл.\nНавч ажиллана.\nХүчилтөрөгч гарна.",
                                "kurzgesagt-cosmos", 2, "16:9", out, fast=True)
            self.assertTrue(out.is_file() and out.stat().st_size > 1000)
            self.assertTrue(out.with_suffix(".srt").is_file())
            self.assertEqual(result["style"], "kurzgesagt-cosmos")

    def test_studio_ui_exposes_gallery_controls(self):
        html = (ROOT / "desktop" / "web" / "index.html").read_text(encoding="utf8")
        js = (ROOT / "desktop" / "web" / "studio.js").read_text(encoding="utf8")
        self.assertIn("133 стиль", html)
        self.assertIn("AI өөрөө сонгох", html)
        self.assertIn("16:9", html)
        self.assertIn("9:16", html)
        self.assertIn("switchStyle", js)
        self.assertIn("categoryBar", html)
        self.assertNotIn("wire.mn", html.lower())
        self.assertNotIn("chooseSymbol", html)


if __name__ == "__main__":
    unittest.main()
