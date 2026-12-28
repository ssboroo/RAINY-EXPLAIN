"""Offline Chimege Sonur ONNX Mongolian TTS, branded as Rainy voices.

Inference follows the public C15 library contract published at
https://sonur.chimege.com (GPL-2.0). Models stay in the local voice pack.
"""
from pathlib import Path
import os
import re
import sys
import wave
from functools import lru_cache

PACK = (Path(sys.executable) if getattr(sys, "frozen", False) else Path(__file__)).resolve().parent / "voice"
SAMPLE_RATE = 22050
SYMBOLS = ["_", "-", "!", "'", "(", ")", ",", ".", ":", ";", "?", " ",
           *"абвгдеёжзийклмноөпрстуүфхцчшъыьэюя"]
SYMBOL_INDEX = {symbol: index for index, symbol in enumerate(SYMBOLS)}
VOICES = (
    ("female1", "Rainy · Хоолой 1 · Эмэгтэй", "female1.onnx", "female1_vocoderv3.onnx", "female1_vocoder.onnx"),
    ("female2", "Rainy · Хоолой 2 · Эмэгтэй", "female2.onnx", "female2_vocoderv3.onnx", "female2_vocoder.onnx"),
    ("female3", "Rainy · Хоолой 3 · Эмэгтэй", "female3.onnx", "female3_vocoderv3.onnx", "female3_vocoder.onnx"),
    ("male1", "Rainy · Хоолой 4 · Эрэгтэй", "male1.onnx", "male1_vocoderv3.onnx", "male1_vocoder.onnx"),
    ("male2", "Rainy · Хоолой 5 · Эрэгтэй", "male2.onnx", "male2_vocoderv3.onnx", "male2_vocoder.onnx"),
    ("male3", "Rainy · Хоолой 6 · Эрэгтэй", "male3.onnx", "male3_vocoderv3.onnx", "male3_vocoder.onnx"),
)
LABELS = tuple(item[1] for item in VOICES)
IDS = tuple(item[0] for item in VOICES)


def _has_pack(folder):
    folder = Path(folder)
    return (folder / "female1.onnx").is_file() or (folder / "female1_80.onnx").is_file()


def pack_dir():
    here = Path(__file__).resolve().parent
    candidates = []
    override = os.environ.get("RAINY_VOICE_DIR")
    if override:
        candidates.append(Path(override))
    candidates.extend((PACK, here / "voice", here.parent / "voice", here.parent / "dist" / "voice"))
    seen = set()
    for folder in candidates:
        key = str(Path(folder).resolve()) if Path(folder).exists() else str(folder)
        if key in seen:
            continue
        seen.add(key)
        if _has_pack(folder):
            return Path(folder)
    return PACK


def ready(index=0):
    try:
        resolve(index)
        return True
    except (FileNotFoundError, ValueError, IndexError):
        return False


def resolve(index):
    if not 0 <= index < len(VOICES):
        raise ValueError("Rainy хоолой буруу байна.")
    folder = pack_dir()
    _id, _label, tts_name, vocoder_name, fallback = VOICES[index]
    tts = folder / tts_name
    vocoder = folder / vocoder_name
    if not vocoder.is_file():
        vocoder = folder / fallback
    if not tts.is_file() or not vocoder.is_file():
        raise FileNotFoundError("Rainy хоолойн файл дутуу байна. Суулгацаа шалгана уу.")
    return tts, vocoder


def text_to_sequence(text):
    cleaned = " ".join(text.lower().split())
    if cleaned and cleaned[-1] not in ".!?":
        cleaned += "."
    sequence = [SYMBOL_INDEX[char] for char in cleaned if char in SYMBOL_INDEX and char != "_"]
    if not any(index >= 12 for index in sequence):
        raise ValueError("Монгол үг оруулна уу.")
    return sequence


@lru_cache(maxsize=2)
def _session(path):
    import onnxruntime as ort
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    options.inter_op_num_threads = 1
    options.log_severity_level = 3
    return ort.InferenceSession(str(path), options, providers=["CPUExecutionProvider"])


def synthesize(text, index, dest, speed=1.0):
    import numpy as np
    from narration import spoken
    tts_path, vocoder_path = resolve(index)
    spoken_text = spoken(text)
    sequence = text_to_sequence(spoken_text)
    tts = _session(tts_path)
    vocoder = _session(vocoder_path)
    rate = float(max(0.6, min(1.6, speed)))
    mel = tts.run(None, {
        "text": np.array([sequence], np.int64),
        "text_lengths": np.array([len(sequence)], np.int64),
        "speed": np.array(rate, np.float32),
    })[0]
    audio = vocoder.run(None, {"z": mel})[0].reshape(-1)
    if audio.size < 800 or not np.isfinite(audio).all():
        raise ValueError("Rainy хоолой дуу үүсгэсэнгүй.")
    pcm = np.clip(audio, -1, 1)
    dest = Path(dest)
    with wave.open(str(dest), "wb") as wav:
        wav.setparams((1, 2, SAMPLE_RATE, 0, "NONE", ""))
        wav.writeframes((pcm * 32767).astype("<i2").tobytes())
    return dest


def notice():
    return (
        "Rainy voices use the public Chimege Sonur C15 ONNX library "
        "(https://sonur.chimege.com/files/c15_tts_library.zip), GPL-2.0. "
        "See voice/LICENSE.txt."
    )
