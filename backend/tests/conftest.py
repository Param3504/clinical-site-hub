import os
import tempfile

os.environ["ADMIN_TOKEN"] = "test-admin-token"
os.environ["PUBLISHED_DIR"] = tempfile.mkdtemp()
os.environ.pop("GITHUB_TOKEN", None)
os.environ.pop("GITHUB_OWNER", None)
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"

import pytest
from fastapi.testclient import TestClient

from app.db import Base, engine
from app.main import app


@pytest.fixture()
def api():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with TestClient(app, headers={"Authorization": "Bearer test-admin-token"}) as client:
        yield client
