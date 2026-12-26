"""Device-bound 24-hour trial. The paid license remains the long-term entitlement."""
import hashlib, hmac, json, time
from pathlib import Path

TRIAL_SECONDS = 24 * 60 * 60
PRODUCT = b"RAINY EXPLAIN Commercial/v6/trial/"


def _key(device, public):
    return hashlib.sha256(PRODUCT + device.encode("utf8") + (public or b"")).digest()


def _sign(payload, device, public):
    body = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode()
    return hmac.new(_key(device, public), body, hashlib.sha256).hexdigest()


def _paths(folder):
    root = Path(folder)
    return root / "trial.json", root / "trial.lock"


def remaining_label(seconds):
    seconds = max(0, int(seconds))
    hours, rem = divmod(seconds, 3600)
    minutes = rem // 60
    if hours:
        return f"{hours} цаг {minutes} мин"
    return f"{minutes} мин"


def read(folder, device, public=None, now=None):
    now = int(time.time()) if now is None else now
    primary, lock = _paths(folder)
    source = primary if primary.is_file() else lock if lock.is_file() else None
    if source is None:
        return None
    try:
        data = json.loads(source.read_text("utf8"))
        payload = {k: data[k] for k in ("started", "expires", "device", "seen")}
        if data.get("mac") != _sign(payload, device, public):
            raise ValueError("tamper")
        if payload["device"] != device:
            raise ValueError("device")
        if type(payload["started"]) is not int or type(payload["expires"]) is not int or type(payload["seen"]) is not int:
            raise ValueError("shape")
    except (ValueError, KeyError, TypeError, json.JSONDecodeError):
        raise ValueError("Туршилтын бүртгэл өөрчлөгдсөн байна. Лиценз авна уу.")
    if now + 300 < payload["seen"]:
        raise ValueError("Системийн цаг ухарсан байна. Windows цагийг тохируулна уу.")
    return payload


def write(folder, payload, device, public=None):
    from serial6 import save
    record = dict(payload, mac=_sign(payload, device, public))
    raw = json.dumps(record, separators=(",", ":"), sort_keys=True).encode()
    primary, lock = _paths(folder)
    save(primary, raw)
    save(lock, raw)
    return record


def ensure(folder, device, public=None, now=None):
    now = int(time.time()) if now is None else now
    current = read(folder, device, public, now)
    if current is None:
        current = dict(started=now, expires=now + TRIAL_SECONDS, device=device, seen=now)
        write(folder, current, device, public)
    elif now - current["seen"] >= 60:
        current = dict(current, seen=max(current["seen"], now))
        write(folder, current, device, public)
    left = current["expires"] - now
    return dict(kind="trial", started=current["started"], expires=current["expires"],
                remaining=max(0, left), active=now < current["expires"],
                until=remaining_label(left) if left > 0 else "Дууссан")
