import json
from pathlib import Path

import pytest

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


def test_unknown_client_and_removed_upload_route(api):
    assert api.get("/clients/999").status_code == 404
    c = make(api)
    assert api.post(f"/clients/{c['id']}/images/upload-url?filename=a.jpg&content_type=image/jpeg").status_code in (404, 405)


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


def test_publish_records_site_url_and_time(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    assert c["site_url"] is None and c["last_published_at"] is None
    api.put(f"/clients/{c['id']}/draft", json=sample)
    out = api.post(f"/clients/{c['id']}/publish").json()
    assert out["client"]["site_url"].endswith("/demo-meridian")
    assert out["client"]["last_published_at"]
    assert api.get(f"/clients/{c['id']}").json()["site_url"] == out["client"]["site_url"]
    assert api.get(f"/clients/{c['id']}/versions").json()[0]["site_url"] == out["client"]["site_url"]


def test_publish_failure_creates_no_version(api, monkeypatch):
    from app import main
    from app.publisher import PublishError

    class Broken:
        def publish(self, slug, files):
            raise PublishError("boom")

    monkeypatch.setattr(main, "get_publisher", lambda: Broken())
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    assert api.post(f"/clients/{c['id']}/publish").status_code == 502
    assert api.get(f"/clients/{c['id']}/versions").json() == []
    assert api.get(f"/clients/{c['id']}").json()["status"] == "draft"


def test_publish_writes_built_files_to_local_folder(api):
    from pathlib import Path
    import os

    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    api.post(f"/clients/{c['id']}/publish")
    out = Path(os.environ["PUBLISHED_DIR"]) / "demo-meridian"
    assert (out / "index.html").is_file() and (out / "site.config.js").is_file()


def test_list_reports_version_count_publish_time_and_site_url(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    empty = make(api, "empty-clinic")
    live = make(api, "demo-meridian")
    api.put(f"/clients/{live['id']}/draft", json=sample)
    api.post(f"/clients/{live['id']}/publish")
    api.post(f"/clients/{live['id']}/publish")
    rows = {row["slug"]: row for row in api.get("/clients").json()}
    assert rows["empty-clinic"]["version_count"] == 0
    assert rows["empty-clinic"]["last_published_at"] is None and rows["empty-clinic"]["site_url"] is None
    assert rows["demo-meridian"]["version_count"] == 2
    assert rows["demo-meridian"]["last_published_at"] is not None and rows["demo-meridian"]["site_url"]
    assert empty["id"] != live["id"]


def test_custom_domain_is_validated_normalised_and_cleared(api):
    c = make(api, "domain-clinic")
    url = f"/clients/{c['id']}/domain"
    assert c["custom_domain"] is None
    assert api.put(url, json={"custom_domain": "not a domain"}).status_code == 422
    assert api.put(url, json={"custom_domain": "localhost"}).status_code == 422
    ok = api.put(url, json={"custom_domain": "  Clinic.Example.com "})
    assert ok.status_code == 200 and ok.json()["custom_domain"] == "clinic.example.com"
    assert api.put(url, json={"custom_domain": ""}).json()["custom_domain"] is None
    assert api.put("/clients/999/domain", json={"custom_domain": None}).status_code == 404


def test_publish_writes_cname_only_when_domain_is_set(api):
    from pathlib import Path
    import os

    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "cname-clinic")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    out = Path(os.environ["PUBLISHED_DIR"]) / "cname-clinic"
    api.post(f"/clients/{c['id']}/publish")
    assert not (out / "CNAME").exists()
    api.put(f"/clients/{c['id']}/domain", json={"custom_domain": "clinic.example.com"})
    api.post(f"/clients/{c['id']}/publish")
    assert (out / "CNAME").read_text() == "clinic.example.com\n"


def test_oversized_draft_is_rejected(api, monkeypatch):
    from app import config

    c = make(api)
    monkeypatch.setattr(config, "MAX_DRAFT_BYTES", 100)
    big = {"brand": {"name": "x" * 500}}
    assert api.put(f"/clients/{c['id']}/draft", json=big).status_code == 413
    monkeypatch.setattr(config, "MAX_DRAFT_BYTES", 10_000)
    assert api.put(f"/clients/{c['id']}/draft", json=big).status_code == 200


def test_custom_domain_cannot_be_shared_between_clients(api):
    a = make(api, "domain-one")
    b = make(api, "domain-two")
    body = {"custom_domain": "shared.example.com"}
    assert api.put(f"/clients/{a['id']}/domain", json=body).status_code == 200
    assert api.put(f"/clients/{b['id']}/domain", json=body).status_code == 409
    assert api.put(f"/clients/{a['id']}/domain", json=body).status_code == 200


def test_concurrent_publish_conflict_returns_409(api, monkeypatch):
    from app import main
    from app.db import SessionLocal
    from app.models import ClinicVersion
    from app.publisher import PublishResult

    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)

    class Racing:
        def publish(self, slug, files):
            with SessionLocal() as other:
                other.add(ClinicVersion(client_id=c["id"], version=1, data={}))
                other.commit()
            return PublishResult(url="https://example.test/site")

    monkeypatch.setattr(main, "get_publisher", lambda: Racing())
    assert api.post(f"/clients/{c['id']}/publish").status_code == 409
    assert len(api.get(f"/clients/{c['id']}/versions").json()) == 1


def test_publish_with_unsupported_image_returns_422_and_creates_no_version(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    sample["brand"]["logo"] = "data:image/svg+xml;base64,PHN2Zz48L3N2Zz4="
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    resp = api.post(f"/clients/{c['id']}/publish")
    assert resp.status_code == 422
    assert api.get(f"/clients/{c['id']}/versions").json() == []
    assert api.get(f"/clients/{c['id']}").json()["status"] == "draft"


def test_draft_must_be_a_json_object(api):
    c = make(api)
    for body in ([1, 2], "text", 5, None):
        assert api.put(f"/clients/{c['id']}/draft", json=body).status_code == 422
    assert api.get(f"/clients/{c['id']}/draft").json()["data"] == {}


def test_published_version_is_unchanged_by_later_draft_edits(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    api.post(f"/clients/{c['id']}/publish")
    edited = json.loads(json.dumps(sample))
    edited["brand"]["name"] = "Changed After Publish"
    api.put(f"/clients/{c['id']}/draft", json=edited)
    assert api.get(f"/clients/{c['id']}/versions/1").json()["brand"]["name"] == sample["brand"]["name"]
    assert api.get(f"/clients/{c['id']}/draft").json()["data"]["brand"]["name"] == "Changed After Publish"


def test_published_version_stores_pruned_data_without_blank_or_null_values(api):
    from app.validation import prune

    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    sample["brand"]["blank_probe"] = ""
    sample["brand"]["null_probe"] = None
    sample["empty_probe"] = {}
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    assert api.post(f"/clients/{c['id']}/publish").status_code == 200
    stored = api.get(f"/clients/{c['id']}/versions/1").json()
    assert stored == prune(sample)
    assert "blank_probe" not in stored["brand"] and "null_probe" not in stored["brand"]
    assert "empty_probe" not in stored


def test_list_is_empty_initially_and_orders_most_recently_updated_first(api):
    assert api.get("/clients").json() == []
    first = make(api, "first-clinic")
    make(api, "second-clinic")
    api.put(f"/clients/{first['id']}/draft", json={"brand": {"name": "First Clinic"}})
    assert [c["slug"] for c in api.get("/clients").json()] == ["first-clinic", "second-clinic"]


def test_versions_are_scoped_to_their_client_and_unknown_version_is_404(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    a = make(api, "demo-meridian")
    b = make(api, "other-clinic")
    api.put(f"/clients/{a['id']}/draft", json=sample)
    api.post(f"/clients/{a['id']}/publish")
    assert api.get(f"/clients/{b['id']}/versions").json() == []
    assert api.get(f"/clients/{b['id']}/versions/1").status_code == 404
    assert api.get(f"/clients/{a['id']}/versions/2").status_code == 404
    assert api.get(f"/clients/{a['id']}/versions/1").status_code == 200


def test_cors_allows_only_configured_origins(monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from app.main import configure_cors

    monkeypatch.setenv("CORS_ORIGINS", "https://dash.example.com, ")
    target = FastAPI()
    configure_cors(target)

    @target.get("/ping")
    def ping():
        return {"ok": True}

    with TestClient(target) as c:
        allowed = c.get("/ping", headers={"Origin": "https://dash.example.com"})
        denied = c.get("/ping", headers={"Origin": "https://evil.example.com"})
    assert allowed.headers["access-control-allow-origin"] == "https://dash.example.com"
    assert "access-control-allow-origin" not in denied.headers

    monkeypatch.delenv("CORS_ORIGINS")
    bare = FastAPI()
    configure_cors(bare)
    assert not bare.user_middleware


def test_publish_decodes_embedded_image_into_assets_and_removes_data_url(api):
    import base64
    import os

    raw = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    sample["brand"]["logo"] = {"src": "data:image/png;base64," + base64.b64encode(raw).decode(), "alt": "Logo"}
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    assert api.post(f"/clients/{c['id']}/publish").status_code == 200
    out = Path(os.environ["PUBLISHED_DIR"]) / "demo-meridian"
    assets = list((out / "assets").glob("*.png"))
    assert len(assets) == 1 and assets[0].read_bytes() == raw
    assert "data:image" not in (out / "site.config.js").read_text(encoding="utf-8")
    assert f"assets/{assets[0].name}" in (out / "site.config.js").read_text(encoding="utf-8")


def test_publish_keeps_embedded_image_in_stored_draft_and_version(api):
    import base64

    raw = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
    data_url = "data:image/png;base64," + base64.b64encode(raw).decode()
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    sample["brand"]["logo"] = {"src": data_url, "alt": "Logo"}
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    assert api.post(f"/clients/{c['id']}/publish").status_code == 200
    assert api.get(f"/clients/{c['id']}/draft").json()["data"]["brand"]["logo"]["src"] == data_url
    assert api.get(f"/clients/{c['id']}/versions/1").json()["brand"]["logo"]["src"] == data_url


def test_build_failure_returns_500_and_creates_no_version(api, monkeypatch):
    from app import main
    from app.builder import BuildError

    def broken(clinic):
        raise BuildError("site config could not be generated")

    monkeypatch.setattr(main, "build_site", broken)
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    assert api.post(f"/clients/{c['id']}/publish").status_code == 500
    assert api.get(f"/clients/{c['id']}/versions").json() == []
    assert api.get(f"/clients/{c['id']}").json()["status"] == "draft"


def test_domain_on_unknown_client_returns_404(api):
    assert api.put("/clients/999/domain", json={"custom_domain": "clinic.example.com"}).status_code == 404


def test_clearing_domain_removes_cname_on_next_publish(api):
    import os

    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "uncname-clinic")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    out = Path(os.environ["PUBLISHED_DIR"]) / "uncname-clinic"
    api.put(f"/clients/{c['id']}/domain", json={"custom_domain": "clinic.example.com"})
    api.post(f"/clients/{c['id']}/publish")
    assert (out / "CNAME").exists()
    api.put(f"/clients/{c['id']}/domain", json={"custom_domain": None})
    assert api.post(f"/clients/{c['id']}/publish").status_code == 200
    assert not (out / "CNAME").exists()


def test_create_client_enforces_name_and_slug_length(api):
    assert api.post("/clients", json={"name": "x", "slug": "ok-slug"}).status_code == 422
    assert api.post("/clients", json={"name": "x" * 121, "slug": "ok-slug"}).status_code == 422
    assert api.post("/clients", json={"name": "Okay", "slug": "a" * 61}).status_code == 422
    assert api.post("/clients", json={"name": "x" * 120, "slug": "a" * 60}).status_code == 201
    assert api.get("/clients").json()[0]["slug"] == "a" * 60


def test_custom_domain_rejects_malformed_values_and_keeps_existing(api):
    c = make(api)
    assert api.put(f"/clients/{c['id']}/domain", json={"custom_domain": "clinic.example.com"}).status_code == 200
    for bad in ["https://clinic.example.com", "clinic", "bad_name.example.com", "-a.example.com", "a..example.com", "clinic.example.com/path", "clinic.e"]:
        assert api.put(f"/clients/{c['id']}/domain", json={"custom_domain": bad}).status_code == 422, bad
    assert api.get(f"/clients/{c['id']}").json()["custom_domain"] == "clinic.example.com"


def test_new_client_has_empty_draft_that_fails_validation_and_cannot_publish(api):
    c = make(api)
    assert api.get(f"/clients/{c['id']}/draft").json()["data"] == {}
    result = api.get(f"/clients/{c['id']}/validate").json()
    assert result["valid"] is False and result["errors"]
    assert api.post(f"/clients/{c['id']}/publish").status_code == 422
    assert api.get(f"/clients/{c['id']}/versions").json() == []
    assert api.get(f"/clients/{c['id']}").json()["status"] == "draft"


def test_failed_republish_keeps_earlier_version_url_and_status(api, monkeypatch):
    from app import main
    from app.publisher import PublishError

    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    assert api.post(f"/clients/{c['id']}/publish").status_code == 200
    before = api.get(f"/clients/{c['id']}").json()

    class Broken:
        def publish(self, slug, files):
            raise PublishError("boom")

    monkeypatch.setattr(main, "get_publisher", lambda: Broken())
    assert api.post(f"/clients/{c['id']}/publish").status_code == 502
    after = api.get(f"/clients/{c['id']}").json()
    assert after["status"] == "published"
    assert after["site_url"] == before["site_url"]
    assert after["last_published_at"] == before["last_published_at"]
    versions = api.get(f"/clients/{c['id']}/versions").json()
    assert [v["version"] for v in versions] == [1]


def test_version_list_exposes_site_url_matching_the_client(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    published = api.post(f"/clients/{c['id']}/publish").json()
    versions = api.get(f"/clients/{c['id']}/versions").json()
    assert versions[0]["site_url"] == published["client"]["site_url"]
    assert versions[0]["site_url"]


def test_draft_brand_name_is_truncated_and_blank_name_keeps_client_name(api):
    c = make(api)
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "n" * 150}})
    assert api.get(f"/clients/{c['id']}").json()["name"] == "n" * 120
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "   "}})
    assert api.get(f"/clients/{c['id']}").json()["name"] == "n" * 120


