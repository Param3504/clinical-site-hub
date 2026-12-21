import json
from functools import lru_cache
from typing import Any

from jsonschema import Draft7Validator, FormatChecker

from .config import SCHEMA_PATH

MAX_DEPTH = 32


@lru_cache
def validator() -> Draft7Validator:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    return Draft7Validator(schema, format_checker=FormatChecker())


def prune(value: Any) -> Any:
    if isinstance(value, list):
        return [prune(v) for v in value]
    if isinstance(value, dict):
        out = {}
        for key, item in value.items():
            if item is None or item == "":
                continue
            cleaned = prune(item)
            if isinstance(cleaned, dict) and not cleaned:
                continue
            out[key] = cleaned
        return out
    return value


def has_nul(value: Any) -> bool:
    pending = [value]
    while pending:
        item = pending.pop()
        if isinstance(item, str):
            if "\x00" in item:
                return True
        elif isinstance(item, dict):
            pending.extend(item.keys())
            pending.extend(item.values())
        elif isinstance(item, list):
            pending.extend(item)
    return False


def too_deep(value: Any) -> bool:
    pending = [(value, 1)]
    while pending:
        item, depth = pending.pop()
        if isinstance(item, dict):
            children = item.values()
        elif isinstance(item, list):
            children = item
        else:
            continue
        if depth > MAX_DEPTH:
            return True
        pending.extend((child, depth + 1) for child in children)
    return False


def problems(data: dict) -> list[dict]:
    found = []
    for error in sorted(validator().iter_errors(data), key=lambda e: list(e.absolute_path)):
        path = "/" + "/".join(str(p) for p in error.absolute_path)
        found.append({"path": path, "message": error.message})
    return found
