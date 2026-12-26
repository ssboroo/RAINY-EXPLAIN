"""Fetch the public Chimege Sonur C15 ONNX pack used by Rainy voices."""
from pathlib import Path
import hashlib
import shutil
import tempfile
import urllib.request
import zipfile

URL = "https://sonur.chimege.com/files/c15_tts_library.zip"
SHA256 = "68abbc10066979a9b2ad130a028590f7a9ab5ba0e29a39c36ef55f571427fd2f"
WANTED = (
    "female1.onnx", "female1_vocoder.onnx", "female1_vocoderv3.onnx",
    "female1_80.onnx", "female1_80_vocoder.onnx",
    "female2.onnx", "female2_vocoder.onnx", "female2_vocoderv3.onnx",
    "female3.onnx", "female3_vocoder.onnx", "female3_vocoderv3.onnx",
    "male1.onnx", "male1_vocoder.onnx", "male1_vocoderv3.onnx",
    "male2.onnx", "male2_vocoder.onnx", "male2_vocoderv3.onnx",
    "male3.onnx", "male3_vocoder.onnx", "male3_vocoderv3.onnx",
)


def copy_notice(dest):
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    notice = Path(__file__).resolve().parents[1] / "desktop" / "voice" / "NOTICE.txt"
    target = dest / "NOTICE.txt"
    if notice.is_file() and notice.resolve() != target.resolve():
        shutil.copy2(notice, target)
    return target


def fetch(dest):
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp) / "c15_tts_library.zip"
        with urllib.request.urlopen(URL, timeout=180) as response, archive.open("wb") as out:
            shutil.copyfileobj(response, out)
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        if digest != SHA256:
            raise ValueError("Unexpected Chimege Sonur pack hash: " + digest)
        with zipfile.ZipFile(archive) as zipped:
            names = {Path(name).name: name for name in zipped.namelist()}
            for filename in WANTED:
                if filename not in names:
                    raise FileNotFoundError(filename)
                target = dest / filename
                with zipped.open(names[filename]) as src, target.open("wb") as out:
                    shutil.copyfileobj(src, out)
                if target.stat().st_size < 100_000:
                    raise ValueError("Truncated Sonur model: " + filename)
            license_name = names.get("LICENSE")
            if license_name:
                (dest / "LICENSE.txt").write_bytes(zipped.read(license_name))
    copy_notice(dest)
    missing = [name for name in WANTED if not (dest / name).is_file()]
    if missing:
        raise FileNotFoundError(", ".join(missing))
    return dest


if __name__ == "__main__":
    import sys
    fetch(sys.argv[1] if len(sys.argv) > 1 else "desktop/voice")