def test_every_reserved_slug_and_missing_fields_are_rejected(api):
    from app.schemas import RESERVED

    for word in sorted(RESERVED):
        assert api.post("/clients", json={"name": "Clinic", "slug": word}).status_code == 422
    assert api.post("/clients", json={"name": "Clinic"}).status_code == 422
    assert api.post("/clients", json={"slug": "ok-slug"}).status_code == 422
    assert api.post("/clients", json={}).status_code == 422
    assert api.get("/clients").json() == []


def test_valid_slug_shapes_are_accepted(api):
    for good in ("ab", "a1", "clinic-2", "9-to-5", "a" * 60):
        response = api.post("/clients", json={"name": "Clinic", "slug": good})
        assert response.status_code == 201, good
        assert response.json()["slug"] == good


def test_same_client_can_reset_its_own_domain_and_blank_value_clears_it(api):
    c = make(api, "reset-domain")
    url = f"/clients/{c['id']}/domain"
    assert api.put(url, json={"custom_domain": "reset.example.com"}).status_code == 200
    again = api.put(url, json={"custom_domain": "RESET.example.com"})
    assert again.status_code == 200 and again.json()["custom_domain"] == "reset.example.com"
    assert api.put(url, json={"custom_domain": "   "}).json()["custom_domain"] is None
    assert api.get(f"/clients/{c['id']}").json()["custom_domain"] is None


def test_validate_prunes_blank_fields_and_reports_error_paths(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    sample["contact"]["whatsapp"] = ""
    sample["contact"]["fax"] = None
    api.put(f"/clients/{c['id']}/draft", json=sample)
    assert api.get(f"/clients/{c['id']}/validate").json() == {"valid": True, "errors": []}
    sample.pop("brand")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    result = api.get(f"/clients/{c['id']}/validate").json()
    assert result["valid"] is False
    assert all(e["path"].startswith("/") and e["message"] for e in result["errors"])


def test_custom_domain_rejects_trailing_dot_and_overlong_names(api):
    c = make(api)
    url = f"/clients/{c['id']}/domain"
    assert api.put(url, json={"custom_domain": "clinic.example.com"}).status_code == 200
    long_name = ".".join(["a" * 60] * 5) + ".com"
    for bad in ["clinic.example.com.", long_name, "a.b", "clinic..example.com"]:
        assert api.put(url, json={"custom_domain": bad}).status_code == 422
    assert api.get(f"/clients/{c['id']}").json()["custom_domain"] == "clinic.example.com"


def test_slug_with_uppercase_padding_or_underscore_is_rejected_and_nothing_is_created(api):
    for slug in ("Param-Clinic", " param-clinic", "param-clinic ", "param_clinic", "param clinic"):
        assert api.post("/clients", json={"name": "Param Clinic", "slug": slug}).status_code == 422
    assert api.get("/clients").json() == []


def test_saving_a_draft_after_publish_keeps_status_site_url_and_version_count(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "keep-state")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    assert api.post(f"/clients/{c['id']}/publish").status_code == 200
    before = api.get(f"/clients/{c['id']}").json()
    assert api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "Changed"}}).status_code == 200
    after = api.get(f"/clients/{c['id']}").json()
    assert after["status"] == before["status"] == "published"
    assert after["site_url"] == before["site_url"]
    assert len(api.get(f"/clients/{c['id']}/versions").json()) == 1


def test_saved_draft_round_trips_unchanged_including_unicode(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    sample["brand"]["tagline"] = "Soins de santé – 診療所 – клиника"
    c = make(api, "round-trip")
    assert api.put(f"/clients/{c['id']}/draft", json=sample).json()["data"] == sample
    assert api.get(f"/clients/{c['id']}/draft").json()["data"] == sample


def test_non_numeric_client_and_version_ids_return_422(api):
    c = make(api, "id-shapes")
    for path in ("/clients/abc", "/clients/abc/draft", "/clients/abc/versions", f"/clients/{c['id']}/versions/latest"):
        assert api.get(path).status_code == 422
    assert api.post("/clients/abc/publish").status_code == 422
    assert api.put("/clients/abc/domain", json={"custom_domain": None}).status_code == 422


def test_setting_domain_after_publish_keeps_status_site_url_and_version_count(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "domain-after")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    published = api.post(f"/clients/{c['id']}/publish").json()["client"]
    updated = api.put(f"/clients/{c['id']}/domain", json={"custom_domain": "clinic.example.com"}).json()
    assert updated["custom_domain"] == "clinic.example.com"
    assert updated["status"] == "published"
    assert updated["site_url"] == published["site_url"]
    assert updated["last_published_at"].rstrip("Z") == published["last_published_at"].rstrip("Z")
    assert len(api.get(f"/clients/{c['id']}/versions").json()) == 1


def test_client_responses_never_expose_draft_data(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api)
    api.put(f"/clients/{c['id']}/draft", json=sample)
    expected = {"id", "slug", "name", "status", "site_url", "last_published_at", "custom_domain", "created_at", "updated_at"}
    assert set(api.get(f"/clients/{c['id']}").json()) == expected
    assert set(api.get("/clients").json()[0]) == expected | {"version_count"}


def test_second_publish_replaces_site_files_and_advances_last_published_time(api):
    import os

    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    first = api.post(f"/clients/{c['id']}/publish").json()["client"]
    sample["brand"]["name"] = "Renamed Clinic"
    api.put(f"/clients/{c['id']}/draft", json=sample)
    second = api.post(f"/clients/{c['id']}/publish").json()["client"]
    out = Path(os.environ["PUBLISHED_DIR"]) / "demo-meridian"
    assert (out / "index.html").is_file()
    assert "Renamed Clinic" in (out / "site.config.js").read_text(encoding="utf-8")
    assert second["last_published_at"] >= first["last_published_at"]
    assert second["site_url"] == first["site_url"]


def test_publishing_two_clients_keeps_sites_urls_and_versions_separate(api):
    import os
    from pathlib import Path

    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    first = make(api, "first-clinic")
    second = make(api, "second-clinic")
    for c in (first, second):
        api.put(f"/clients/{c['id']}/draft", json=sample)
    api.post(f"/clients/{first['id']}/publish")
    api.post(f"/clients/{second['id']}/publish")
    api.post(f"/clients/{second['id']}/publish")
    root = Path(os.environ["PUBLISHED_DIR"])
    assert (root / "first-clinic" / "index.html").is_file()
    assert (root / "second-clinic" / "index.html").is_file()
    rows = {c["slug"]: c for c in api.get("/clients").json()}
    assert rows["first-clinic"]["version_count"] == 1
    assert rows["second-clinic"]["version_count"] == 2
    assert rows["first-clinic"]["site_url"] != rows["second-clinic"]["site_url"]


def test_publish_with_empty_draft_is_rejected_and_leaves_client_unpublished(api):
    c = make(api)
    response = api.post(f"/clients/{c['id']}/publish")
    assert response.status_code == 422
    assert api.get(f"/clients/{c['id']}/versions").json() == []
    after = api.get(f"/clients/{c['id']}").json()
    assert after["status"] == "draft"
    assert after["site_url"] is None
    assert after["last_published_at"] is None


def test_republishing_an_edited_draft_keeps_earlier_version_data_intact(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    api.post(f"/clients/{c['id']}/publish")
    edited = json.loads(json.dumps(sample))
    edited["brand"]["name"] = "Renamed Clinic"
    api.put(f"/clients/{c['id']}/draft", json=edited)
    assert api.post(f"/clients/{c['id']}/publish").json()["version"] == 2
    assert api.get(f"/clients/{c['id']}/versions/1").json()["brand"]["name"] == sample["brand"]["name"]
    assert api.get(f"/clients/{c['id']}/versions/2").json()["brand"]["name"] == "Renamed Clinic"


def test_duplicate_slug_create_is_rejected_and_keeps_original_client(api):
    first = make(api)
    assert api.post("/clients", json={"name": "Impostor", "slug": "param-clinic"}).status_code == 409
    listed = api.get("/clients").json()
    assert [(c["id"], c["name"]) for c in listed] == [(first["id"], "Param Clinic")]
    assert api.post("/clients", json={"name": "Second", "slug": "second-clinic"}).status_code == 201


def test_three_publishes_number_versions_in_order_and_list_counts_them(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    numbers = [api.post(f"/clients/{c['id']}/publish").json()["version"] for _ in range(3)]
    assert numbers == [1, 2, 3]
    assert [v["version"] for v in api.get(f"/clients/{c['id']}/versions").json()] == [3, 2, 1]
    assert api.get("/clients").json()[0]["version_count"] == 3


def test_draft_brand_name_renames_client_but_blank_name_does_not(api):
    c = make(api)
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "  Renamed Clinic  "}})
    assert api.get(f"/clients/{c['id']}").json()["name"] == "Renamed Clinic"
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "   "}})
    assert api.get(f"/clients/{c['id']}").json()["name"] == "Renamed Clinic"


