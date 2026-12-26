"""Offline Explainer Video verification with Mongolian voiceover."""
from pathlib import Path
import json
import os
import subprocess

from film import build_film, list_styles
from mn_voice import VOICES
import local_runtime as rt


def verify(output):
    output.mkdir(exist_ok=True, parents=True)
    styles = list_styles()
    if len(styles) != 133:
        raise RuntimeError(f"Expected 133 styles, found {len(styles)}")
    if rt.FROZEN and not rt.LLAMA.is_file():
        raise RuntimeError("Missing llama-completion.exe")
    if rt.GGUF.is_file():
        raise RuntimeError("Installer must not bundle a Qwen GGUF")
    os.environ.setdefault("RAINY_TEST_TONE", "0" if rt.FROZEN else "1")
    out = output / "explainer.mp4"
    result = build_film(
        "Фотосинтез гэж юу вэ",
        "Ургамал нарны гэрлийг шингээнэ.\nНавч ус болон нүүрсхүчлийн хийг ашиглана.\nЭцэст нь хүчилтөрөгч ялгарна.",
        "kurzgesagt-cosmos",
        2,
        "16:9",
        out,
        fast=not rt.FROZEN,
    )
    probe = "ffprobe" if not rt.FROZEN else str(rt.ROOT / "ffprobe.exe")
    streams = json.loads(subprocess.check_output([
        probe, "-v", "error", "-show_entries", "stream=codec_name,codec_type", "-of", "json", str(out)
    ]))["streams"]
    kinds = {item["codec_type"]: item["codec_name"] for item in streams}
    if kinds.get("video") != "h264" or kinds.get("audio") != "aac":
        raise RuntimeError(str(streams))
    report = {
        "styles": len(styles),
        "voices": list(VOICES),
        "film": result,
        "mp4": str(out),
    }
    (output / "offline.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")
    print(json.dumps(report, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    verify(Path("samples/engines"))
