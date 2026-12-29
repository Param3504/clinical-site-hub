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


def test_blank_token_config_blocks_everything_even_with_blank_bearer(api, monkeypatch):
    monkeypatch.setenv("ADMIN_TOKEN", "")
    assert api.get("/clients").status_code == 503
    assert api.get("/clients", headers={"Authorization": "Bearer "}).status_code == 503
    assert api.post("/clients", json={"name": "A Clinic", "slug": "a-clinic"}).status_code == 503
    assert api.get("/health").status_code == 200


def test_cors_only_for_configured_origins(monkeypatch):
    from fastapi import FastAPI

    from app.main import configure_cors

    preflight = {"Origin": "https://dash.example.com", "Access-Control-Request-Method": "PUT", "Access-Control-Request-Headers": "authorization"}

    monkeypatch.delenv("CORS_ORIGINS", raising=False)
    plain = FastAPI()
    configure_cors(plain)
    with TestClient(plain) as c:
        assert "access-control-allow-origin" not in c.options("/x", headers=preflight).headers

    monkeypatch.setenv("CORS_ORIGINS", "https://dash.example.com")
    open_app = FastAPI()
    configure_cors(open_app)
    with TestClient(open_app) as c:
        assert c.options("/x", headers=preflight).headers["access-control-allow-origin"] == "https://dash.example.com"
        other = {**preflight, "Origin": "https://evil.example.com"}
        assert "access-control-allow-origin" not in c.options("/x", headers=other).headers


def test_every_route_except_health_requires_token(api):
    operations = [
        (method.upper(), path)
        for path, item in app.openapi()["paths"].items()
        if path != "/health"
        for method in item
    ]
    assert len(operations) >= 10
    with TestClient(app) as bare:
        for method, path in operations:
            url = path.replace("{client_id}", "1").replace("{version}", "1")
            assert bare.request(method, url, json={}).status_code == 401, (method, path)


def test_wrong_or_malformed_tokens_are_rejected(api):
    for value in ("Bearer wrong", "Bearer ", "Bearer", "Basic test-admin-token", "test-admin-token"):
        r = api.get("/clients", headers={"Authorization": value})
        assert r.status_code == 401
        assert r.headers["www-authenticate"] == "Bearer"
    assert api.get("/clients", headers={"Authorization": "bearer test-admin-token"}).status_code == 200


def test_bearer_scheme_is_case_insensitive_and_empty_or_padded_tokens_fail(api):
    with TestClient(app) as bare:
        assert bare.get("/clients", headers={"Authorization": "bearer test-admin-token"}).status_code == 200
        assert bare.get("/clients", headers={"Authorization": "BEARER test-admin-token"}).status_code == 200
        assert bare.get("/clients", headers={"Authorization": "Bearer "}).status_code == 401
        assert bare.get("/clients", headers={"Authorization": "Bearer"}).status_code == 401
        assert bare.get("/clients", headers={"Authorization": "Bearer test-admin-token "}).status_code == 401
        assert bare.get("/clients", headers={"Authorization": "test-admin-token"}).status_code == 401


def test_token_with_non_ascii_or_longer_value_is_rejected_not_errored(api):
    with TestClient(app) as bare:
        for value in ("Bearer tökén".encode("latin-1"), ("Bearer " + "x" * 5000).encode(), b"Bearer test-admin-token-extra"):
            r = bare.get("/clients", headers={"Authorization": value})
            assert r.status_code == 401


def test_scheme_is_case_insensitive_and_empty_or_partial_tokens_are_rejected(api):
    with TestClient(app) as bare:
        assert bare.get("/clients", headers={"Authorization": "bearer test-admin-token"}).status_code == 200
        assert bare.get("/clients", headers={"Authorization": "Bearer"}).status_code == 401
        assert bare.get("/clients", headers={"Authorization": "Bearer "}).status_code == 401
        assert bare.get("/clients", headers={"Authorization": "Bearer test-admin"}).status_code == 401
        assert bare.get("/clients", headers={"Authorization": "Bearer test-admin-token-extra"}).status_code == 401