def test_unpublished_client_has_no_versions_and_zero_count(api):
    c = make(api)
    assert api.get(f"/clients/{c['id']}/versions").json() == []
    assert api.get(f"/clients/{c['id']}/versions/1").status_code == 404
    item = api.get("/clients").json()[0]
    assert item["version_count"] == 0 and item["site_url"] is None and item["last_published_at"] is None


def test_non_integer_client_and_version_ids_return_422(api):
    c = api.post("/clients", json={"name": "A Clinic", "slug": "a-clinic"}).json()
    assert api.get("/clients/abc").status_code == 422
    assert api.post("/clients/abc/publish").status_code == 422
    assert api.get(f"/clients/{c['id']}/versions/x").status_code == 422
    assert api.get(f"/clients/{c['id']}").status_code == 200


def test_rejected_oversized_draft_keeps_stored_draft_and_name(api, monkeypatch):
    from app import config

    c = make(api)
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "Kept Name"}})
    monkeypatch.setattr(config, "MAX_DRAFT_BYTES", 100)
    assert api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "y" * 500}}).status_code == 413
    assert api.get(f"/clients/{c['id']}/draft").json()["data"] == {"brand": {"name": "Kept Name"}}
    assert api.get(f"/clients/{c['id']}").json()["name"] == "Kept Name"


def test_validate_does_not_modify_the_stored_draft_or_publish_state(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    sample["contact"]["fax"] = None
    api.put(f"/clients/{c['id']}/draft", json=sample)
    before = api.get(f"/clients/{c['id']}/draft").json()
    api.get(f"/clients/{c['id']}/validate")
    assert api.get(f"/clients/{c['id']}/draft").json() == before
    client = api.get(f"/clients/{c['id']}").json()
    assert client["status"] == "draft" and client["site_url"] is None
    assert api.get(f"/clients/{c['id']}/versions").json() == []


def test_chunked_oversized_draft_without_content_length_is_rejected(api, monkeypatch):
    from app import config

    c = make(api)
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "Kept Name"}})
    monkeypatch.setattr(config, "MAX_DRAFT_BYTES", 100)
    body = json.dumps({"brand": {"name": "y" * 500}}).encode()
    r = api.put(f"/clients/{c['id']}/draft", content=iter([body[:50], body[50:]]), headers={"Content-Type": "application/json"})
    assert r.status_code == 413
    assert api.get(f"/clients/{c['id']}/draft").json()["data"] == {"brand": {"name": "Kept Name"}}


def test_create_client_rejects_non_string_and_null_fields(api):
    assert api.post("/clients", json={"name": None, "slug": "ok-slug"}).status_code == 422
    assert api.post("/clients", json={"name": "Okay", "slug": 123}).status_code == 422
    assert api.post("/clients", json={"name": ["Okay"], "slug": "ok-slug"}).status_code == 422
    assert api.get("/clients").json() == []


def test_custom_domain_rejects_ip_wildcard_numeric_tld_and_non_string_values(api):
    c = make(api)
    url = f"/clients/{c['id']}/domain"
    assert api.put(url, json={"custom_domain": "clinic.example.com"}).status_code == 200
    for bad in ["192.168.0.1", "*.example.com", "clinic.example.123", "clinic.example.com:8080", "cli nic.example.com", 123, ["a.example.com"]]:
        assert api.put(url, json={"custom_domain": bad}).status_code == 422, bad
    assert api.get(f"/clients/{c['id']}").json()["custom_domain"] == "clinic.example.com"


def test_zero_and_negative_version_numbers_return_404_for_a_published_client(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    api.post(f"/clients/{c['id']}/publish")
    for number in (0, -1):
        assert api.get(f"/clients/{c['id']}/versions/{number}").status_code == 404
    assert api.get(f"/clients/{c['id']}/versions/1").status_code == 200


def test_unsupported_methods_return_405_and_change_nothing(api):
    c = make(api)
    assert api.delete(f"/clients/{c['id']}").status_code == 405
    assert api.put(f"/clients/{c['id']}").status_code == 405
    assert api.get(f"/clients/{c['id']}/publish").status_code == 405
    assert api.post(f"/clients/{c['id']}/draft", json={}).status_code == 405
    assert [x["slug"] for x in api.get("/clients").json()] == ["param-clinic"]


def test_validate_reports_wrong_typed_values_with_sorted_paths_instead_of_failing(api):
    c = make(api)
    api.put(f"/clients/{c['id']}/draft", json={"brand": "not an object", "doctors": {"a": 1}})
    response = api.get(f"/clients/{c['id']}/validate")
    assert response.status_code == 200
    body = response.json()
    assert body["valid"] is False
    paths = [e["path"] for e in body["errors"]]
    assert "/brand" in paths
    assert paths == sorted(paths, key=lambda p: p.split("/")[1:])
    assert api.post(f"/clients/{c['id']}/publish").status_code == 422


def test_publish_with_undecodable_image_returns_422_and_changes_nothing(api):
    from pathlib import Path
    import os

    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    sample["brand"]["logo"] = "data:image/png;base64,!!!notbase64!!!"
    c = make(api, "bad-image-clinic")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    response = api.post(f"/clients/{c['id']}/publish")
    assert response.status_code == 422
    assert api.get(f"/clients/{c['id']}/versions").json() == []
    after = api.get(f"/clients/{c['id']}").json()
    assert after["status"] == "draft" and after["site_url"] is None and after["last_published_at"] is None
    assert not (Path(os.environ["PUBLISHED_DIR"]) / "bad-image-clinic").exists()


def test_domain_conflict_is_detected_case_insensitively_and_leaves_other_client_alone(api):
    a = make(api, "first-clinic")
    b = make(api, "second-clinic")
    assert api.put(f"/clients/{a['id']}/domain", json={"custom_domain": "clinic.example.com"}).status_code == 200
    assert api.put(f"/clients/{b['id']}/domain", json={"custom_domain": "  Clinic.Example.COM "}).status_code == 409
    assert api.get(f"/clients/{b['id']}").json()["custom_domain"] is None
    assert api.get(f"/clients/{a['id']}").json()["custom_domain"] == "clinic.example.com"


def test_draft_with_unstorable_values_is_rejected_and_kept_unchanged(api):
    c = make(api)
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "Kept"}})
    headers = {"Content-Type": "application/json"}
    for body in (b'{"a":"\\ud800"}', b'{"brand":{"name":"x\\udfff"}}', b'{"a":NaN}', b'{"a":-Infinity}', b'{"a":1e999}'):
        response = api.put(f"/clients/{c['id']}/draft", content=body, headers=headers)
        assert response.status_code == 422, body
    assert api.get(f"/clients/{c['id']}/draft").json()["data"] == {"brand": {"name": "Kept"}}
    assert api.get(f"/clients/{c['id']}").json()["name"] == "Kept"


@pytest.mark.parametrize("slug", ["param-clinic\n", "settings\n", "admin\n"])
def test_slug_with_trailing_newline_is_rejected(api, slug):
    assert api.post("/clients", json={"name": "Other", "slug": slug}).status_code == 422
    assert api.get("/clients").json() == []


@pytest.mark.parametrize("huge", [2**31, 10**20, -(10**20)])
def test_out_of_range_ids_return_404(api, huge):
    c = make(api)
    assert api.get(f"/clients/{huge}").status_code == 404
    assert api.get(f"/clients/{huge}/draft").status_code == 404
    assert api.put(f"/clients/{huge}/draft", json={}).status_code == 404
    assert api.post(f"/clients/{huge}/publish").status_code == 404
    assert api.get(f"/clients/{c['id']}/versions/{huge}").status_code == 404


def test_client_name_is_trimmed_and_blank_names_are_rejected(api):
    for name in ("  ", "\t\n ", " a "):
        assert api.post("/clients", json={"name": name, "slug": "blank-name"}).status_code == 422
    assert api.get("/clients").json() == []
    created = api.post("/clients", json={"name": "  Param Clinic \n", "slug": "padded-name"})
    assert created.status_code == 201
    assert created.json()["name"] == "Param Clinic"


def test_nul_characters_are_rejected(api):
    assert api.post("/clients", json={"name": "Bad\u0000Name", "slug": "nul-clinic"}).status_code == 422
    assert api.get("/clients").json() == []
    client_id = make(api)["id"]
    url = f"/clients/{client_id}/draft"
    kept = {"brand": {"name": "Kept Name"}, "note": "literal \\u0000 text"}
    assert api.put(url, json=kept).status_code == 200
    for bad in ({"brand": {"name": "A\u0000B"}}, {"items": [{"text": "\u0000"}]}, {"a\u0000b": 1}):
        assert api.put(url, json=bad).status_code == 422
    assert api.get(url).json()["data"] == kept


def test_deeply_nested_draft_is_rejected_and_kept_unchanged(api):
    client_id = make(api)["id"]
    url = f"/clients/{client_id}/draft"
    kept = json.loads('{"a":' + "[" * 31 + "]" * 31 + "}")
    assert api.put(url, json=kept).status_code == 200
    for depth in (32, 500, 5000):
        body = '{"a":' + "[" * depth + "]" * depth + "}"
        assert api.put(url, content=body, headers={"Content-Type": "application/json"}).status_code == 422
    assert api.get(url).json()["data"] == kept
    assert api.get(f"/clients/{client_id}/validate").status_code == 200


def test_github_io_addresses_are_rejected_as_custom_domains(api):
    created = api.post("/clients", json={"name": "Pages Domain", "slug": "pages-domain"}).json()
    url = f"/clients/{created['id']}/domain"
    assert api.put(url, json={"custom_domain": "clinic.example.com"}).status_code == 200
    for value in ("owner.github.io", " Owner.GitHub.IO ", "a.owner.github.io"):
        assert api.put(url, json={"custom_domain": value}).status_code == 422
    assert api.get(f"/clients/{created['id']}").json()["custom_domain"] == "clinic.example.com"
    assert api.put(url, json={"custom_domain": "mygithub.io"}).status_code == 200


@pytest.mark.parametrize(
    "method,url,body",
    [
        ("post", "/clients", '{"name": "a\\ud800b", "slug": "cd"}'),
        ("post", "/clients", '{"name": NaN, "slug": "cd"}'),
        ("post", "/clients", '{"name": "cd", "slug": "\\ud800x"}'),
        ("put", "/clients/1/draft", "[Infinity]"),
        ("put", "/clients/1/draft", '"\\ud800"'),
        ("put", "/clients/1/domain", '{"custom_domain": "\\ud800"}'),
        ("put", "/clients/1/domain", '{"custom_domain": NaN}'),
    ],
)
def test_invalid_request_with_unencodable_input_returns_422(api, method, url, body):
    api.post("/clients", json={"name": "Alpha", "slug": "alpha"})
    before = api.get("/clients").json()
    headers = {"Content-Type": "application/json"}
    response = api.request(method, url, content=body, headers=headers)
    assert response.status_code == 422
    assert response.json()["detail"][0]["msg"]
    assert api.get("/clients").json() == before


