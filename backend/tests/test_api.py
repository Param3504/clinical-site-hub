import json
from pathlib import Path

SAMPLE = Path(__file__).resolve().parents[2] / "clients" / "demo-meridian" / "clinic.json"


def make(api, slug="param-clinic"):
    return api.post("/clients", json={"name": "Param Clinic", "slug": slug}).json()


def test_create_and_list(api):
    created = make(api)
    assert created["status"] == "draft"
    assert [c["slug"] for c in api.get("/clients").json()] == ["param-clinic"]


def test_duplicate_and_reserved_slug(api):
    make(api)
    assert api.post("/clients", json={"name": "Other", "slug": "param-clinic"}).status_code == 409
    assert api.post("/clients", json={"name": "Other", "slug": "settings"}).status_code == 422


def test_partial_draft_saves_but_does_not_validate(api):
    c = make(api)
    saved = api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "Param Clinic"}})
    assert saved.status_code == 200
    assert api.get(f"/clients/{c['id']}/draft").json()["data"]["brand"]["name"] == "Param Clinic"
    result = api.get(f"/clients/{c['id']}/validate").json()
    assert result["valid"] is False and result["errors"]


def test_publish_blocks_invalid_draft(api):
    c = make(api)
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "x"}})
    assert api.post(f"/clients/{c['id']}/publish").status_code == 422


def test_publish_creates_versions(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    first = api.post(f"/clients/{c['id']}/publish").json()
    second = api.post(f"/clients/{c['id']}/publish").json()
    assert (first["version"], second["version"]) == (1, 2)
    assert first["client"]["status"] == "published"
    assert [v["version"] for v in api.get(f"/clients/{c['id']}/versions").json()] == [2, 1]
    assert api.get(f"/clients/{c['id']}/versions/1").json()["slug"] == "demo-meridian"


def test_unknown_client_and_image_stub(api):
    assert api.get("/clients/999").status_code == 404
    c = make(api)
    assert api.post(f"/clients/{c['id']}/images/upload-url?filename=a.jpg&content_type=image/jpeg").status_code == 501


def test_missing_version_draft_validate_and_publish_return_404(api):
    c = make(api)
    assert api.get(f"/clients/{c['id']}/versions/1").status_code == 404
    for path in ("draft", "validate", "versions"):
        assert api.get(f"/clients/999/{path}").status_code == 404
    assert api.post("/clients/999/publish").status_code == 404


def test_draft_name_follows_brand_and_is_trimmed(api):
    c = make(api)
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "  New Name  "}})
    assert api.get(f"/clients/{c['id']}").json()["name"] == "New Name"
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "   "}})
    assert api.get(f"/clients/{c['id']}").json()["name"] == "New Name"


def test_slug_rules(api):
    for bad in ("Upper", "-lead", "trail-", "dou--ble", "a", "has space"):
        assert api.post("/clients", json={"name": "Clinic", "slug": bad}).status_code == 422
