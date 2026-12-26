import unittest

from creative_engine import heuristic_plan
from frames import plan, subjects
from mongolian import latin_to_cyrillic, quantity_of, understand, year_of


class MongolianUnderstanding(unittest.TestCase):
    def test_latinized_mongolian(self):
        self.assertIn("сайн", latin_to_cyrillic("sain baina uu"))
        understood = understand("Латин", "shine app tataj avaarai", 1, 3)
        self.assertEqual(understood["effect"], "action")
        self.assertIn("апп", understood["text"])

    def test_year_is_not_a_metric(self):
        self.assertEqual(year_of("1206 онд Их Монгол Улс байгуулагдсан."), "1206")
        self.assertEqual(quantity_of("1206 онд Их Монгол Улс байгуулагдсан."), "")
        planned = heuristic_plan("Түүх", ["1206 онд Их Монгол Улс байгуулагдсан."])
        self.assertEqual(planned[0]["layout"], "timeline")
        self.assertNotEqual(planned[0]["effect"], "chart")
        self.assertEqual(plan("Түүх", "1206 онд Их Монгол Улс байгуулагдсан.", 1, 3), "flow")

    def test_percent_stays_metric(self):
        self.assertEqual(quantity_of("Шинэ харилцагч 26%-иар өссөн."), "26%")
        planned = heuristic_plan("KPI", ["Шинэ харилцагч 26%-иар өссөн."])
        self.assertEqual(planned[0]["effect"], "chart")
        self.assertEqual(planned[0]["title"], "26%")

    def test_diverse_prompts(self):
        cases = [
            ("Бизнес", "Борлуулалт 1.8 сая төгрөгт хүрлээ.", "chart"),
            ("Технологи", "Манай платформ даалгаврыг нэг апп-д нэгтгэнэ.", "phone"),
            ("Шинжлэх", "Эхлээд ус орж, дараа нь глюкоз үүснэ.", "flow"),
            ("Өгүүлэмж", "Үүрээр малчин өрхийн гэрээс утаа суунаглана.", "particles"),
            ("Харьцуулалт", "Өмнө нь гараар, харин одоо автоматаар шинэчлэгдэнэ.", "product"),
        ]
        for title, line, effect in cases:
            with self.subTest(line=line):
                self.assertEqual(understand(title, line, 1, 3)["effect"], effect)

    def test_coffee_subject_kept(self):
        self.assertEqual(subjects("кофе")[0], "coffee")
        self.assertEqual(heuristic_plan("Кофе", ["Шинэхэн кофе."])[0]["effect"], "coffee")


if __name__ == "__main__":
    unittest.main()