def test_read_limit_falls_back_to_default_for_blank_invalid_or_non_positive_values(monkeypatch):
    from app import config

    for value in ("", "  ", "abc", "1.5", "0", "-5"):
        monkeypatch.setenv("MAX_DRAFT_BYTES", value)
        assert config.read_limit("MAX_DRAFT_BYTES", 123) == 123
    monkeypatch.setenv("MAX_DRAFT_BYTES", " 2048 ")
    assert config.read_limit("MAX_DRAFT_BYTES", 123) == 2048
    monkeypatch.delenv("MAX_DRAFT_BYTES")
    assert config.read_limit("MAX_DRAFT_BYTES", 123) == 123


def test_non_object_draft_bodies_are_rejected_and_keep_the_stored_draft(api):
    c = make(api, "shape-clinic")
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "Shape Clinic"}})
    for body in ("[]", "[1, 2]", '"text"', "42", "null", "true"):
        response = api.put(f"/clients/{c['id']}/draft", content=body, headers={"Content-Type": "application/json"})
        assert response.status_code == 422
    assert api.get(f"/clients/{c['id']}/draft").json()["data"] == {"brand": {"name": "Shape Clinic"}}


def test_draft_exactly_at_the_size_limit_is_accepted_and_one_byte_over_is_rejected(api, monkeypatch):
    from app import config

    c = make(api)
    url = f"/clients/{c['id']}/draft"
    body = {"brand": {"name": "x" * 50}}
    size = len(json.dumps(body, ensure_ascii=False).encode())
    monkeypatch.setattr(config, "MAX_DRAFT_BYTES", size)
    assert api.put(url, json=body).status_code == 200
    over = {"brand": {"name": "x" * 51}}
    assert api.put(url, json=over).status_code == 413
    assert api.get(url).json()["data"] == body


def test_malformed_or_empty_draft_bodies_are_rejected_and_keep_the_stored_draft(api):
    c = make(api, "broken-body-clinic")
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "Broken Body Clinic"}})
    for body in ("", "{", '{"brand": }', "not json", "{'brand': 1}"):
        response = api.put(f"/clients/{c['id']}/draft", content=body, headers={"Content-Type": "application/json"})
        assert response.status_code == 422
    assert api.get(f"/clients/{c['id']}/draft").json()["data"] == {"brand": {"name": "Broken Body Clinic"}}


def test_saving_a_draft_for_an_unknown_client_returns_404_and_creates_nothing(api):
    assert api.put("/clients/999/draft", json={"brand": {"name": "Ghost Clinic"}}).status_code == 404
    assert api.get("/clients").json() == []


def test_publishing_moves_the_client_to_the_top_of_the_list(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    first = make(api, "demo-meridian")
    make(api, "other-clinic")
    api.put(f"/clients/{first['id']}/draft", json=sample)
    assert api.post(f"/clients/{first['id']}/publish").status_code == 200
    assert [c["slug"] for c in api.get("/clients").json()] == ["demo-meridian", "other-clinic"]


def test_custom_domain_label_and_total_length_boundaries(api):
    c = make(api, "length-domain")
    url = f"/clients/{c['id']}/domain"
    assert api.put(url, json={"custom_domain": "a" * 63 + ".com"}).status_code == 200
    assert api.put(url, json={"custom_domain": "a" * 64 + ".com"}).status_code == 422
    assert api.put(url, json={"custom_domain": "a" * 63 + ".com"}).json()["custom_domain"] == "a" * 63 + ".com"
    just_fits = ".".join(["a" * 60] * 4) + "." + "b" * 9
    assert len(just_fits) == 253
    assert api.put(url, json={"custom_domain": just_fits}).status_code == 200
    assert api.put(url, json={"custom_domain": just_fits + "b"}).status_code == 422
    assert api.get(f"/clients/{c['id']}").json()["custom_domain"] == just_fits


def test_publish_response_has_only_client_and_version_with_matching_list_entry(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-shape")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    body = api.post(f"/clients/{c['id']}/publish").json()
    assert set(body) == {"client", "version"}
    assert body["version"] == 1
    assert body["client"]["site_url"] and body["client"]["last_published_at"]
    assert "draft" not in body["client"]
    listed = api.get("/clients").json()[0]
    assert listed["id"] == c["id"]
    assert listed["version_count"] == body["version"]
    assert listed["site_url"] == body["client"]["site_url"]


def test_retry_after_failed_publish_succeeds_as_version_one(api, monkeypatch):
    from app import main
    from app.publisher import PublishError

    real = main.get_publisher

    class Broken:
        def publish(self, slug, files):
            raise PublishError("boom")

    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-retry")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    monkeypatch.setattr(main, "get_publisher", lambda: Broken())
    assert api.post(f"/clients/{c['id']}/publish").status_code == 502
    monkeypatch.setattr(main, "get_publisher", real)
    body = api.post(f"/clients/{c['id']}/publish").json()
    assert body["version"] == 1
    assert [v["version"] for v in api.get(f"/clients/{c['id']}/versions").json()] == [1]


def test_version_list_entries_carry_only_version_url_and_time(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-version-shape")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    published = api.post(f"/clients/{c['id']}/publish").json()["client"]
    entries = api.get(f"/clients/{c['id']}/versions").json()
    assert len(entries) == 1
    assert set(entries[0]) == {"version", "site_url", "created_at"}
    assert entries[0]["site_url"] == published["site_url"]


def test_every_client_route_returns_404_for_an_unknown_client_and_creates_nothing(api):
    assert api.get("/clients/4242").status_code == 404
    assert api.get("/clients/4242/draft").status_code == 404
    assert api.get("/clients/4242/validate").status_code == 404
    assert api.get("/clients/4242/versions").status_code == 404
    assert api.get("/clients/4242/versions/1").status_code == 404
    assert api.post("/clients/4242/publish").status_code == 404
    assert api.get("/clients").json() == []


def test_saving_a_draft_moves_the_client_to_the_top_of_the_list(api):
    first = make(api, "first-clinic")
    second = make(api, "second-clinic")
    assert [c["slug"] for c in api.get("/clients").json()] == ["second-clinic", "first-clinic"]
    assert api.put(f"/clients/{first['id']}/draft", json={"brand": {"name": "First Clinic"}}).status_code == 200
    assert [c["slug"] for c in api.get("/clients").json()] == ["first-clinic", "second-clinic"]
    assert api.get(f"/clients/{second['id']}").json()["name"] == "Param Clinic"


def test_create_and_list_responses_carry_exactly_the_documented_fields(api):
    created = make(api, "shape-clinic")
    base = {"id", "slug", "name", "status", "site_url", "last_published_at", "custom_domain", "created_at", "updated_at"}
    assert set(created) == base
    rows = api.get("/clients").json()
    assert len(rows) == 1 and set(rows[0]) == base | {"version_count"}
    assert rows[0]["version_count"] == 0 and rows[0]["custom_domain"] is None


def test_setting_a_domain_moves_the_client_to_the_top_of_the_list(api):
    first = make(api, "domain-first")
    make(api, "domain-second")
    assert [c["slug"] for c in api.get("/clients").json()] == ["domain-second", "domain-first"]
    assert api.put(f"/clients/{first['id']}/domain", json={"custom_domain": "first.example.com"}).status_code == 200
    rows = api.get("/clients").json()
    assert [c["slug"] for c in rows] == ["domain-first", "domain-second"]
    assert rows[0]["custom_domain"] == "first.example.com" and rows[1]["custom_domain"] is None


def test_version_numbers_are_scoped_to_their_own_client(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    first = make(api, "scope-first")
    second = make(api, "scope-second")
    for c in (first, second):
        api.put(f"/clients/{c['id']}/draft", json=sample)
    api.post(f"/clients/{first['id']}/publish")
    api.post(f"/clients/{first['id']}/publish")
    api.post(f"/clients/{second['id']}/publish")
    assert api.get(f"/clients/{first['id']}/versions/2").status_code == 200
    assert api.get(f"/clients/{second['id']}/versions/2").status_code == 404
    assert api.get(f"/clients/{second['id']}/versions/1").status_code == 200
    assert [v["version"] for v in api.get(f"/clients/{second['id']}/versions").json()] == [1]


def test_invalid_edit_after_publish_fails_validation_but_keeps_published_state(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "broken-after")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    api.post(f"/clients/{c['id']}/publish")
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "Only A Name"}})
    assert api.get(f"/clients/{c['id']}/validate").json()["valid"] is False
    assert api.post(f"/clients/{c['id']}/publish").status_code == 422
    row = api.get(f"/clients/{c['id']}").json()
    assert row["status"] == "published"
    assert [v["version"] for v in api.get(f"/clients/{c['id']}/versions").json()] == [1]
    assert api.get(f"/clients/{c['id']}/versions/1").json()["brand"]["name"] == sample["brand"]["name"]


def test_validating_a_draft_changes_nothing_and_does_not_reorder_the_list(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    a = make(api, "validate-first")
    b = make(api, "validate-second")
    api.put(f"/clients/{a['id']}/draft", json=sample)
    api.put(f"/clients/{b['id']}/draft", json=sample)
    before = api.get("/clients").json()
    draft_before = api.get(f"/clients/{a['id']}/draft").json()
    result = api.get(f"/clients/{a['id']}/validate")
    assert result.status_code == 200 and result.json()["valid"] is True
    assert api.get("/clients").json() == before
    assert [c["slug"] for c in before] == ["validate-second", "validate-first"]
    assert api.get(f"/clients/{a['id']}/draft").json() == draft_before


def test_read_only_gets_do_not_reorder_the_client_list(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    a = make(api, "readonly-first")
    b = make(api, "readonly-second")
    api.put(f"/clients/{a['id']}/draft", json=sample)
    api.put(f"/clients/{b['id']}/draft", json=sample)
    api.post(f"/clients/{a['id']}/publish")
    api.post(f"/clients/{b['id']}/publish")
    api.put(f"/clients/{b['id']}/draft", json=sample)
    before = api.get("/clients").json()
    for path in ("", "/draft", "/versions", "/versions/1"):
        assert api.get(f"/clients/{a['id']}{path}").status_code == 200
    assert api.get("/clients").json() == before
    assert [c["slug"] for c in before] == ["readonly-second", "readonly-first"]


def test_saving_a_draft_keeps_the_custom_domain_and_domain_change_keeps_the_draft(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "domain-and-draft")
    api.put(f"/clients/{c['id']}/domain", json={"custom_domain": "clinic.example.com"})
    api.put(f"/clients/{c['id']}/draft", json=sample)
    assert api.get(f"/clients/{c['id']}").json()["custom_domain"] == "clinic.example.com"
    api.put(f"/clients/{c['id']}/domain", json={"custom_domain": "other.example.com"})
    assert api.get(f"/clients/{c['id']}/draft").json()["data"] == sample


def test_client_name_is_trimmed_and_nul_names_are_rejected(api):
    created = api.post("/clients", json={"name": "  Padded Clinic  ", "slug": "padded-clinic"})
    assert created.status_code == 201
    assert created.json()["name"] == "Padded Clinic"
    assert api.post("/clients", json={"name": "Bad\x00Name", "slug": "nul-clinic"}).status_code == 422
    assert api.post("/clients", json={"name": "   ", "slug": "blank-clinic"}).status_code == 422
    assert [c["slug"] for c in api.get("/clients").json()] == ["padded-clinic"]


def test_published_version_data_is_frozen_when_the_draft_changes_later(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "frozen-version")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    assert api.post(f"/clients/{c['id']}/publish").status_code == 200
    stored = api.get(f"/clients/{c['id']}/versions/1").json()
    changed = json.loads(json.dumps(sample))
    changed["brand"]["name"] = "Renamed After Publish"
    assert api.put(f"/clients/{c['id']}/draft", json=changed).status_code == 200
    assert api.get(f"/clients/{c['id']}/versions/1").json() == stored
    assert stored["brand"]["name"] == sample["brand"]["name"]


def test_client_create_length_boundaries_and_non_string_values(api):
    post = lambda body: api.post("/clients", json=body).status_code
    assert post({"name": "ab", "slug": "ab"}) == 201
    assert post({"name": "a", "slug": "one-char"}) == 422
    assert post({"name": "n" * 120, "slug": "s" * 60}) == 201
    assert post({"name": "n" * 121, "slug": "long-name"}) == 422
    assert post({"name": "Valid", "slug": "s" * 61}) == 422
    assert post({"name": "Valid", "slug": "a"}) == 422
    for bad in (5, None, ["x"], {"a": 1}):
        assert post({"name": bad, "slug": "bad-name"}) == 422
        assert post({"name": "Valid", "slug": bad}) == 422
    assert post({"name": "Valid"}) == 422
    assert post({"slug": "no-name"}) == 422
    assert [c["slug"] for c in api.get("/clients").json()].count("bad-name") == 0
    assert len(api.get("/clients").json()) == 2


@pytest.mark.parametrize("body", ["[]", '"text"', "42", "null", "true"])
def test_draft_body_that_is_not_an_object_is_rejected_and_keeps_stored_draft(api, body):
    c = make(api, "non-object-draft")
    url = f"/clients/{c['id']}/draft"
    assert api.put(url, json={"brand": {"name": "Kept Clinic"}}).status_code == 200
    bad = api.put(url, content=body, headers={"Content-Type": "application/json"})
    assert bad.status_code == 422
    assert api.get(url).json()["data"] == {"brand": {"name": "Kept Clinic"}}


@pytest.mark.parametrize("body", ['{"brand": ', "{'brand': {}}", "not json", ""])
def test_malformed_json_draft_body_is_rejected_and_keeps_stored_draft(api, body):
    c = make(api, "malformed-draft")
    url = f"/clients/{c['id']}/draft"
    assert api.put(url, json={"brand": {"name": "Kept Clinic"}}).status_code == 200
    bad = api.put(url, content=body, headers={"Content-Type": "application/json"})
    assert bad.status_code == 422
    assert api.get(url).json()["data"] == {"brand": {"name": "Kept Clinic"}}


def test_ip_addresses_and_numeric_top_levels_are_rejected_as_custom_domains(api):
    created = make(api, "ip-domain")
    url = f"/clients/{created['id']}/domain"
    assert api.put(url, json={"custom_domain": "clinic.example.com"}).status_code == 200
    for value in ("192.168.1.1", "10.0.0.1", "clinic.example.123", "localhost", "clinic.example.c0m"):
        assert api.put(url, json={"custom_domain": value}).status_code == 422
    assert api.get(f"/clients/{created['id']}").json()["custom_domain"] == "clinic.example.com"


def test_draft_brand_name_is_trimmed_and_non_string_names_leave_client_name_unchanged(api):
    c = make(api)
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "  Padded Clinic  "}})
    assert api.get(f"/clients/{c['id']}").json()["name"] == "Padded Clinic"
    for value in (7, True, ["x"], {"a": 1}):
        assert api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": value}}).status_code == 200
        assert api.get(f"/clients/{c['id']}").json()["name"] == "Padded Clinic"
    api.put(f"/clients/{c['id']}/draft", json={"brand": "text"})
    assert api.get(f"/clients/{c['id']}").json()["name"] == "Padded Clinic"


