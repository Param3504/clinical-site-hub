import os
from pathlib import Path

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./dev.db")
SCHEMA_PATH = Path(os.getenv("SCHEMA_PATH", Path(__file__).resolve().parents[2] / "schema" / "clinic.schema.json"))
DEFAULT_MAX_DRAFT_BYTES = 40 * 1024 * 1024


def read_limit(name: str, default: int) -> int:
    try:
        value = int(os.getenv(name, "").strip())
    except ValueError:
        return default
    return value if value > 0 else default


MAX_DRAFT_BYTES = read_limit("MAX_DRAFT_BYTES", DEFAULT_MAX_DRAFT_BYTES)
