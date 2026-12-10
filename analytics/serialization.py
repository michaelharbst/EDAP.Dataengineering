from dataclasses import fields, is_dataclass
from datetime import datetime
from typing import Any


def serialize_analysis(value: Any) -> Any:

    if isinstance(value, datetime):
        return value.isoformat()

    if is_dataclass(value) and not isinstance(value, type):
        return {
            to_camel_case(field.name): serialize_analysis(getattr(value, field.name))
            for field in fields(value)
        }

    if isinstance(value, dict):
        return {key: serialize_analysis(item) for key, item in value.items()}

    if isinstance(value, list):
        return [serialize_analysis(item) for item in value]

    return value


def to_camel_case(name: str) -> str:
    first, *remaining = name.split("_")

    return first + "".join(part.capitalize() for part in remaining)