@pytest.mark.parametrize("version", [0, -1, 2])
def test_zero_negative_and_missing_version_numbers_return_404_for_a_published_client(api, version):
    sample = json.loads(SAMPLE.read_text())
    c = make(api)
    api.put(f"/clients/{c['id']}/draft", json=sample)
    assert api.post(f"/clients/{c['id']}/publish").status_code == 200
    assert api.get(f"/clients/{c['id']}/versions/{version}").status_code == 404
    assert api.get(f"/clients/{c['id']}/versions/1").status_code == 200


def test_republishing_an_unchanged_draft_writes_identical_files_and_no_leftovers(api):
    import os
    from pathlib import Path

    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "repeat-clinic")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    root = Path(os.environ["PUBLISHED_DIR"])
    out = root / "repeat-clinic"

    def snapshot():
        return {str(p.relative_to(out)): p.read_bytes() for p in sorted(out.rglob("*")) if p.is_file()}

    assert api.post(f"/clients/{c['id']}/publish").status_code == 200
    first = snapshot()
    assert api.post(f"/clients/{c['id']}/publish").status_code == 200
    assert snapshot() == first
    assert sorted(p.name for p in root.iterdir() if p.name.startswith(".repeat-clinic")) == []


def test_versions_are_isolated_between_clients(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    a = make(api, "isolated-first")
    b = make(api, "isolated-second")
    api.put(f"/clients/{a['id']}/draft", json=sample)
    assert api.post(f"/clients/{a['id']}/publish").status_code == 200
    assert api.get(f"/clients/{a['id']}/versions/1").status_code == 200
    assert api.get(f"/clients/{b['id']}/versions/1").status_code == 404
    assert api.get(f"/clients/{b['id']}/versions").json() == []
    assert [c["version_count"] for c in api.get("/clients").json() if c["id"] == b["id"]] == [0]


def test_publishing_leaves_the_stored_draft_data_unchanged(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "draft-kept")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    before = api.get(f"/clients/{c['id']}/draft").json()["data"]
    assert api.post(f"/clients/{c['id']}/publish").status_code == 200
    assert api.get(f"/clients/{c['id']}/draft").json()["data"] == before


@pytest.mark.parametrize("bad", ["clinic.example.com.", "https://clinic.example.com", "clinic.example.com/path", "clinic.example.com:8080", "user@clinic.example.com", "*.example.com"])
def test_domains_with_scheme_path_port_or_wildcard_are_rejected_and_stored_domain_is_kept(api, bad):
    c = make(api, "domain-shapes")
    url = f"/clients/{c['id']}/domain"
    assert api.put(url, json={"custom_domain": "clinic.example.com"}).status_code == 200
    assert api.put(url, json={"custom_domain": bad}).status_code == 422
    assert api.get(f"/clients/{c['id']}").json()["custom_domain"] == "clinic.example.com"


def test_bare_github_io_is_rejected_as_a_custom_domain_and_stored_domain_is_kept(api):
    c = make(api, "bare-pages")
    url = f"/clients/{c['id']}/domain"
    assert api.put(url, json={"custom_domain": "clinic.example.com"}).status_code == 200
    for value in ("github.io", " GitHub.IO "):
        assert api.put(url, json={"custom_domain": value}).status_code == 422
    assert api.get(f"/clients/{c['id']}").json()["custom_domain"] == "clinic.example.com"


def test_same_embedded_image_used_twice_publishes_one_asset_file_referenced_by_both(api):
    import base64
    import os

    raw = b"\x89PNG\r\n\x1a\n" + b"\x01" * 48
    data_url = "data:image/png;base64," + base64.b64encode(raw).decode()
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    sample["brand"]["logo"] = {"src": data_url, "alt": "Logo"}
    sample["hospitals"][0]["gallery"][0]["src"] = data_url
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    assert api.post(f"/clients/{c['id']}/publish").status_code == 200
    out = Path(os.environ["PUBLISHED_DIR"]) / "demo-meridian"
    assets = list((out / "assets").glob("*.png"))
    assert len(assets) == 1 and assets[0].read_bytes() == raw
    config = (out / "site.config.js").read_text(encoding="utf-8")
    assert config.count(f"assets/{assets[0].name}") >= 2
    assert "data:image" not in config


def test_publish_with_scripted_svg_returns_422_and_writes_nothing(api):
    import base64
    import os
    from pathlib import Path

    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    markup = b"<svg xmlns='http://www.w3.org/2000/svg'><script>alert(1)</script></svg>"
    sample["brand"]["logo"] = {"src": "data:image/svg+xml;base64," + base64.b64encode(markup).decode(), "alt": "Logo"}
    c = make(api, "scripted-svg-clinic")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    response = api.post(f"/clients/{c['id']}/publish")
    assert response.status_code == 422
    assert "SVG" in response.json()["detail"]
    assert api.get(f"/clients/{c['id']}/versions").json() == []
    after = api.get(f"/clients/{c['id']}").json()
    assert after["status"] == "draft" and after["site_url"] is None
    assert not (Path(os.environ["PUBLISHED_DIR"]) / "scripted-svg-clinic").exists()


def test_client_ids_outside_the_valid_range_return_404_or_422_on_every_route(api):
    api.post("/clients", json={"name": "A Clinic", "slug": "a-clinic"})
    routes = (
        ("get", "/clients/{}", None),
        ("get", "/clients/{}/draft", None),
        ("get", "/clients/{}/versions", None),
        ("post", "/clients/{}/publish", None),
        ("put", "/clients/{}/domain", {"custom_domain": None}),
    )
    for bad in ("0", "-1", str(2**31), str(2**63), str(2**200)):
        for method, path, body in routes:
            kwargs = {"json": body} if body is not None else {}
            assert getattr(api, method)(path.format(bad), **kwargs).status_code == 404
    for bad in ("abc", "1.5", "1e3"):
        for method, path, body in routes:
            kwargs = {"json": body} if body is not None else {}
            assert getattr(api, method)(path.format(bad), **kwargs).status_code == 422
    assert api.get("/clients/1").status_code == 200
    assert api.get("/clients/1/versions").json() == []


def test_duplicate_slug_create_returns_409_and_keeps_the_existing_client_unchanged(api):
    first = api.post("/clients", json={"name": "First Clinic", "slug": "dup-clinic"}).json()
    assert api.post("/clients", json={"name": "Second Clinic", "slug": "dup-clinic"}).status_code == 409
    rows = api.get("/clients").json()
    assert len(rows) == 1
    assert rows[0]["id"] == first["id"] and rows[0]["name"] == "First Clinic"
    assert api.post("/clients", json={"name": "Third Clinic", "slug": "other-clinic"}).status_code == 201
    assert len(api.get("/clients").json()) == 2


def test_list_exposes_custom_domain_and_status_per_client(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    plain = make(api, "plain-clinic")
    live = make(api, "domain-clinic")
    assert api.put(f"/clients/{live['id']}/domain", json={"custom_domain": "Clinic.Example.com"}).status_code == 200
    api.put(f"/clients/{live['id']}/draft", json=sample)
    assert api.post(f"/clients/{live['id']}/publish").status_code == 200
    rows = {row["slug"]: row for row in api.get("/clients").json()}
    assert rows["plain-clinic"]["custom_domain"] is None and rows["plain-clinic"]["status"] == "draft"
    assert rows["domain-clinic"]["custom_domain"] == "clinic.example.com"
    assert rows["domain-clinic"]["status"] == "published" and rows["domain-clinic"]["version_count"] == 1
    assert plain["id"] != live["id"]


def test_version_numbers_are_read_per_client_and_never_cross_clients(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    first = make(api, "first-clinic")
    second = make(api, "second-clinic")
    api.put(f"/clients/{first['id']}/draft", json=sample)
    assert api.post(f"/clients/{first['id']}/publish").status_code == 200
    assert api.get(f"/clients/{first['id']}/versions/1").status_code == 200
    assert api.get(f"/clients/{second['id']}/versions/1").status_code == 404
    assert api.get(f"/clients/{second['id']}/versions").json() == []
    assert api.get(f"/clients/{second['id']}").json()["status"] == "draft"


def test_a_cleared_custom_domain_can_be_taken_by_another_client(api):
    a = make(api, "free-one")
    b = make(api, "free-two")
    body = {"custom_domain": "moving.example.com"}
    assert api.put(f"/clients/{a['id']}/domain", json=body).status_code == 200
    assert api.put(f"/clients/{b['id']}/domain", json=body).status_code == 409
    assert api.put(f"/clients/{a['id']}/domain", json={"custom_domain": None}).status_code == 200
    assert api.put(f"/clients/{b['id']}/domain", json=body).status_code == 200
    assert api.put(f"/clients/{a['id']}/domain", json=body).status_code == 409
    assert api.get(f"/clients/{a['id']}").json()["custom_domain"] is None
    assert api.get(f"/clients/{b['id']}").json()["custom_domain"] == "moving.example.com"


def test_version_list_items_expose_only_version_site_url_and_created_at(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    published = api.post(f"/clients/{c['id']}/publish").json()
    items = api.get(f"/clients/{c['id']}/versions").json()
    assert len(items) == 1
    assert set(items[0]) == {"version", "site_url", "created_at"}
    assert items[0]["version"] == 1
    assert items[0]["site_url"] == published["client"]["site_url"]


def test_version_numbers_are_counted_per_client(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    first = make(api, "first-clinic")
    second = make(api, "second-clinic")
    for client in (first, second):
        api.put(f"/clients/{client['id']}/draft", json=sample)
    api.post(f"/clients/{first['id']}/publish")
    api.post(f"/clients/{first['id']}/publish")
    out = api.post(f"/clients/{second['id']}/publish").json()
    assert out["version"] == 1
    assert [v["version"] for v in api.get(f"/clients/{second['id']}/versions").json()] == [1]
    assert api.get(f"/clients/{second['id']}/versions/2").status_code == 404


def test_client_name_is_trimmed_and_blank_or_nul_names_are_rejected_without_creating_clients(api):
    created = api.post("/clients", json={"name": "  Trim Clinic  ", "slug": "trim-clinic"})
    assert created.status_code == 201
    assert created.json()["name"] == "Trim Clinic"
    for bad in ("   ", " a ", "Bad\x00Name"):
        assert api.post("/clients", json={"name": bad, "slug": "other-clinic"}).status_code == 422
    assert [c["slug"] for c in api.get("/clients").json()] == ["trim-clinic"]


def test_non_object_draft_bodies_are_rejected_and_keep_the_saved_draft(api):
    client_id = make(api)["id"]
    url = f"/clients/{client_id}/draft"
    kept = {"brand": {"name": "Kept Name"}}
    assert api.put(url, json=kept).status_code == 200
    for bad in ([], [{"brand": {}}], "text", 7, None):
        assert api.put(url, json=bad).status_code == 422
    assert api.get(url).json()["data"] == kept


def test_every_reserved_word_and_lookalike_slug_is_rejected_without_creating_a_client(api):
    reserved = ("home", "services", "hospitals", "contact", "settings", "sidebar", "customize", "upgrade", "downloads", "api", "admin")
    lookalikes = ("clinic\n", "clinic ", "\u0663\u0664clinic", "cl\u00efnic", "clinic_one", "clinic.one", "clinic/one")
    for slug in reserved + lookalikes:
        assert api.post("/clients", json={"name": "Okay", "slug": slug}).status_code == 422, slug
    assert api.get("/clients").json() == []
    assert api.post("/clients", json={"name": "Okay", "slug": "admin-clinic"}).status_code == 201


def test_draft_with_non_string_or_missing_brand_name_keeps_client_name(api):
    c = make(api)
    for body in ({"brand": {"name": 123}}, {"brand": {"name": None}}, {"brand": "text"}, {"brand": ["x"]}, {"other": 1}, {}):
        assert api.put(f"/clients/{c['id']}/draft", json=body).status_code == 200
        assert api.get(f"/clients/{c['id']}").json()["name"] == "Param Clinic"


def test_punycode_domains_are_accepted_and_raw_unicode_domains_are_rejected(api):
    c = make(api, "idn-clinic")
    url = f"/clients/{c['id']}/domain"
    ok = api.put(url, json={"custom_domain": "XN--Bcher-Kva.Example.com"})
    assert ok.status_code == 200 and ok.json()["custom_domain"] == "xn--bcher-kva.example.com"
    for bad in ("bücher.example.com", "clinic.exämple.com", "clinic.example.cöm"):
        assert api.put(url, json={"custom_domain": bad}).status_code == 422
    assert api.get(f"/clients/{c['id']}").json()["custom_domain"] == "xn--bcher-kva.example.com"


def test_draft_brand_name_cut_at_120_characters_has_no_trailing_space(api):
    c = make(api)
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "a" * 119 + " " + "b" * 10}})
    assert api.get(f"/clients/{c['id']}").json()["name"] == "a" * 119


def test_publishing_keeps_client_id_slug_name_and_custom_domain(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "stable-clinic")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    api.put(f"/clients/{c['id']}/domain", json={"custom_domain": "stable.example.com"})
    before = api.get(f"/clients/{c['id']}").json()
    published = api.post(f"/clients/{c['id']}/publish").json()["client"]
    after = api.get(f"/clients/{c['id']}").json()
    for key in ("id", "slug", "name", "custom_domain"):
        assert published[key] == before[key] == after[key]


def test_publishing_one_client_leaves_another_clients_list_row_unpublished(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    idle = make(api, "idle-clinic")
    live = make(api, "live-clinic")
    api.put(f"/clients/{live['id']}/draft", json=sample)
    assert api.post(f"/clients/{live['id']}/publish").status_code == 200
    rows = {row["slug"]: row for row in api.get("/clients").json()}
    assert rows["idle-clinic"]["status"] == "draft"
    assert rows["idle-clinic"]["version_count"] == 0
    assert rows["idle-clinic"]["site_url"] is None
    assert rows["idle-clinic"]["last_published_at"] is None
    assert rows["live-clinic"]["version_count"] == 1
    assert idle["id"] != live["id"]


def test_republishing_an_unchanged_draft_stores_identical_version_data(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "repeat-clinic")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    assert api.post(f"/clients/{c['id']}/publish").status_code == 200
    assert api.post(f"/clients/{c['id']}/publish").status_code == 200
    first = api.get(f"/clients/{c['id']}/versions/1").json()
    second = api.get(f"/clients/{c['id']}/versions/2").json()
    assert first == second


@pytest.mark.parametrize("slug", ["clinic\u0663", "cl\u00efnic", "\uff43\uff4c\uff49\uff4e\uff49\uff43", "clinic\u200b"])
def test_slug_with_non_ascii_digits_or_letters_is_rejected_and_nothing_is_created(api, slug):
    assert api.post("/clients", json={"name": "Clinic", "slug": slug}).status_code == 422
    assert api.get("/clients").json() == []


@pytest.mark.parametrize("body", [[], [1, 2], "text", 5, None, True])
def test_draft_body_that_is_not_an_object_is_rejected_and_keeps_saved_draft(api, body):
    c = make(api)
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "Param Clinic"}})
    response = api.put(f"/clients/{c['id']}/draft", json=body)
    assert response.status_code == 422
    assert api.get(f"/clients/{c['id']}/draft").json()["data"] == {"brand": {"name": "Param Clinic"}}


