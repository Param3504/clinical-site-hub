import os
from pathlib import Path

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./dev.db")
SCHEMA_PATH = Path(os.getenv("SCHEMA_PATH", Path(__file__).resolve().parents[2] / "schema" / "clinic.schema.json"))
