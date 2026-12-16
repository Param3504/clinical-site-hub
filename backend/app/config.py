import os
from pathlib import Path

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./dev.db")
SCHEMA_PATH = Path(os.getenv("SCHEMA_PATH", Path(__file__).resolve().parents[2] / "schema" / "clinic.schema.json"))
MAX_DRAFT_BYTES = int(os.getenv("MAX_DRAFT_BYTES", str(40 * 1024 * 1024)))