def test_rejected_requests_carry_challenge_header_and_change_nothing(api):
    created = api.post("/clients", json={"name": "A Clinic", "slug": "a-clinic"}).json()
    with TestClient(app) as bare:
        denied = bare.put(f"/clients/{created['id']}/draft", json={"brand": {"name": "Hacked"}})
        assert denied.status_code == 401
        assert denied.headers["www-authenticate"] == "Bearer"
        assert bare.post(f"/clients/{created['id']}/publish").status_code == 401
    assert api.get(f"/clients/{created['id']}/draft").json()["data"] == {}
    assert api.get(f"/clients/{created['id']}").json()["status"] != "published"


def test_cors_origin_with_trailing_slash_still_matches(monkeypatch):
    from fastapi import FastAPI

    from app.main import configure_cors

    monkeypatch.setenv("CORS_ORIGINS", "https://dash.example.com/, http://localhost:5173/")
    target = FastAPI()
    configure_cors(target)
    with TestClient(target) as c:
        for origin in ("https://dash.example.com", "http://localhost:5173"):
            headers = {"Origin": origin, "Access-Control-Request-Method": "PUT"}
            assert c.options("/x", headers=headers).headers["access-control-allow-origin"] == origin


def test_admin_token_surrounding_whitespace_is_stripped_and_whitespace_only_counts_as_unset(api, monkeypatch):
    monkeypatch.setenv("ADMIN_TOKEN", "test-admin-token\n")
    assert api.get("/clients").status_code == 200
    monkeypatch.setenv("ADMIN_TOKEN", "  \n")
    assert api.get("/clients").status_code == 503


def test_health_reports_ok_and_ignores_a_wrong_token(api):
    with TestClient(app) as bare:
        assert bare.get("/health").json() == {"ok": True}
        assert bare.get("/health", headers={"Authorization": "Bearer wrong"}).json() == {"ok": True}
        assert bare.head("/health").status_code in (200, 405)


def test_unknown_client_without_token_is_401_not_404(api):
    with TestClient(app) as bare:
        for method, path in (("get", "/clients/99999"), ("get", "/clients/99999/draft"), ("post", "/clients/99999/publish"), ("get", "/clients/99999/versions")):
            assert getattr(bare, method)(path).status_code == 401
        assert getattr(bare, "get")("/clients/99999", headers={"Authorization": "Bearer test-admin-token"}).status_code == 404


def test_token_in_query_string_or_double_space_does_not_authenticate(api):
    with TestClient(app) as bare:
        assert bare.get("/clients?token=test-admin-token").status_code == 401
        assert bare.get("/clients?authorization=Bearer%20test-admin-token").status_code == 401
        assert bare.get("/clients", headers={"Authorization": "Bearer  test-admin-token"}).status_code == 401


def test_trailing_slash_client_paths_do_not_bypass_the_token(api):
    with TestClient(app) as bare:
        for path in ("/clients/", "/clients/1/", "/clients/1/publish/"):
            assert bare.get(path, follow_redirects=False).status_code in (401, 404, 405, 307)
        assert bare.get("/clients/", follow_redirects=True).status_code in (401, 404)


def test_prefix_and_truncated_tokens_do_not_authenticate(api):
    with TestClient(app) as bare:
        for supplied in ("test-admin-toke", "test-admin", "t", "test-admin-token\t"):
            response = bare.get("/clients", headers={"Authorization": f"Bearer {supplied}"})
            assert response.status_code == 401


def test_non_ascii_token_bytes_are_rejected_with_401_not_an_error(api):
    with TestClient(app) as bare:
        for raw in ("Bearer tést".encode("latin-1"), "Bearer \xff\xfe".encode("latin-1")):
            response = bare.get("/clients", headers={"Authorization": raw})
            assert response.status_code == 401


def test_domain_route_requires_token_and_leaves_domain_unchanged(api):
    created = api.post("/clients", json={"name": "A Clinic", "slug": "a-clinic"}).json()
    with TestClient(app) as bare:
        assert bare.put(f"/clients/{created['id']}/domain", json={"custom_domain": "example.com"}).status_code == 401
        assert bare.put(f"/clients/{created['id']}/domain", json={"custom_domain": "example.com"}, headers={"Authorization": "Bearer wrong"}).status_code == 401
    assert api.get(f"/clients/{created['id']}").json()["custom_domain"] is None


