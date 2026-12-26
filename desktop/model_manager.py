"""On-demand local GGUF models and optional OpenAI-compatible endpoints."""
from pathlib import Path
from urllib.parse import urlsplit
import hashlib
import json
import os
import threading
import urllib.request

CATALOG = (
    dict(id="qwen3-0.6b", title="Хөнгөн нөөц", subtitle="Qwen3 0.6B · Q4_K_M · хурдан нөөц",
         size_label="~450 MB", bytes=396_705_472, recommended=False,
         filename="Qwen3-0.6B-Q4_K_M.gguf",
         url="https://huggingface.co/unsloth/Qwen3-0.6B-GGUF/resolve/main/Qwen3-0.6B-Q4_K_M.gguf",
         sha256="ac2d97712095a558e31573f62f466a3f9d93990898b0ec79d7c974c1780d524a",
         license="Apache-2.0"),
    dict(id="qwen3-1.7b", title="Санал болгох", subtitle="Qwen3 1.7B · Q4_K_M · монгол найруулга",
         size_label="~1.1 GB", bytes=1_107_409_472, recommended=True,
         filename="Qwen3-1.7B-Q4_K_M.gguf",
         url="https://huggingface.co/unsloth/Qwen3-1.7B-GGUF/resolve/main/Qwen3-1.7B-Q4_K_M.gguf",
         sha256="b139949c5bd74937ad8ed8c8cf3d9ffb1e99c866c823204dc42c0d91fa181897",
         license="Apache-2.0"),
    dict(id="qwen3-4b", title="Өндөр чанар", subtitle="Qwen3 4B Instruct · Q4_K_M",
         size_label="~2.5 GB", bytes=2_497_281_120, recommended=False,
         filename="Qwen3-4B-Instruct-2507-Q4_K_M.gguf",
         url="https://huggingface.co/unsloth/Qwen3-4B-Instruct-2507-GGUF/resolve/main/Qwen3-4B-Instruct-2507-Q4_K_M.gguf",
         sha256="3605803b982cb64aead44f6c1b2ae36e3acdb41d8e46c8a94c6533bc4c67e597",
         license="Apache-2.0"),
)
BY_ID = {item["id"]: item for item in CATALOG}
USER_AGENT = "RainyExplain/6.0"
_LOCK = threading.Lock()
_STATE = dict(id="", bytes=0, total=0, percent=0, status="idle", error="")


def home():
    override = os.getenv("RAINY_MODELS_DIR")
    if override:
        root = Path(override)
    elif os.name == "nt":
        root = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / "RainyVideoStudio" / "models"
    else:
        root = Path.home() / ".local" / "share" / "RainyVideoStudio" / "models"
    root.mkdir(parents=True, exist_ok=True)
    return root


def settings_path():
    return home() / "settings.json"


def load_settings():
    path = settings_path()
    data = dict(active="", api_base="", api_model="", api_key="")
    if path.is_file():
        try:
            stored = json.loads(path.read_text(encoding="utf8"))
            if isinstance(stored, dict):
                data.update({k: stored.get(k, data[k]) for k in data})
        except (OSError, ValueError, TypeError):
            pass
    return data


def save_settings(**changes):
    data = load_settings()
    data.update(changes)
    path = settings_path()
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8")
    os.replace(tmp, path)
    return data


def catalog_item(model_id):
    item = BY_ID.get(model_id)
    if not item:
        raise ValueError("Загвараа сонгоно уу.")
    return item


def model_path(model_id):
    return home() / catalog_item(model_id)["filename"]


def part_path(model_id):
    return model_path(model_id).with_suffix(".gguf.part")


def valid_gguf(path, expected=None):
    if not path.is_file() or path.suffix.lower() != ".gguf":
        return False
    if expected and path.stat().st_size != expected:
        return False
    with path.open("rb") as stream:
        return stream.read(4) == b"GGUF"


def downloaded(model_id):
    item = catalog_item(model_id)
    return valid_gguf(model_path(model_id), item["bytes"])


def active_path():
    custom = os.getenv("RAINY_QWEN_GGUF")
    if custom:
        path = Path(custom)
        if path.is_absolute() and valid_gguf(path):
            return path
    settings = load_settings()
    active = settings.get("active") or ""
    if active in BY_ID and downloaded(active):
        return model_path(active)
    for item in CATALOG:
        if downloaded(item["id"]):
            return model_path(item["id"])
    return None


def normalize_api_base(url):
    text = (url or "").strip().rstrip("/")
    if not text:
        return ""
    parsed = urlsplit(text)
    if parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("API хаягийг шалгана уу.")
    if parsed.scheme == "http" and parsed.hostname not in ("localhost", "127.0.0.1", "::1"):
        raise ValueError("Ollama-г зөвхөн энэ компьютер дээр холбоно. Алсын үйлчилгээнд HTTPS хэрэгтэй.")
    if parsed.path in ("", "/"):
        text += "/v1"
    return text.rstrip("/")


