"""Remove packaging leftovers that are unused at runtime."""
from pathlib import Path
import shutil
import sys

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "dist").resolve()
UNUSED_QT = (
    "Qt63DAnimation", "Qt63DCore", "Qt63DExtras", "Qt63DInput", "Qt63DLogic", "Qt63DRender",
    "Qt6Bluetooth", "Qt6Charts", "Qt6DataVisualization", "Qt6Designer", "Qt6Help",
    "Qt6Multimedia", "Qt6MultimediaWidgets", "Qt6Nfc", "Qt6Pdf", "Qt6PdfWidgets",
    "Qt6Quick3D", "Qt6Quick3DRuntimeRender", "Qt6Quick3DUtils", "Qt6Quick3DAssetImport",
    "Qt6Quick3DParticles", "Qt6Sensors", "Qt6SerialPort", "Qt6Sql", "Qt6Test",
    "Qt6TextToSpeech", "Qt6VirtualKeyboard", "Qt6RemoteObjects",
)
KEEP = {"QtWebEngineProcess.exe", "RAINY-Video-Studio.exe"}


def drop(path):
    if path.is_dir():
        shutil.rmtree(path, ignore_errors=True)
    elif path.is_file() and path.name not in KEEP:
        path.unlink(missing_ok=True)


def main():
    if not ROOT.is_dir():
        raise SystemExit("Missing package folder: " + str(ROOT))
    for item in list(ROOT.rglob("*")):
        name = item.name
        if item.is_dir() and name == "__pycache__":
            drop(item)
        elif item.is_dir() and name in {"tests", "test", ".pytest_cache"}:
            if "site-packages" in item.parts or "_internal" in item.parts:
                continue
            drop(item)
        elif item.is_file() and item.suffix.lower() in {".pyc", ".pyo", ".pdb", ".lib", ".exp"}:
            drop(item)
        elif item.is_file() and any(name.startswith(prefix) for prefix in UNUSED_QT):
            drop(item)
    engine = next(ROOT.rglob("QtWebEngineProcess.exe"), None)
    if engine is None:
        raise SystemExit("Missing QtWebEngineProcess.exe")
    print("Trimmed", ROOT)


if __name__ == "__main__":
    main()