def test_malformed_version_numbers_are_rejected_or_not_found(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    api.post(f"/clients/{c['id']}/publish")
    base = f"/clients/{c['id']}/versions"
    for bad in ("abc", "1.5", "1e2"):
        assert api.get(f"{base}/{bad}").status_code == 422
    for missing in ("0", "-1", "99999999999"):
        assert api.get(f"{base}/{missing}").status_code in (404, 422)
    assert api.get(f"{base}/1").status_code == 200


def test_validate_reports_errors_for_empty_draft_and_never_creates_versions(api):
    c = make(api)
    result = api.get(f"/clients/{c['id']}/validate").json()
    assert result["valid"] is False and result["errors"]
    assert api.get(f"/clients/{c['id']}/versions").json() == []
    assert api.get(f"/clients/{c['id']}").json()["status"] == "draft"


@pytest.mark.parametrize("value", [5, True, ["a.example.com"], {"d": "a.example.com"}])
def test_non_string_custom_domain_values_are_rejected_and_keep_the_stored_domain(api, value):
    c = make(api, "typed-domain")
    url = f"/clients/{c['id']}/domain"
    assert api.put(url, json={"custom_domain": "typed.example.com"}).status_code == 200
    assert api.put(url, json={"custom_domain": value}).status_code == 422
    assert api.get(f"/clients/{c['id']}").json()["custom_domain"] == "typed.example.com"


def test_long_brand_name_is_cut_to_120_characters_for_the_client_name_only(api):
    c = api.post("/clients", json={"name": "Start Clinic", "slug": "long-name"}).json()
    long_name = "A" * 100 + " " + "B" * 60
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": long_name}})
    assert len(api.get(f"/clients/{c['id']}").json()["name"]) <= 120
    assert api.get(f"/clients/{c['id']}").json()["name"] == long_name[:120].strip()
    assert api.get(f"/clients/{c['id']}/draft").json()["data"]["brand"]["name"] == long_name


def test_blocked_publish_creates_no_version_and_sets_no_site_url_or_publish_time(api):
    c = make(api, "blocked-publish")
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "x"}})
    assert api.post(f"/clients/{c['id']}/publish").status_code == 422
    row = api.get(f"/clients/{c['id']}").json()
    assert row["status"] == "draft"
    assert row["site_url"] is None and row["last_published_at"] is None
    assert api.get(f"/clients/{c['id']}/versions").json() == []


def test_brand_name_cut_at_a_space_leaves_no_trailing_space_on_client_name(api):
    c = make(api)
    long_name = "a" * 119 + " tail"
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": f"  {long_name}  "}})
    assert api.get(f"/clients/{c['id']}").json()["name"] == "a" * 119
    assert api.get(f"/clients/{c['id']}/draft").json()["data"]["brand"]["name"] == f"  {long_name}  "


@pytest.mark.parametrize("bad", ["-clinic.example.com", "clinic-.example.com", "clinic.-example.com", "clinic_name.example.com", "clinic example.com", "clinic.example.c"])
def test_domain_labels_with_edge_hyphens_underscores_spaces_or_short_tld_are_rejected(api, bad):
    c = make(api, "label-domain")
    url = f"/clients/{c['id']}/domain"
    assert api.put(url, json={"custom_domain": "label.example.com"}).status_code == 200
    assert api.put(url, json={"custom_domain": bad}).status_code == 422
    assert api.get(f"/clients/{c['id']}").json()["custom_domain"] == "label.example.com"


@pytest.mark.parametrize("slug", ["-clinic", "clinic-", "my--clinic", "--", "a-", "-a"])
def test_slugs_with_leading_trailing_or_doubled_hyphens_are_rejected_and_nothing_is_created(api, slug):
    assert api.post("/clients", json={"name": "Hyphen Clinic", "slug": slug}).status_code == 422
    assert api.get("/clients").json() == []
    assert api.post("/clients", json={"name": "Hyphen Clinic", "slug": "my-clinic-2"}).status_code == 201


