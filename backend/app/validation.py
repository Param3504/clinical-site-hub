import json
from functools import lru_cache
from typing import Any

from jsonschema import Draft7Validator, FormatChecker

from .config import SCHEMA_PATH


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


def problems(data: dict) -> list[dict]:
    found = []
    for error in sorted(validator().iter_errors(data), key=lambda e: list(e.absolute_path)):
        path = "/" + "/".join(str(p) for p in error.absolute_path)
        found.append({"path": path, "message": error.message})
    return found
