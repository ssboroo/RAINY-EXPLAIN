import unittest
from motion_kit import anticipate, caption_window, kinetic_progress, spring


class MotionKit(unittest.TestCase):
    def test_spring_settles_near_one(self):
        self.assertLess(spring(0), 0.2)
        self.assertGreater(spring(0.35), 0.8)

    def test_progress_and_captions(self):
        self.assertEqual(kinetic_progress(0, 30), 0)
        self.assertEqual(kinetic_progress(29, 30), 1)
        start, end = caption_window(1.0, 2.0)
        self.assertLess(start, 1.0)
        self.assertGreater(end, 3.0)
        self.assertLess(anticipate(0.1), 0)