@pytest.mark.parametrize("bad", ["clinic.example.com\nevil.example.org", "clinic.example.com\r\nevil.example.org", "clinic\t.example.com", "clinic.example\n.com"])
def test_domains_with_embedded_line_breaks_or_tabs_are_rejected_and_cname_stays_single_line(api, bad):
    c = make(api, "line-domain")
    url = f"/clients/{c['id']}/domain"
    assert api.put(url, json={"custom_domain": "line.example.com"}).status_code == 200
    assert api.put(url, json={"custom_domain": bad}).status_code == 422
    assert api.get(f"/clients/{c['id']}").json()["custom_domain"] == "line.example.com"


def test_version_zero_and_negative_numbers_are_404_and_do_not_shadow_real_versions(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    api.post(f"/clients/{c['id']}/publish")
    for number in ("0", "-1", "2"):
        assert api.get(f"/clients/{c['id']}/versions/{number}").status_code == 404
    assert api.get(f"/clients/{c['id']}/versions/1").status_code == 200


def test_duplicate_slug_rejected_keeps_original_client_unchanged(api):
    first = make(api)
    resp = api.post("/clients", json={"name": "Second Name", "slug": "param-clinic"})
    assert resp.status_code == 409
    listed = api.get("/clients").json()
    assert len(listed) == 1
    assert listed[0]["id"] == first["id"]
    assert listed[0]["name"] == "Param Clinic"


def test_setting_the_same_domain_again_on_the_same_client_succeeds_and_keeps_it(api):
    c = make(api)
    url = f"/clients/{c['id']}/domain"
    assert api.put(url, json={"custom_domain": "clinic.example.com"}).status_code == 200
    again = api.put(url, json={"custom_domain": "Clinic.Example.com"})
    assert again.status_code == 200
    assert again.json()["custom_domain"] == "clinic.example.com"
    assert api.get(f"/clients/{c['id']}").json()["custom_domain"] == "clinic.example.com"


def test_last_published_time_is_not_older_than_the_earlier_version(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    for _ in range(2):
        api.post(f"/clients/{c['id']}/publish")
    versions = api.get(f"/clients/{c['id']}/versions").json()
    item = api.get("/clients").json()[0]
    assert item["last_published_at"] >= versions[1]["created_at"]
    assert versions[0]["created_at"] >= versions[1]["created_at"]


def test_saving_one_clients_draft_leaves_another_clients_draft_untouched(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    first = make(api, "draft-one")
    second = make(api, "draft-two")
    assert api.put(f"/clients/{first['id']}/draft", json=sample).status_code == 200
    assert api.get(f"/clients/{second['id']}/draft").json()["data"] == {}
    assert api.get(f"/clients/{first['id']}/draft").json()["data"] == sample


@pytest.mark.parametrize("body", [[], [1, 2], "text", 5, None])
def test_draft_save_rejects_non_object_bodies_and_keeps_the_stored_draft(api, body):
    c = make(api)
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "Param Clinic"}})
    assert api.put(f"/clients/{c['id']}/draft", json=body).status_code == 422
    stored = api.get(f"/clients/{c['id']}/draft").json()["data"]
    assert stored == {"brand": {"name": "Param Clinic"}}


def test_client_name_is_trimmed_and_length_and_nul_limits_are_enforced(api):
    def create(name, slug):
        return api.post("/clients", json={"name": name, "slug": slug})

    ok = create("  Param Clinic  ", "name-trim")
    assert ok.status_code in (200, 201)
    assert ok.json()["name"] == "Param Clinic"
    assert create("   a   ", "name-short").status_code == 422
    assert create("ab", "name-min").status_code in (200, 201)
    assert create("x" * 120, "name-max").status_code in (200, 201)
    assert create("x" * 121, "name-over").status_code == 422
    assert create("bad\x00name", "name-nul").status_code == 422
    assert sorted(c["slug"] for c in api.get("/clients").json()) == ["name-max", "name-min", "name-trim"]


def test_rejected_publish_after_a_good_one_keeps_status_site_url_time_and_version_count(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    assert api.post(f"/clients/{c['id']}/publish").status_code == 200
    before = api.get(f"/clients/{c['id']}").json()
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "x"}})
    assert api.post(f"/clients/{c['id']}/publish").status_code == 422
    after = api.get(f"/clients/{c['id']}").json()
    assert (after["status"], after["site_url"], after["last_published_at"]) == (before["status"], before["site_url"], before["last_published_at"])
    assert [v["version"] for v in api.get(f"/clients/{c['id']}/versions").json()] == [1]


def test_saving_drafts_never_changes_version_count_or_published_state(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    assert api.post(f"/clients/{c['id']}/publish").status_code == 200
    before = api.get("/clients").json()[0]
    edited = {**sample, "brand": {**sample["brand"], "name": "Edited Name"}}
    assert api.put(f"/clients/{c['id']}/draft", json=edited).status_code == 200
    after = api.get("/clients").json()[0]
    assert after["version_count"] == before["version_count"] == 1
    assert after["last_published_at"] == before["last_published_at"]
    assert after["site_url"] == before["site_url"]
    assert len(api.get(f"/clients/{c['id']}/versions").json()) == 1


def test_non_ascii_brand_name_is_stored_in_draft_and_client_name(api):
    c = make(api)
    name = "Clínica Sāntē 診所"
    assert api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": name}}).status_code == 200
    assert api.get(f"/clients/{c['id']}").json()["name"] == name
    assert api.get(f"/clients/{c['id']}/draft").json()["data"]["brand"]["name"] == name
    assert api.get("/clients").json()[0]["name"] == name


def test_published_version_data_is_unchanged_by_later_draft_edits(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    api.post(f"/clients/{c['id']}/publish")
    before = api.get(f"/clients/{c['id']}/versions/1").json()
    edited = json.loads(json.dumps(sample))
    edited["brand"]["name"] = "Renamed Clinic"
    api.put(f"/clients/{c['id']}/draft", json=edited)
    assert api.get(f"/clients/{c['id']}/versions/1").json() == before


def test_domain_is_matched_case_insensitively_and_can_be_reused_once_cleared(api):
    a = make(api, "first-clinic")
    b = make(api, "second-clinic")
    assert api.put(f"/clients/{a['id']}/domain", json={"custom_domain": "Shared.Example.com"}).json()["custom_domain"] == "shared.example.com"
    assert api.put(f"/clients/{b['id']}/domain", json={"custom_domain": "SHARED.example.COM"}).status_code == 409
    assert api.put(f"/clients/{a['id']}/domain", json={"custom_domain": None}).status_code == 200
    assert api.put(f"/clients/{b['id']}/domain", json={"custom_domain": "shared.example.com"}).json()["custom_domain"] == "shared.example.com"


@pytest.mark.parametrize("client_id", ["0", "-1"])
def test_zero_and_negative_client_ids_are_404_on_every_client_route(api, client_id):
    make(api)
    for path in ("", "/draft", "/validate", "/versions", "/versions/1"):
        assert api.get(f"/clients/{client_id}{path}").status_code == 404
    assert api.put(f"/clients/{client_id}/draft", json={"brand": {"name": "x"}}).status_code == 404
    assert api.put(f"/clients/{client_id}/domain", json={"custom_domain": None}).status_code == 404
    assert api.post(f"/clients/{client_id}/publish").status_code == 404
    assert [c["slug"] for c in api.get("/clients").json()] == ["param-clinic"]


def test_domain_route_with_an_empty_object_clears_the_stored_domain(api):
    c = make(api)
    url = f"/clients/{c['id']}/domain"
    assert api.put(url, json={"custom_domain": "clinic.example.com"}).status_code == 200
    cleared = api.put(url, json={})
    assert cleared.status_code == 200
    assert cleared.json()["custom_domain"] is None
    assert api.get(f"/clients/{c['id']}").json()["custom_domain"] is None


def test_version_numbers_outside_the_valid_range_return_404_or_422_and_change_nothing(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "version-bounds")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    api.post(f"/clients/{c['id']}/publish")
    before = api.get("/clients").json()
    for value in ("0", "-1", "2", "99999999999999999999"):
        assert api.get(f"/clients/{c['id']}/versions/{value}").status_code == 404
    assert api.get(f"/clients/{c['id']}/versions/abc").status_code == 422
    assert api.get(f"/clients/{c['id']}/versions/1").status_code == 200
    assert api.get("/clients").json() == before


def test_old_version_keeps_its_snapshot_after_the_draft_changes_and_republishes(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    api.post(f"/clients/{c['id']}/publish")
    changed = {**sample, "brand": {**sample["brand"], "name": "Renamed Clinic"}}
    api.put(f"/clients/{c['id']}/draft", json=changed)
    assert api.post(f"/clients/{c['id']}/publish").json()["version"] == 2
    assert api.get(f"/clients/{c['id']}/versions/1").json()["brand"]["name"] == sample["brand"]["name"]
    assert api.get(f"/clients/{c['id']}/versions/2").json()["brand"]["name"] == "Renamed Clinic"


def test_numeric_top_level_domains_are_rejected_and_numeric_inner_labels_are_accepted(api):
    c = make(api, "numeric-domain")
    url = f"/clients/{c['id']}/domain"
    for bad in ("clinic.example.123", "10.0.0.1", "clinic.example.c0m"):
        assert api.put(url, json={"custom_domain": bad}).status_code == 422
    assert api.get(f"/clients/{c['id']}").json()["custom_domain"] is None
    ok = api.put(url, json={"custom_domain": "24x7.clinic123.example.com"})
    assert ok.status_code == 200 and ok.json()["custom_domain"] == "24x7.clinic123.example.com"


def test_version_list_exposes_only_version_site_url_and_created_at(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "version-fields")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    api.post(f"/clients/{c['id']}/publish")
    rows = api.get(f"/clients/{c['id']}/versions").json()
    assert len(rows) == 1
    assert set(rows[0]) == {"version", "site_url", "created_at"}
    assert rows[0]["site_url"] == api.get(f"/clients/{c['id']}").json()["site_url"]


def test_version_list_is_newest_first_after_several_publishes(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    for _ in range(3):
        assert api.post(f"/clients/{c['id']}/publish").status_code == 200
    versions = api.get(f"/clients/{c['id']}/versions").json()
    assert [v["version"] for v in versions] == [3, 2, 1]


def test_draft_updated_at_matches_the_client_and_never_moves_back_after_a_save(api):
    def instant(value):
        return value.rstrip("Z")

    c = make(api)
    before = instant(api.get(f"/clients/{c['id']}/draft").json()["updated_at"])
    saved = api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "Param Clinic"}}).json()
    after = instant(api.get(f"/clients/{c['id']}/draft").json()["updated_at"])
    assert instant(saved["updated_at"]) == after
    assert after >= before
    assert instant(api.get(f"/clients/{c['id']}").json()["updated_at"]) == after


def test_publish_failure_response_carries_only_the_publisher_message(api, monkeypatch):
    from app import main
    from app.publisher import PublishError

    class Broken:
        def publish(self, slug, files):
            raise PublishError("GitHub request PUT contents failed with status 500")

    monkeypatch.setattr(main, "get_publisher", lambda: Broken())
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    response = api.post(f"/clients/{c['id']}/publish")
    assert response.status_code == 502
    assert response.json() == {"detail": "GitHub request PUT contents failed with status 500"}
    assert api.get(f"/clients/{c['id']}").json()["site_url"] is None


def test_cname_file_holds_the_normalised_lowercase_domain_with_one_trailing_newline(api):
    import os

    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "cname-case-clinic")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    assert api.put(f"/clients/{c['id']}/domain", json={"custom_domain": "  Clinic.Example.COM "}).status_code == 200
    assert api.post(f"/clients/{c['id']}/publish").status_code == 200
    cname = Path(os.environ["PUBLISHED_DIR"]) / "cname-case-clinic" / "CNAME"
    assert cname.read_bytes() == b"clinic.example.com\n"