def test_publish_route_requires_token_and_creates_no_version(api):
    created = api.post("/clients", json={"name": "B Clinic", "slug": "b-clinic"}).json()
    with TestClient(app) as bare:
        assert bare.post(f"/clients/{created['id']}/publish").status_code == 401
        assert bare.post(f"/clients/{created['id']}/publish", headers={"Authorization": "Bearer wrong"}).status_code == 401
    assert api.get(f"/clients/{created['id']}/versions").json() == []
    assert api.get(f"/clients/{created['id']}").json()["status"] == "draft"


def test_draft_route_requires_token_and_leaves_draft_unchanged(api):
    created = api.post("/clients", json={"name": "C Clinic", "slug": "c-clinic"}).json()
    path = f"/clients/{created['id']}/draft"
    assert api.put(path, json={"brand": {"name": "Kept"}}).status_code == 200
    with TestClient(app) as bare:
        assert bare.put(path, json={"brand": {"name": "Hijacked"}}).status_code == 401
        assert bare.put(path, json={"brand": {"name": "Hijacked"}}, headers={"Authorization": "Bearer wrong"}).status_code == 401
        assert bare.get(path).status_code == 401
    assert api.get(path).json()["data"] == {"brand": {"name": "Kept"}}
    assert api.get(f"/clients/{created['id']}").json()["name"] == "Kept"


def test_create_validate_and_version_routes_require_token_and_expose_nothing(api):
    created = api.post("/clients", json={"name": "D Clinic", "slug": "d-clinic"}).json()
    base = f"/clients/{created['id']}"
    with TestClient(app) as bare:
        assert bare.post("/clients", json={"name": "E Clinic", "slug": "e-clinic"}).status_code == 401
        assert bare.post("/clients", json={"name": "E Clinic", "slug": "e-clinic"}, headers={"Authorization": "Bearer wrong"}).status_code == 401
        for path in (f"{base}/validate", f"{base}/versions", f"{base}/versions/1"):
            response = bare.get(path)
            assert response.status_code == 401
            assert "d-clinic" not in response.text
    assert [c["slug"] for c in api.get("/clients").json()] == ["d-clinic"]


def test_unconfigured_token_blocks_publish_draft_and_domain_routes_and_changes_nothing(api, monkeypatch):
    created = api.post("/clients", json={"name": "D Clinic", "slug": "d-clinic"}).json()
    path = f"/clients/{created['id']}"
    assert api.put(f"{path}/draft", json={"brand": {"name": "Kept"}}).status_code == 200
    monkeypatch.delenv("ADMIN_TOKEN")
    assert api.post(f"{path}/publish").status_code == 503
    assert api.put(f"{path}/draft", json={"brand": {"name": "Hijacked"}}).status_code == 503
    assert api.put(f"{path}/domain", json={"custom_domain": "example.com"}).status_code == 503
    monkeypatch.setenv("ADMIN_TOKEN", "test-admin-token")
    assert api.get(f"{path}/versions").json() == []
    assert api.get(f"{path}").json()["custom_domain"] is None
    assert api.get(f"{path}").json()["status"] == "draft"
    assert api.get(f"{path}/draft").json()["data"]["brand"]["name"] == "Kept"


def test_read_and_list_routes_reject_bad_tokens_and_expose_no_client_data(api):
    created = api.post("/clients", json={"name": "R Clinic", "slug": "r-clinic"}).json()
    path = f"/clients/{created['id']}"
    with TestClient(app) as bare:
        for headers in ({}, {"Authorization": "Bearer wrong"}):
            for url in (path, "/clients"):
                response = bare.get(url, headers=headers)
                assert response.status_code == 401
                assert "r-clinic" not in response.text and "R Clinic" not in response.text
    assert api.get(path).json()["slug"] == "r-clinic"
    assert len(api.get("/clients").json()) == 1


def test_cors_accepts_several_comma_separated_origins_and_ignores_blank_entries(monkeypatch):
    from fastapi import FastAPI

    from app.main import configure_cors

    monkeypatch.setenv("CORS_ORIGINS", " https://a.example.com/ , ,https://b.example.com,")
    app = FastAPI()
    configure_cors(app)
    with TestClient(app) as c:
        for origin in ("https://a.example.com", "https://b.example.com"):
            headers = {"Origin": origin, "Access-Control-Request-Method": "GET"}
            assert c.options("/x", headers=headers).headers["access-control-allow-origin"] == origin
        other = {"Origin": "https://c.example.com", "Access-Control-Request-Method": "GET"}
        assert "access-control-allow-origin" not in c.options("/x", headers=other).headers


