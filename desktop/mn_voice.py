"""Mongolian-only voices for the Explainer Video film pipeline."""
from __future__ import annotations

import json
import os
import subprocess
import wave
from pathlib import Path

from neural import NEURAL, NEURAL_LABELS, synthesize
from sonur import LABELS as RAINY_LABELS

VOICES = [*NEURAL_LABELS, *RAINY_LABELS]
DEFAULT_VOICE = 0


def voice_count():
    return len(VOICES)


def _ffmpeg():
    from engine import encoder
    return encoder()


def speak_line(text, speaker, dest):
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    speaker = int(speaker) if speaker is not None else DEFAULT_VOICE
    if speaker not in range(len(VOICES)):
        speaker = DEFAULT_VOICE
    try:
        synthesize(text, speaker, dest)
    except Exception:
        if os.getenv("RAINY_TEST_TONE") == "1" or not _voices_ready():
            _tone(dest, max(0.8, min(6.0, 0.28 * max(1, len(text.split())))))
        else:
            raise
    return dest


def _voices_ready():
    try:
        from sonur import ready
        return any(ready(i) for i in range(6))
    except Exception:
        return False


def _tone(dest, seconds):
    subprocess.run(
        [_ffmpeg(), "-nostdin", "-v", "error", "-y", "-f", "lavfi",
         "-i", f"sine=frequency=196:duration={seconds:.2f}", "-ac", "1", "-ar", "24000", str(dest)],
        check=True,
    )


def wav_duration(path):
    with wave.open(str(path), "rb") as handle:
        return handle.getnframes() / float(handle.getframerate() or 1)


def speak_script(lines, speaker, work):
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    cues = []
    parts = []
    cursor = 0.0
    for index, line in enumerate(lines):
        text = " ".join(str(line).split())
        if not text:
            continue
        raw = work / f"line{index}.wav"
        speak_line(text, speaker, raw)
        duration = wav_duration(raw)
        cues.append({"start": round(cursor, 3), "end": round(cursor + duration, 3), "text": text})
        parts.append(raw)
        cursor += duration + 0.18
    voice = work / "voice.wav"
    _concat(parts, voice)
    captions = work / "captions.json"
    srt = work / "captions.srt"
    payload = {"engine": "rainy-mn", "voice": VOICES[speaker] if speaker in range(len(VOICES)) else VOICES[0],
               "duration": round(wav_duration(voice), 3), "cues": cues}
    captions.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf8")
    srt.write_text(_srt(cues), encoding="utf8")
    return dict(voice=voice, captions=captions, srt=srt, cues=cues, duration=payload["duration"])


def _concat(parts, dest):
    if not parts:
        _tone(dest, 1.0)
        return
    listing = dest.with_suffix(".txt")
    listing.write_text("".join(f"file '{path.resolve()}'\n" for path in parts), encoding="utf8")
    subprocess.run(
        [_ffmpeg(), "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0",
         "-i", str(listing), "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", str(dest)],
        check=True,
    )


def _srt(cues):
    def stamp(value):
        ms = int(round(value * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    rows = []
    for index, cue in enumerate(cues, 1):
        rows += [str(index), f"{stamp(cue['start'])} --> {stamp(cue['end'])}", cue["text"], ""]
    return "\n".join(rows)