@pytest.mark.parametrize("bad", ["a.example.com\nb.example.com", "a.example.com\r\nb.example.com", "a.example.com\n\nevil.com", "a.example.com\tb.com", "a.example.com\x00"])
def test_custom_domain_with_embedded_line_breaks_or_control_characters_is_rejected_and_stored_domain_is_kept(api, bad):
    c = make(api, "newline-domain-clinic")
    url = f"/clients/{c['id']}/domain"
    assert api.put(url, json={"custom_domain": "clinic.example.com"}).status_code == 200
    assert api.put(url, json={"custom_domain": bad}).status_code == 422
    assert api.get(f"/clients/{c['id']}").json()["custom_domain"] == "clinic.example.com"


def test_fractional_and_blank_style_version_numbers_are_422_on_a_published_client(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    api.post(f"/clients/{c['id']}/publish")
    for value in ("1.5", "1e0", "0x1", "%20"):
        assert api.get(f"/clients/{c['id']}/versions/{value}").status_code == 422
    assert api.get(f"/clients/{c['id']}/versions/1").status_code == 200


def test_publish_through_github_publisher_failure_does_not_expose_token(api, monkeypatch):
    import httpx

    from app import main
    from app.publisher import GitHubPublisher

    def fake(request):
        return httpx.Response(500, json={"message": "Bearer secret-token rejected"})

    publisher = GitHubPublisher("secret-token", "acme", httpx.Client(transport=httpx.MockTransport(fake)))
    monkeypatch.setattr(main, "get_publisher", lambda: publisher)
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    response = api.post(f"/clients/{c['id']}/publish")
    assert response.status_code == 502
    assert "secret-token" not in response.text
    assert api.get(f"/clients/{c['id']}/versions").json() == []


def test_draft_body_must_be_an_object_and_a_rejected_body_keeps_the_saved_draft(api):
    c = make(api)
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "Kept Clinic"}})
    for bad in ([], [1, 2], "text", 123, None):
        assert api.put(f"/clients/{c['id']}/draft", json=bad).status_code == 422, bad
    assert api.get(f"/clients/{c['id']}/draft").json()["data"] == {"brand": {"name": "Kept Clinic"}}


def test_publishing_an_unknown_client_returns_404_and_leaves_the_list_empty(api):
    assert api.post("/clients/999/publish").status_code == 404
    assert api.get("/clients").json() == []


def test_created_client_response_has_exactly_the_public_fields_and_ignores_unknown_input(api):
    response = api.post("/clients", json={"name": "Field Clinic", "slug": "field-clinic", "status": "published", "draft": {"x": 1}, "id": 99})
    assert response.status_code == 201
    body = response.json()
    assert set(body) == {"id", "slug", "name", "status", "site_url", "last_published_at", "custom_domain", "created_at", "updated_at"}
    assert body["id"] != 99
    assert body["status"] == "draft"
    assert api.get(f"/clients/{body['id']}/draft").json()["data"] == {}


def test_publish_with_an_oversized_image_returns_422_and_creates_no_version_or_files(api, monkeypatch):
    import base64
    import os

    from app import images

    monkeypatch.setattr(images, "MAX_IMAGE_BYTES", 16)
    raw = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    sample["brand"]["logo"] = {"src": "data:image/png;base64," + base64.b64encode(raw).decode(), "alt": "Logo"}
    c = make(api, "oversized-image")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    resp = api.post(f"/clients/{c['id']}/publish")
    assert resp.status_code == 422
    assert "5 MB" in resp.json()["detail"]
    assert api.get(f"/clients/{c['id']}/versions").json() == []
    client = api.get(f"/clients/{c['id']}").json()
    assert client["status"] == "draft" and client["site_url"] is None
    assert not (Path(os.environ["PUBLISHED_DIR"]) / "oversized-image").exists()


def test_unsupported_methods_on_client_routes_answer_405_and_change_nothing(api):
    c = make(api, "method-check")
    for method, path in (("patch", "/clients"), ("delete", f"/clients/{c['id']}/domain"), ("post", f"/clients/{c['id']}/domain"), ("delete", f"/clients/{c['id']}/versions"), ("put", f"/clients/{c['id']}/validate")):
        assert api.request(method, path).status_code == 405
    assert [row["slug"] for row in api.get("/clients").json()] == ["method-check"]
    assert api.get(f"/clients/{c['id']}/versions").json() == []


@pytest.mark.parametrize("value", [12, True, ["clinic.example.com"], {"name": "clinic.example.com"}])
def test_non_string_custom_domain_is_rejected_and_keeps_the_stored_domain(api, value):
    c = make(api, "typed-domain")
    url = f"/clients/{c['id']}/domain"
    assert api.put(url, json={"custom_domain": "clinic.example.com"}).status_code == 200
    assert api.put(url, json={"custom_domain": value}).status_code == 422
    assert api.get(f"/clients/{c['id']}").json()["custom_domain"] == "clinic.example.com"


@pytest.mark.parametrize("raw", ["[]", "[1, 2]", '"text"', "5", "null", "true"])
def test_non_object_draft_body_is_rejected_and_keeps_the_stored_draft(api, raw):
    c = make(api)
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "Kept Name"}})
    r = api.put(f"/clients/{c['id']}/draft", content=raw, headers={"Content-Type": "application/json"})
    assert r.status_code == 422
    assert api.get(f"/clients/{c['id']}/draft").json()["data"] == {"brand": {"name": "Kept Name"}}
    assert api.get(f"/clients/{c['id']}").json()["name"] == "Kept Name"


def test_client_name_is_trimmed_and_whitespace_only_or_nul_names_are_rejected(api):
    created = api.post("/clients", json={"name": "  Padded Clinic \t", "slug": "padded-clinic"})
    assert created.status_code == 201
    assert created.json()["name"] == "Padded Clinic"
    for name in ("   ", "\t\n", "a ", "Bad\x00Name"):
        assert api.post("/clients", json={"name": name, "slug": "other-clinic"}).status_code == 422
    assert [c["slug"] for c in api.get("/clients").json()] == ["padded-clinic"]


def test_non_string_or_missing_name_and_slug_are_rejected_and_nothing_is_created(api):
    bodies = [
        {"name": 123, "slug": "typed-clinic"},
        {"name": None, "slug": "typed-clinic"},
        {"name": ["Typed"], "slug": "typed-clinic"},
        {"name": "Typed Clinic", "slug": 123},
        {"name": "Typed Clinic", "slug": None},
        {"name": "Typed Clinic", "slug": ["typed-clinic"]},
        {"name": "Typed Clinic"},
        {"slug": "typed-clinic"},
        {},
    ]
    for body in bodies:
        assert api.post("/clients", json=body).status_code == 422
    assert api.get("/clients").json() == []


def test_client_name_ignores_non_string_brand_names_and_truncates_long_ones(api):
    c = api.post("/clients", json={"name": "Original Clinic", "slug": "name-follow"}).json()
    for value in (123, True, ["x"], {"a": 1}, None):
        assert api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": value}}).status_code == 200
        assert api.get(f"/clients/{c['id']}").json()["name"] == "Original Clinic"
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "y" * 300}})
    assert api.get(f"/clients/{c['id']}").json()["name"] == "y" * 120


@pytest.mark.parametrize("raw", ["{", "not json", "", "[1, 2"])
def test_malformed_json_bodies_are_rejected_without_creating_or_changing_anything(api, raw):
    headers = {"Content-Type": "application/json"}
    assert api.post("/clients", content=raw, headers=headers).status_code == 422
    c = make(api, "body-check")
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "Kept"}})
    assert api.put(f"/clients/{c['id']}/draft", content=raw, headers=headers).status_code == 422
    assert api.put(f"/clients/{c['id']}/domain", content=raw, headers=headers).status_code == 422
    assert api.get(f"/clients/{c['id']}/draft").json()["data"] == {"brand": {"name": "Kept"}}
    assert [x["slug"] for x in api.get("/clients").json()] == ["body-check"]
    assert api.get(f"/clients/{c['id']}").json()["custom_domain"] is None


def test_version_list_entries_expose_only_version_site_url_and_created_at_and_not_the_data(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    api.post(f"/clients/{c['id']}/publish")
    entries = api.get(f"/clients/{c['id']}/versions").json()
    assert len(entries) == 1
    assert set(entries[0]) == {"version", "site_url", "created_at"}
    assert entries[0]["created_at"]


def test_draft_keys_named_slug_id_or_status_do_not_change_the_client_record(api):
    c = make(api, "fixed-slug")
    saved = api.put(f"/clients/{c['id']}/draft", json={"slug": "other", "id": 99, "status": "published", "site_url": "https://x.example"})
    assert saved.status_code == 200
    after = api.get(f"/clients/{c['id']}").json()
    assert (after["slug"], after["id"], after["status"], after["site_url"]) == ("fixed-slug", c["id"], c["status"], None)
    assert [x["slug"] for x in api.get("/clients").json()] == ["fixed-slug"]


def test_client_list_items_never_include_the_draft_or_version_data(api):
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    c = make(api, "demo-meridian")
    api.put(f"/clients/{c['id']}/draft", json=sample)
    api.post(f"/clients/{c['id']}/publish")
    listed = api.get("/clients").json()
    assert len(listed) == 1
    assert "draft" not in listed[0] and "data" not in listed[0]
    assert "draft" not in api.get(f"/clients/{c['id']}").json()


@pytest.mark.parametrize("suffix", ["", "/draft", "/versions", "/validate", "/versions/1"])
def test_largest_valid_integer_id_is_a_clean_404_on_client_routes(api, suffix):
    make(api)
    assert api.get(f"/clients/{2**31 - 1}{suffix}").status_code == 404
    assert api.post(f"/clients/{2**31 - 1}/publish").status_code == 404
    assert len(api.get("/clients").json()) == 1


@pytest.mark.parametrize("raw", ["[]", "[1, 2]", "\"text\"", "42", "null", "true"])
def test_non_object_draft_bodies_are_rejected_and_the_stored_draft_is_kept(api, raw):
    c = make(api)
    api.put(f"/clients/{c['id']}/draft", json={"brand": {"name": "Param Clinic"}})
    before = api.get(f"/clients/{c['id']}/draft").json()
    response = api.put(f"/clients/{c['id']}/draft", content=raw, headers={"Content-Type": "application/json"})
    assert response.status_code == 422
    assert api.get(f"/clients/{c['id']}/draft").json() == before


@pytest.mark.parametrize("client_id", ["abc", "1.5", "1e3", "0x1"])
def test_non_integer_client_ids_are_rejected_with_422_and_change_nothing(api, client_id):
    make(api)
    assert api.get(f"/clients/{client_id}").status_code == 422
    assert api.get(f"/clients/{client_id}/draft").status_code == 422
    assert api.put(f"/clients/{client_id}/draft", json={"brand": {"name": "x"}}).status_code == 422
    assert api.post(f"/clients/{client_id}/publish").status_code == 422
    assert len(api.get("/clients").json()) == 1
