"""Shared, validated timeline model for the RAINY EXPLAIN desktop studio.

Independent of the GUI and video engines. Every scene is mapped to seconds and
tracks for picture, narration, music, and captions.
"""
from dataclasses import dataclass, asdict
import json

@dataclass(frozen=True)
class Clip:
    scene: int
    start: float
    duration: float
    text: str
    visual: str = "canvas"
    image: str = ""
    audio: str = ""

    @property
    def end(self):
        return self.start + self.duration


def build_timeline(lines, images=None, recordings=None, seconds_per_scene=4.0):
    if not (0 < seconds_per_scene <= 120):
        raise ValueError("Үзэгдлийн хугацаа буруу байна.")
    images, recordings = images or {}, recordings or {}
    if not 1 <= len(lines) <= 60:
        raise ValueError("1–60 үзэгдэл шаардлагатай.")
    result = []
    t = 0.0
    for i, line in enumerate(lines):
        if not isinstance(line, str) or not line.strip():
            raise ValueError("Хоосон үзэгдэл байна.")
        result.append(Clip(i, round(t, 3), seconds_per_scene, line.strip(),
                           "image" if images.get(i) else "canvas",
                           images.get(i, ""), recordings.get(i, "")))
        t += seconds_per_scene
    return result


def to_json(clips):
    return json.dumps({"version": 1, "fps": 30,
                       "clips": [asdict(c) for c in clips]}, ensure_ascii=False, indent=2)


def track_rows(clips, music=""):
    return [
        ("Дүрс", [(c.start, c.end, f"{c.scene+1:02d}  {c.visual}") for c in clips]),
        ("Текст", [(c.start, c.end, c.text) for c in clips]),
        ("Яриа", [(c.start, c.end, "Өөрийн WAV" if c.audio else "Монгол AI") for c in clips]),
        ("Хөгжим", [(0.0, clips[-1].end, "Арын хөгжим")] if music and clips else []),
    ]
