from typing import Any
from datetime import datetime, timezone

def require_string(data: dict[str, Any], key: str) -> str:
    value = data.get(key)

    if not isinstance(value, str):
        raise ValueError(f"Field '{key}' must be a string.")

    if not value.strip():
        raise ValueError(f"Field '{key}' must not be empty.")

    return value


def optional_string(data: dict[str, Any], key: str) -> str | None:
    value = data.get(key)

    if value is None:
        return None

    return require_string(data, key)


def require_dict(data: dict[str, Any], key: str) -> dict[str, Any]:
    value = data.get(key)

    if not isinstance(value, dict):
        raise ValueError(f"Field '{key}' must be a dictionary.")

    return value


def optional_dict(data: dict[str, Any], key: str) -> dict[str, Any] | None:
    value = data.get(key)

    if value is None:
        return None

    return require_dict(data, key)


def require_datetime(data: dict[str, Any], key: str) -> datetime:
    value = require_string(data, key)
    timestamp = datetime.fromisoformat(value)

    if timestamp.tzinfo is None:
        raise ValueError(f"Field '{key}' must include timezone information.")

    return timestamp.astimezone(timezone.utc)

def optional_datetime(data: dict[str, Any], key: str) -> datetime | None:
    if data.get(key) is None:
        return None

    return require_datetime(data, key)

def require_dict_list(data: dict[str, Any], key: str) -> list[dict[str, Any]]:
    value = data.get(key)

    if not isinstance(value, list):
        raise ValueError(f"Field '{key}' must be a list.")

    for item in value:
        if not isinstance(item, dict):
            raise ValueError(f"Field '{key}' must contain dictionaries only.")

    return value

def optional_raw_string(data: dict[str, Any], key: str) -> str | None:
    value = data.get(key)

    if value is not None and not isinstance(value, str):
        raise ValueError(f"Field '{key}' must be a string or None.")

    return value