def test_api_schema_lists_only_health_and_token_protected_client_routes(api):
    from app.main import app as application

    paths = set(application.openapi()["paths"])
    assert "/health" in paths
    assert all(p == "/health" or p == "/clients" or p.startswith("/clients/") for p in paths)
    with TestClient(application) as bare:
        for p in paths - {"/health"}:
            concrete = p.replace("{client_id}", "1").replace("{version}", "1")
            assert bare.get(concrete).status_code in (401, 405)


def test_unknown_paths_return_404_without_a_token_and_expose_no_client_data(api):
    with TestClient(app) as bare:
        for path in ["/", "/client", "/clients/1/unknown", "/admin", "/health/extra"]:
            assert bare.get(path).status_code in (404, 401)
        assert bare.get("/").status_code == 404
        assert bare.get("/health/extra").status_code == 404


def test_denied_responses_never_echo_configured_or_supplied_token(api, monkeypatch):
    monkeypatch.setenv("ADMIN_TOKEN", "configured-secret-value")
    with TestClient(app) as bare:
        wrong = bare.get("/clients", headers={"Authorization": "Bearer supplied-wrong-value"})
        missing = bare.get("/clients")
    for denied in (wrong, missing):
        assert denied.status_code == 401
        body = denied.text + str(dict(denied.headers))
        assert "configured-secret-value" not in body
        assert "supplied-wrong-value" not in body


def test_token_comparison_is_case_sensitive(api):
    with TestClient(app) as bare:
        assert bare.get("/clients", headers={"Authorization": "Bearer TEST-ADMIN-TOKEN"}).status_code == 401
        assert bare.get("/clients", headers={"Authorization": "Bearer Test-Admin-Token"}).status_code == 401
        assert bare.get("/clients", headers={"Authorization": "Bearer test-admin-token"}).status_code == 200


def test_token_followed_by_extra_words_or_embedded_whitespace_is_rejected(api):
    with TestClient(app) as bare:
        for value in ("Bearer test-admin-token extra", "Bearer test-admin-token\tx", "Bearer test admin token", "Bearer  test-admin-token"):
            assert bare.get("/clients", headers={"Authorization": value}).status_code == 401
        assert bare.get("/clients", headers={"Authorization": "Bearer test-admin-token"}).status_code == 200


def test_health_accepts_only_get_and_other_methods_answer_405_without_changing_clients(api):
    with TestClient(app) as bare:
        for method in ("post", "put", "delete", "patch"):
            assert getattr(bare, method)("/health").status_code == 405
        assert bare.get("/health").status_code == 200
    assert api.get("/clients").json() == []


def test_rejected_tokens_answer_with_a_bearer_challenge_and_no_token_echo(api):
    with TestClient(app) as bare:
        for headers in ({}, {"Authorization": "Bearer wrong-secret-value"}):
            r = bare.get("/clients", headers=headers)
            assert r.status_code == 401
            assert r.headers["www-authenticate"] == "Bearer"
            assert "wrong-secret-value" not in r.text
            assert "test-admin-token" not in r.text


def test_other_auth_schemes_carrying_the_correct_secret_are_rejected(api):
    with TestClient(app) as bare:
        for value in ("Basic test-admin-token", "Token test-admin-token", "test-admin-token", "Bearertest-admin-token", "Bearer: test-admin-token"):
            response = bare.get("/clients", headers={"Authorization": value})
            assert response.status_code == 401
            assert response.headers["www-authenticate"] == "Bearer"
        assert bare.get("/clients", headers={"Authorization": "Bearer test-admin-token"}).status_code == 200


def test_unauthenticated_requests_for_unknown_clients_get_401_not_404(api):
    with TestClient(app) as bare:
        for method, path in (("get", "/clients/9999"), ("get", "/clients/9999/draft"), ("post", "/clients/9999/publish"), ("get", "/clients/9999/versions/1")):
            assert getattr(bare, method)(path).status_code == 401
