"""Rainy voices: online neural Mongolian speech with offline Rainy ONNX fallback."""
import asyncio
import subprocess
import tempfile
from pathlib import Path

from sonur import LABELS, ready, synthesize as sonur_synthesize

VOICE_PROFILES = {
    "neutral": (.48, 1.00, .34, 11.5),
    "clear": (.36, 1.05, .23, 10.9),
    "warm": (.43, 1.10, .28, 10.4),
    "lively": (.57, .93, .42, 12.4),
}

NEURAL = (
    ("mn-MN-YesuiNeural", "Rainy · Байгалийн Эмэгтэй (Neural)", 0),
    ("mn-MN-BataaNeural", "Rainy · Байгалийн Эрэгтэй (Neural)", 3),
)
NEURAL_LABELS = tuple(item[1] for item in NEURAL)


def neural_ready():
    try:
        import edge_tts  # noqa: F401
        return True
    except Exception:
        return False


def _edge_wav(text, voice, dest):
    import edge_tts

    async def run(mp3):
        await asyncio.wait_for(edge_tts.Communicate(text, voice).save(str(mp3)), timeout=12)

    with tempfile.TemporaryDirectory() as tmp:
        mp3 = Path(tmp) / "neural.mp3"
        asyncio.run(run(mp3))
        if not mp3.is_file() or mp3.stat().st_size < 200:
            raise RuntimeError("Neural voice returned no audio")
        from engine import encoder
        subprocess.run(
            [encoder(), "-nostdin", "-v", "error", "-y", "-i", str(mp3), "-ac", "1", "-ar", "24000", str(dest)],
            check=True, timeout=40,
        )


def synthesize(line, speaker, out, profile="neutral"):
    duration = VOICE_PROFILES.get(profile, VOICE_PROFILES["neutral"])[1]
    if 0 <= speaker < len(NEURAL):
        voice, _label, fallback = NEURAL[speaker]
        try:
            _edge_wav(line, voice, out)
            return "neural"
        except Exception:
            if not ready(fallback):
                raise
            sonur_synthesize(line, fallback, out, speed=1 / duration)
            return "rainy"
    offline = speaker - len(NEURAL)
    sonur_synthesize(line, offline, out, speed=1 / duration)
    return "rainy"
