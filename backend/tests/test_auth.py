from fastapi.testclient import TestClient

from app.main import app


def test_health_is_open(api):
    with TestClient(app) as bare:
        assert bare.get("/health").status_code == 200


def test_clients_require_token(api):
    with TestClient(app) as bare:
        assert bare.get("/clients").status_code == 401
        assert bare.post("/clients", json={"name": "A Clinic", "slug": "a-clinic"}).status_code == 401
        assert bare.get("/clients/1", headers={"Authorization": "Bearer wrong"}).status_code == 401
        assert bare.get("/clients", headers={"Authorization": "Basic test-admin-token"}).status_code == 401
        assert bare.get("/clients", headers={"Authorization": "Bearer test-admin-token"}).status_code == 200


def test_unconfigured_token_blocks_everything(api, monkeypatch):
    monkeypatch.delenv("ADMIN_TOKEN")
    assert api.get("/clients").status_code == 503
    assert api.get("/health").status_code == 200