def api_config():
    data = load_settings()
    base = normalize_api_base(data.get("api_base") or "")
    model = (data.get("api_model") or "").strip()
    if not base or not model:
        return None
    return dict(base=base, model=model, key=(data.get("api_key") or "").strip())


def save_api(base, model, key=""):
    cleaned = normalize_api_base(base)
    name = (model or "").strip()
    if cleaned and not name:
        raise ValueError("Загварын нэрийг оруулна уу.")
    if name and not cleaned:
        raise ValueError("API хаягийг оруулна уу.")
    save_settings(api_base=cleaned, api_model=name, api_key=(key or "").strip())
    return snapshot()


def select(model_id):
    if model_id:
        if not downloaded(model_id):
            raise ValueError("Эхлээд загвараа татна уу.")
        save_settings(active=model_id)
    else:
        save_settings(active="")
    return snapshot()


def delete(model_id):
    catalog_item(model_id)
    for path in (model_path(model_id), part_path(model_id)):
        path.unlink(missing_ok=True)
    settings = load_settings()
    if settings.get("active") == model_id:
        nxt = next((item["id"] for item in CATALOG if downloaded(item["id"])), "")
        save_settings(active=nxt)
    return snapshot()


def progress_state():
    with _LOCK:
        return dict(_STATE)


def _set_state(**changes):
    with _LOCK:
        _STATE.update(changes)


def snapshot():
    settings = load_settings()
    active = settings.get("active") or ""
    if active and not downloaded(active):
        active = next((item["id"] for item in CATALOG if downloaded(item["id"])), "")
    models = []
    for item in CATALOG:
        path = model_path(item["id"])
        part = part_path(item["id"])
        models.append(dict(
            id=item["id"], title=item["title"], subtitle=item["subtitle"],
            size_label=item["size_label"], bytes=item["bytes"], recommended=item["recommended"],
            license=item["license"], downloaded=downloaded(item["id"]),
            partial=part.stat().st_size if part.is_file() else 0,
            active=item["id"] == active and downloaded(item["id"]),
            path=str(path) if path.is_file() else "",
        ))
    api = dict(base=settings.get("api_base") or "", model=settings.get("api_model") or "",
               key_set=bool(settings.get("api_key")))
    ready = bool(active_path() or api_config())
    return dict(models=models, active=active, api=api, ready=ready, download=progress_state(),
                folder=str(home()))


def _hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def download(model_id, progress, check, opener=None):
    item = catalog_item(model_id)
    dest = model_path(model_id)
    part = part_path(model_id)
    if downloaded(model_id):
        select(model_id)
        _set_state(id=model_id, bytes=item["bytes"], total=item["bytes"], percent=100, status="ready", error="")
        progress(100)
        return snapshot()
    opener = opener or urllib.request.urlopen
    existing = part.stat().st_size if part.is_file() else 0
    if existing > item["bytes"]:
        part.unlink()
        existing = 0
    headers = {"User-Agent": USER_AGENT, "Accept": "application/octet-stream"}
    if existing:
        headers["Range"] = f"bytes={existing}-"
    _set_state(id=model_id, bytes=existing, total=item["bytes"], percent=min(99, existing * 100 / item["bytes"]),
               status="downloading", error="")
    request = urllib.request.Request(item["url"], headers=headers)
    try:
        with opener(request, timeout=60) as response:
            status = getattr(response, "status", 200)
            if existing and status == 200:
                existing = 0
                part.unlink(missing_ok=True)
            mode = "ab" if existing and status == 206 else "wb"
            if mode == "wb":
                existing = 0
            total = item["bytes"]
            length = response.headers.get("Content-Length")
            if length and status == 200:
                total = int(length)
            elif length and status == 206:
                total = existing + int(length)
            done = existing
            with part.open(mode) as out:
                while True:
                    check()
                    chunk = response.read(1024 * 256)
                    if not chunk:
                        break
                    out.write(chunk)
                    done += len(chunk)
                    percent = min(99, done * 100 / max(total, 1))
                    _set_state(bytes=done, total=total, percent=percent, status="downloading")
                    progress(percent)
        check()
        if not part.is_file() or part.stat().st_size != item["bytes"]:
            raise ValueError("Загварын хэмжээ таарахгүй байна. Дахин татна уу.")
        with part.open("rb") as stream:
            if stream.read(4) != b"GGUF":
                part.unlink(missing_ok=True)
                raise ValueError("Татагдсан файл GGUF биш байна.")
        if _hash(part) != item["sha256"]:
            part.unlink(missing_ok=True)
            raise ValueError("Загварын шалгалт амжилтгүй. Дахин татна уу.")
        os.replace(part, dest)
        select(model_id)
        _set_state(id=model_id, bytes=item["bytes"], total=item["bytes"], percent=100, status="ready", error="")
        progress(100)
        return snapshot()
    except InterruptedError:
        _set_state(status="paused", error="")
        raise
    except Exception as exc:
        _set_state(status="error", error=str(exc)[:240])
        raise


def cancel_download():
    state = progress_state()
    if state["status"] == "downloading":
        _set_state(status="paused")
    return snapshot()
