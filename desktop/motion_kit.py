"""Original motion helpers adapted from MIT-licensed candidate techniques.

Spring timing follows published Remotion-style spring/easing practice used by
OxFrancesco/blotion (MIT). Kinetic caption and progress timing follow
yudi1999/omnimotion-studio (MIT) and Jiecl-ai/html-to-video (MIT).
Camera settle curves follow rahulloyal/saas-motion-video-skill (MIT).
No candidate source files are vendored.
"""
import math


def clamp(value, low=0.0, high=1.0):
    return max(low, min(high, value))


def spring(t, damping=18.0, stiffness=180.0):
    t = max(0.0, t)
    decay = math.exp(-damping * t)
    return 1 - decay * math.cos(math.sqrt(max(stiffness, 1.0)) * t)


def anticipate(t):
    t = clamp(t)
    if t < 0.2:
        return -0.12 * math.sin(t / 0.2 * math.pi)
    return 1 - (1 - (t - 0.2) / 0.8) ** 3


def kinetic_progress(frame, frames):
    if frames <= 1:
        return 1.0
    return clamp(frame / (frames - 1))


def caption_window(start, duration, pad=0.08):
    lead = duration * pad
    return max(0.0, start - lead), start + duration + lead
