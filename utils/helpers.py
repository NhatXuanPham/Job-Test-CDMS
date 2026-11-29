import hashlib
import json


def to_int(value) -> int:
    if isinstance(value, bool):
        raise ValueError(f"Invalid integer: {value}")
    if value is None or str(value).strip() == "":
        raise ValueError("Integer value is required")
    num = float(str(value).strip())
    if not num.is_integer():
        raise ValueError(f"Invalid integer: {value}")
    return int(num)


def to_bool(value) -> bool:
    if isinstance(value, bool):
        return value
    if value is None or str(value).strip() == "":
        raise ValueError("Boolean value is required")

    text = str(value).strip().lower()
    if text in ("true", "1", "yes"):
        return True
    if text in ("false", "0", "no"):
        return False
    raise ValueError(f"Invalid boolean value: {value}")


def to_list(value):
    if value is None:
        return None
    if isinstance(value, list):
        return value
    text = str(value).strip()
    if not text:
        return None
    if text.startswith("["):
        return json.loads(text)
    return [part.strip() for part in text.split(",") if part.strip()]


def normalize(data: dict) -> dict:
    result = {}
    for key, value in data.items():
        if isinstance(value, str):
            value = value.strip()
        if value == "" or value == []:
            value = None
        result[key] = value
    return result


def compute_hash(data: dict) -> str:
    raw = json.dumps(data, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()