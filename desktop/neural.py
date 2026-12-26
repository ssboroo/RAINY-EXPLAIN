"""Rainy offline Mongolian voices. No HTTP requests or remote model code."""
from sonur import PACK, LABELS, ready, synthesize as sonur_synthesize

VOICE_PROFILES = {
    "neutral": (.48, 1.00, .34, 11.5),
    "clear": (.36, 1.05, .23, 10.9),
    "warm": (.43, 1.10, .28, 10.4),
    "lively": (.57, .93, .42, 12.4),
}


def synthesize(line, speaker, out, profile="neutral"):
    duration = VOICE_PROFILES.get(profile, VOICE_PROFILES["neutral"])[1]
    sonur_synthesize(line, speaker, out, speed=1 / duration)
