import base64
import json

import httpx
import pytest

from app import publisher
from app.publisher import GitHubPublisher, LocalFolderPublisher, PublishError, get_publisher

FILES = {"index.html": b"<h1>Hi</h1>", "assets/logo.png": b"\x89PNG"}


def test_local_publisher_writes_files_and_replaces_old(tmp_path):
    pub = LocalFolderPublisher(tmp_path)
    pub.publish("demo", {"old.txt": b"x", "index.html": b"a"})
    result = pub.publish("demo", FILES)
    assert (tmp_path / "demo" / "index.html").read_bytes() == b"<h1>Hi</h1>"
    assert (tmp_path / "demo" / "assets" / "logo.png").read_bytes() == b"\x89PNG"
    assert not (tmp_path / "demo" / "old.txt").exists()
    assert result.url.startswith("file://")


def test_local_publisher_leaves_no_staging_folder_and_keeps_other_sites(tmp_path):
    pub = LocalFolderPublisher(tmp_path)
    pub.publish("one", {"index.html": b"1"})
    pub.publish("two", {"index.html": b"2"})
    pub.publish("one", {"index.html": b"3"})
    assert sorted(p.name for p in tmp_path.iterdir()) == ["one", "two"]
    assert (tmp_path / "one" / "index.html").read_bytes() == b"3"
    assert (tmp_path / "two" / "index.html").read_bytes() == b"2"


def test_local_publisher_failure_keeps_previous_site_and_leaves_no_staging(tmp_path, monkeypatch):
    pub = LocalFolderPublisher(tmp_path)
    pub.publish("demo", {"index.html": b"old"})
    original = type(tmp_path).write_bytes

    def fail(self, data):
        raise OSError("disk full")

    monkeypatch.setattr(type(tmp_path), "write_bytes", fail)
    with pytest.raises(PublishError):
        pub.publish("demo", {"index.html": b"new"})
    monkeypatch.setattr(type(tmp_path), "write_bytes", original)
    assert (tmp_path / "demo" / "index.html").read_bytes() == b"old"
    assert [p.name for p in tmp_path.iterdir()] == ["demo"]


@pytest.mark.parametrize("path", ["../x", "/etc/x", "a/../../x", "a\\b", ".git/config", ""])
def test_local_publisher_rejects_bad_paths(tmp_path, path):
    with pytest.raises(PublishError):
        LocalFolderPublisher(tmp_path).publish("demo", {path: b"x"})


@pytest.mark.parametrize("path", ["assets/.git/config", "assets/.hidden.png", "a/b/.env"])
def test_local_publisher_rejects_hidden_segments_in_nested_paths(tmp_path, path):
    with pytest.raises(PublishError):
        LocalFolderPublisher(tmp_path).publish("demo", {"index.html": b"ok", path: b"x"})
    assert not (tmp_path / "demo").exists()


@pytest.mark.parametrize("path", ["a//b", "a/./b", "a/", "assets/\x00x.png"])
def test_local_publisher_rejects_empty_dot_and_nul_path_segments(tmp_path, path):
    with pytest.raises(PublishError):
        LocalFolderPublisher(tmp_path).publish("demo", {"index.html": b"ok", path: b"x"})
    assert not (tmp_path / "demo").exists()


@pytest.mark.parametrize("slug", ["../demo", "Demo", "a/b", "", "-a", "demo\n"])
def test_rejects_bad_slug(tmp_path, slug):
    with pytest.raises(PublishError):
        LocalFolderPublisher(tmp_path).publish(slug, FILES)


def test_slug_length_limit_accepts_62_characters_and_rejects_63(tmp_path):
    LocalFolderPublisher(tmp_path).publish("a" * 62, FILES)
    assert (tmp_path / ("a" * 62) / "index.html").exists()
    with pytest.raises(PublishError):
        LocalFolderPublisher(tmp_path).publish("a" * 63, FILES)
    assert not (tmp_path / ("a" * 63)).exists()


@pytest.mark.parametrize("slug", ["a", "7", "a-b", "9-clinic-1"])
def test_local_publisher_accepts_single_character_and_digit_edged_slugs(tmp_path, slug):
    LocalFolderPublisher(tmp_path).publish(slug, FILES)
    assert (tmp_path / slug / "index.html").read_bytes() == FILES["index.html"]


@pytest.mark.parametrize("slug", ["demo-", "a--", "-"])
def test_local_publisher_rejects_trailing_hyphen_slugs_and_writes_nothing(tmp_path, slug):
    with pytest.raises(PublishError):
        LocalFolderPublisher(tmp_path).publish(slug, FILES)
    assert not list(tmp_path.iterdir())


class FakeGitHub:
    def __init__(self, repo_exists=False, org=True, pages_status=201, same_tree=False, login="Acme"):
        self.calls = []
        self.blobs = []
        self.repo_exists = repo_exists
        self.org = org
        self.pages_status = pages_status
        self.same_tree = same_tree
        self.login = login

    def __call__(self, request: httpx.Request) -> httpx.Response:
        path = request.url.path
        self.calls.append((request.method, path))
        assert request.headers["authorization"] == "Bearer secret-token"
        body = json.loads(request.content) if request.content else {}
        if request.method == "GET" and path == "/repos/acme/site-demo":
            return httpx.Response(200 if self.repo_exists else 404, json={})
        if request.method == "POST" and path == "/orgs/acme/repos":
            if not self.org:
                return httpx.Response(404, json={})
            assert body["private"] is False and body["name"] == "site-demo"
            return httpx.Response(201, json={})
        if request.method == "GET" and path == "/user":
            return httpx.Response(200, json={"login": self.login})
        if request.method == "POST" and path == "/user/repos":
            return httpx.Response(201, json={})
        if path.endswith("/git/ref/heads/main"):
            return httpx.Response(200, json={"object": {"sha": "head1"}})
        if path.endswith("/git/commits/head1"):
            return httpx.Response(200, json={"tree": {"sha": "tree1"}})
        if path.endswith("/git/blobs"):
            self.blobs.append(base64.b64decode(body["content"]))
            return httpx.Response(201, json={"sha": f"blob{len(self.blobs)}"})
        if path.endswith("/git/trees"):
            self.tree = body["tree"]
            return httpx.Response(201, json={"sha": "tree1" if self.same_tree else "tree2"})
        if path.endswith("/git/commits"):
            assert body["parents"] == ["head1"] and body["tree"] == "tree2"
            return httpx.Response(201, json={"sha": "commit2"})
        if request.method == "PATCH" and path.endswith("/git/refs/heads/main"):
            assert body == {"sha": "commit2", "force": False}
            return httpx.Response(200, json={})
        if path.endswith("/pages"):
            assert body == {"source": {"branch": "main", "path": "/"}}
            return httpx.Response(self.pages_status, json={})
        return httpx.Response(500, json={})


def make(fake):
    return GitHubPublisher("secret-token", "acme", httpx.Client(transport=httpx.MockTransport(fake)))


def test_github_publish_creates_repo_pushes_one_commit_and_enables_pages():
    fake = FakeGitHub()
    result = make(fake).publish("demo", FILES)
    assert result.url == "https://acme.github.io/site-demo/"
    assert result.commit == "commit2"
    assert sorted(fake.blobs) == sorted(FILES.values())
    assert sorted(entry["path"] for entry in fake.tree) == ["assets/logo.png", "index.html"]
    assert [c for c in fake.calls if c[0] == "POST" and c[1].endswith("/git/commits")] == [("POST", "/repos/acme/site-demo/git/commits")]
    assert ("POST", "/repos/acme/site-demo/pages") in fake.calls


def test_github_existing_repo_is_not_recreated_and_existing_pages_ok():
    fake = FakeGitHub(repo_exists=True, pages_status=409)
    make(fake).publish("demo", FILES)
    assert not any(c[1].endswith("/repos") for c in fake.calls)


def test_github_falls_back_to_user_repo():
    fake = FakeGitHub(org=False)
    make(fake).publish("demo", FILES)
    assert ("POST", "/user/repos") in fake.calls


def test_github_never_creates_the_repo_under_a_different_account():
    fake = FakeGitHub(org=False, login="someone-else")
    with pytest.raises(PublishError) as raised:
        make(fake).publish("demo", FILES)
    assert "secret-token" not in str(raised.value)
    assert ("POST", "/user/repos") not in fake.calls
    assert not any("/git/" in path or path.endswith("/pages") for _, path in fake.calls)


def test_github_unchanged_tree_makes_no_commit():
    fake = FakeGitHub(repo_exists=True, same_tree=True)
    result = make(fake).publish("demo", FILES)
    assert result.commit == "head1"
    assert not any(c[1].endswith("/git/commits") and c[0] == "POST" for c in fake.calls)


def test_github_error_does_not_leak_token():
    def deny(request):
        return httpx.Response(401, json={"message": "Bad credentials"})

    with pytest.raises(PublishError) as raised:
        make(deny).publish("demo", FILES)
    assert "secret-token" not in str(raised.value)
    assert "401" in str(raised.value)


def test_github_network_failure_becomes_publish_error():
    def broken(request):
        raise httpx.ConnectTimeout("timed out", request=request)

    with pytest.raises(PublishError) as raised:
        make(broken).publish("demo", FILES)
    assert "ConnectTimeout" in str(raised.value)
    assert "secret-token" not in str(raised.value)


def test_github_repo_creation_network_failure_becomes_publish_error():
    def handler(request):
        if request.method == "GET":
            return httpx.Response(404, json={})
        raise httpx.ConnectError("refused", request=request)

    with pytest.raises(PublishError):
        make(handler).publish("demo", FILES)


def test_github_failed_tree_creation_never_moves_the_branch():
    class Failing(FakeGitHub):
        def __call__(self, request):
            if request.url.path.endswith("/git/trees"):
                self.calls.append((request.method, request.url.path))
                return httpx.Response(422, json={})
            return super().__call__(request)

    fake = Failing(repo_exists=True)
    with pytest.raises(PublishError) as raised:
        make(fake).publish("demo", FILES)
    assert "422" in str(raised.value)
    assert not any(method in ("PATCH", "PUT") for method, _ in fake.calls)
    assert not any(path.endswith("/pages") for _, path in fake.calls)


def test_github_failed_commit_creation_never_moves_the_branch():
    class Failing(FakeGitHub):
        def __call__(self, request):
            if request.method == "POST" and request.url.path.endswith("/git/commits"):
                self.calls.append((request.method, request.url.path))
                return httpx.Response(500, json={})
            return super().__call__(request)

    fake = Failing(repo_exists=True)
    with pytest.raises(PublishError) as raised:
        make(fake).publish("demo", FILES)
    assert "500" in str(raised.value)
    assert "secret-token" not in str(raised.value)
    assert not any(method in ("PATCH", "PUT") for method, _ in fake.calls)
    assert not any(path.endswith("/pages") for _, path in fake.calls)


def test_get_publisher_selects_by_env(monkeypatch, tmp_path):
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    monkeypatch.delenv("GITHUB_OWNER", raising=False)
    assert isinstance(get_publisher(), LocalFolderPublisher)
    monkeypatch.setenv("GITHUB_TOKEN", "t")
    assert isinstance(get_publisher(), LocalFolderPublisher)
    monkeypatch.setenv("GITHUB_OWNER", "acme")
    assert isinstance(get_publisher(), GitHubPublisher)


def test_github_rejected_ref_update_raises_and_skips_pages():
    class Rejecting(FakeGitHub):
        def __call__(self, request):
            if request.method == "PATCH":
                self.calls.append((request.method, request.url.path))
                return httpx.Response(422, json={})
            return super().__call__(request)

    fake = Rejecting(repo_exists=True)
    with pytest.raises(PublishError) as raised:
        make(fake).publish("demo", FILES)
    assert "422" in str(raised.value)
    assert "secret-token" not in str(raised.value)
    assert not any(path.endswith("/pages") for _, path in fake.calls)


@pytest.mark.parametrize("slug,path", [("Bad_Slug", "index.html"), ("-demo", "index.html"), ("demo", "../x"), ("demo", ".git/config"), ("demo", "/etc/x")])
def test_github_rejects_bad_slug_or_path_before_any_request(slug, path):
    fake = FakeGitHub()
    with pytest.raises(PublishError):
        make(fake).publish(slug, {path: b"x"})
    assert fake.calls == []


def test_get_publisher_stays_local_when_only_owner_or_blank_values_are_set(monkeypatch):
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    monkeypatch.setenv("GITHUB_OWNER", "acme")
    assert isinstance(get_publisher(), LocalFolderPublisher)
    monkeypatch.setenv("GITHUB_TOKEN", "")
    assert isinstance(get_publisher(), LocalFolderPublisher)
    monkeypatch.setenv("GITHUB_TOKEN", "t")
    monkeypatch.setenv("GITHUB_OWNER", "")
    assert isinstance(get_publisher(), LocalFolderPublisher)


def test_github_failed_blob_creation_creates_no_tree_commit_or_pages():
    class Failing(FakeGitHub):
        def __call__(self, request):
            if request.url.path.endswith("/git/blobs"):
                self.calls.append((request.method, request.url.path))
                return httpx.Response(500, json={})
            return super().__call__(request)

    fake = Failing(repo_exists=True)
    with pytest.raises(PublishError) as raised:
        make(fake).publish("demo", FILES)
    assert "500" in str(raised.value) and "secret-token" not in str(raised.value)
    assert not any(path.endswith(("/git/trees", "/git/commits", "/pages")) for _, path in fake.calls)
    assert not any(method == "PATCH" for method, _ in fake.calls)


def test_github_rejected_repo_creation_raises_and_pushes_nothing():
    class Rejecting(FakeGitHub):
        def __call__(self, request):
            if request.method == "POST" and request.url.path == "/orgs/acme/repos":
                self.calls.append((request.method, request.url.path))
                return httpx.Response(403, json={"message": "forbidden"})
            return super().__call__(request)

    fake = Rejecting()
    with pytest.raises(PublishError) as raised:
        make(fake).publish("demo", FILES)
    assert "403" in str(raised.value) and "secret-token" not in str(raised.value)
    assert not any("/git/" in path or path.endswith("/pages") for _, path in fake.calls)
    assert ("POST", "/user/repos") not in fake.calls


def test_github_failed_pages_enable_raises_without_leaking_token_after_the_commit():
    fake = FakeGitHub(pages_status=500)
    with pytest.raises(PublishError) as raised:
        make(fake).publish("demo", FILES)
    assert "secret-token" not in str(raised.value)
    assert "500" in str(raised.value)
    assert ("PATCH", "/repos/acme/site-demo/git/refs/heads/main") in fake.calls


def test_local_publisher_bad_path_keeps_existing_site_and_creates_no_staging(tmp_path):
    pub = LocalFolderPublisher(tmp_path)
    pub.publish("demo", {"index.html": b"old"})
    with pytest.raises(PublishError):
        pub.publish("demo", {"index.html": b"new", "../escape.txt": b"x"})
    assert (tmp_path / "demo" / "index.html").read_bytes() == b"old"
    assert [p.name for p in tmp_path.iterdir()] == ["demo"]
    assert not (tmp_path.parent / "escape.txt").exists()


def test_github_pages_url_uses_lowercased_owner():
    fake = FakeGitHub(repo_exists=True)

    def lowered(request: httpx.Request) -> httpx.Response:
        return fake(httpx.Request(request.method, str(request.url).replace("/Acme/", "/acme/"), headers=request.headers, content=request.content))

    http = httpx.Client(transport=httpx.MockTransport(lowered))
    result = GitHubPublisher("secret-token", "Acme", http).publish("demo", FILES)
    assert result.url == "https://acme.github.io/site-demo/"


def test_github_missing_branch_ref_raises_without_leaking_token_and_uploads_nothing():
    class NoRef(FakeGitHub):
        def __call__(self, request):
            if request.url.path.endswith("/git/ref/heads/main"):
                self.calls.append((request.method, request.url.path))
                return httpx.Response(404, json={"message": "Not Found"})
            return super().__call__(request)

    fake = NoRef(repo_exists=True)
    with pytest.raises(PublishError) as raised:
        make(fake).publish("demo", FILES)
    assert "404" in str(raised.value) and "secret-token" not in str(raised.value)
    assert not any(path.endswith(("/git/blobs", "/git/trees", "/git/commits", "/pages")) for _, path in fake.calls)


def test_github_tree_entries_are_regular_blobs_mapped_to_their_own_content():
    fake = FakeGitHub(repo_exists=True)
    make(fake).publish("demo", FILES)
    assert all(entry["mode"] == "100644" and entry["type"] == "blob" for entry in fake.tree)
    by_path = {entry["path"]: entry["sha"] for entry in fake.tree}
    assert len(set(by_path.values())) == len(FILES)
    for path, content in FILES.items():
        assert fake.blobs[int(by_path[path].removeprefix("blob")) - 1] == content


def test_local_publisher_preserves_binary_and_empty_files_byte_for_byte(tmp_path):
    binary = bytes(range(256)) * 4
    LocalFolderPublisher(tmp_path).publish("demo", {"assets/a/b/photo.bin": binary, "empty.txt": b""})
    assert (tmp_path / "demo" / "assets" / "a" / "b" / "photo.bin").read_bytes() == binary
    assert (tmp_path / "demo" / "empty.txt").read_bytes() == b""


def test_github_unexpected_repo_lookup_status_raises_and_creates_nothing():
    class Denied(FakeGitHub):
        def __call__(self, request):
            if request.method == "GET" and request.url.path == "/repos/acme/site-demo":
                self.calls.append((request.method, request.url.path))
                return httpx.Response(403, json={"message": "forbidden"})
            return super().__call__(request)

    fake = Denied()
    with pytest.raises(PublishError) as raised:
        make(fake).publish("demo", FILES)
    assert "403" in str(raised.value) and "secret-token" not in str(raised.value)
    assert fake.calls == [("GET", "/repos/acme/site-demo")]


def test_local_publisher_rejects_empty_file_set_and_keeps_existing_site(tmp_path):
    pub = LocalFolderPublisher(tmp_path)
    pub.publish("demo", {"index.html": b"keep"})
    with pytest.raises(PublishError):
        pub.publish("demo", {})
    assert (tmp_path / "demo" / "index.html").read_bytes() == b"keep"
    assert [p.name for p in tmp_path.iterdir()] == ["demo"]


def test_github_rejects_empty_file_set_before_any_request():
    calls = []

    def handler(request):
        calls.append(request)
        return httpx.Response(500)

    pub = GitHubPublisher("tok", "owner", client=httpx.Client(transport=httpx.MockTransport(handler)))
    with pytest.raises(PublishError):
        pub.publish("demo", {})
    assert calls == []


def test_local_publisher_accepts_cname_and_dotted_nested_asset_names(tmp_path):
    files = {"index.html": b"ok", "CNAME": b"clinic.example.com\n", "assets/a.b.c.png": b"x", "assets/deep/img-1_v2.webp": b"y"}
    LocalFolderPublisher(tmp_path).publish("demo", files)
    for path, content in files.items():
        assert (tmp_path / "demo" / path).read_bytes() == content


def test_github_requests_send_api_version_and_accept_headers():
    seen = []
    fake = FakeGitHub()

    def spy(request):
        seen.append((request.headers["accept"], request.headers["x-github-api-version"]))
        return fake(request)

    make(spy).publish("demo", FILES)
    assert seen
    assert set(seen) == {("application/vnd.github+json", "2022-11-28")}


@pytest.mark.parametrize("body", [b"<html>", b"{}", b"[]", b'{"object": null}', b'{"object": {"sha": 1}}'])
def test_github_publisher_turns_unexpected_responses_into_publish_error(body):
    calls = []

    def handler(request):
        calls.append(request.method)
        if request.url.path.endswith("/git/ref/heads/main"):
            return httpx.Response(200, content=body)
        return httpx.Response(200, json={})

    client = httpx.Client(transport=httpx.MockTransport(handler))
    with pytest.raises(PublishError) as raised:
        GitHubPublisher("secret-token", "owner", client).publish("demo", FILES)
    assert "unexpected response" in str(raised.value)
    assert "secret-token" not in str(raised.value)
    assert calls == ["GET", "GET"]


def test_get_publisher_ignores_whitespace_around_github_settings(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", " secret-token\n")
    monkeypatch.setenv("GITHUB_OWNER", " acme \r\n")
    publisher = get_publisher()
    assert isinstance(publisher, GitHubPublisher)
    assert publisher.owner == "acme"
    assert publisher.headers["Authorization"] == "Bearer secret-token"


def test_get_publisher_treats_whitespace_only_settings_as_unset(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "  \n")
    monkeypatch.setenv("GITHUB_OWNER", "acme")
    assert isinstance(get_publisher(), LocalFolderPublisher)


@pytest.mark.parametrize("pages_status", [201, 500])
def test_github_publisher_closes_the_http_client_it_creates(monkeypatch, pages_status):
    fake = FakeGitHub(pages_status=pages_status)
    created = []
    real_client = httpx.Client

    def factory(**kwargs):
        created.append(real_client(transport=httpx.MockTransport(fake), **kwargs))
        return created[-1]

    monkeypatch.setattr(httpx, "Client", factory)
    publisher = GitHubPublisher("secret-token", "acme")
    if pages_status == 201:
        publisher.publish("demo", FILES)
    else:
        with pytest.raises(PublishError):
            publisher.publish("demo", FILES)
    assert len(created) == 1
    assert created[0].is_closed


def test_local_publisher_reports_unusable_output_folder(tmp_path):
    blocker = tmp_path / "published"
    blocker.write_bytes(b"keep")
    with pytest.raises(PublishError):
        LocalFolderPublisher(blocker).publish("demo", {"index.html": b"x"})
    assert blocker.read_bytes() == b"keep"


def test_local_publisher_failed_swap_restores_previous_site(tmp_path, monkeypatch):
    pub = LocalFolderPublisher(tmp_path)
    pub.publish("demo", {"index.html": b"old"})
    original = type(tmp_path).rename

    def fail_new_site(self, target):
        if self.name.startswith(".demo-") and not self.name.endswith(".old"):
            raise OSError("cannot rename")
        return original(self, target)

    monkeypatch.setattr(type(tmp_path), "rename", fail_new_site)
    with pytest.raises(PublishError):
        pub.publish("demo", {"index.html": b"new"})
    assert (tmp_path / "demo" / "index.html").read_bytes() == b"old"
    assert [p.name for p in tmp_path.iterdir()] == ["demo"]


@pytest.mark.parametrize("owner", ["acme/other", "../x", "acme?x=1", "-acme", "acme-", "a" * 40, "ac me"])
def test_github_rejects_unsafe_owner_before_any_request(owner):
    calls = []

    def handler(request):
        calls.append(request)
        return httpx.Response(500)

    pub = GitHubPublisher("tok", owner, client=httpx.Client(transport=httpx.MockTransport(handler)))
    with pytest.raises(PublishError):
        pub.publish("demo", FILES)
    assert calls == []


def test_local_publisher_file_and_folder_name_clash_keeps_existing_site_and_leaves_no_staging(tmp_path):
    pub = LocalFolderPublisher(tmp_path)
    pub.publish("demo", FILES)
    with pytest.raises(PublishError):
        pub.publish("demo", {"index.html": b"a", "index.html/inner.txt": b"b"})
    assert (tmp_path / "demo" / "index.html").read_bytes() == b"<h1>Hi</h1>"
    assert [p.name for p in tmp_path.iterdir()] == ["demo"]


def test_github_publishes_cname_at_the_repo_root_with_its_exact_content():
    fake = FakeGitHub(repo_exists=True)
    files = {**FILES, "CNAME": b"clinic.example.com\n"}
    make(fake).publish("demo", files)
    by_path = {entry["path"]: entry["sha"] for entry in fake.tree}
    assert "CNAME" in by_path
    assert fake.blobs[int(by_path["CNAME"].removeprefix("blob")) - 1] == b"clinic.example.com\n"


def test_github_tree_is_built_without_a_base_tree_so_removed_files_drop_out_of_the_site():
    class Recording(FakeGitHub):
        def __call__(self, request):
            if request.method == "POST" and request.url.path.endswith("/git/trees"):
                self.tree_body = json.loads(request.content)
            return super().__call__(request)

    fake = Recording(repo_exists=True)
    make(fake).publish("demo", {"index.html": b"<h1>Hi</h1>"})
    assert "base_tree" not in fake.tree_body
    assert [entry["path"] for entry in fake.tree_body["tree"]] == ["index.html"]


def test_local_publisher_republish_leaves_other_sites_untouched_and_no_leftover_folders(tmp_path):
    pub = LocalFolderPublisher(tmp_path)
    pub.publish("other", {"index.html": b"other"})
    pub.publish("demo", FILES)
    pub.publish("demo", {"index.html": b"v2"})
    assert (tmp_path / "other" / "index.html").read_bytes() == b"other"
    assert (tmp_path / "demo" / "index.html").read_bytes() == b"v2"
    assert not (tmp_path / "demo" / "assets").exists()
    assert sorted(p.name for p in tmp_path.iterdir()) == ["demo", "other"]


@pytest.mark.parametrize("path", ["a\x00b", "a//b", "a/./b", "a/", "./a"])
def test_check_path_rejects_nul_empty_and_dot_segments(path):
    with pytest.raises(PublishError):
        publisher.check_path(path)


@pytest.mark.parametrize("path", ["index.html", "assets/0123456789abcdef.png", "CNAME", "a/b/c.css"])
def test_check_path_accepts_ordinary_site_paths(path):
    publisher.check_path(path)


@pytest.mark.parametrize("slug", ["", "Demo", "-demo", "demo-", "de_mo", "de.mo", "../demo", "demo/x", "a" * 63])
def test_check_slug_rejects_unsafe_or_malformed_slugs(slug):
    with pytest.raises(PublishError):
        publisher.check_slug(slug)


@pytest.mark.parametrize("slug", ["a", "demo", "demo-clinic-2", "a" * 62])
def test_check_slug_accepts_lowercase_alphanumeric_slugs_with_inner_hyphens(slug):
    publisher.check_slug(slug)


def test_local_publisher_url_points_at_the_site_folder_of_that_slug(tmp_path):
    pub = LocalFolderPublisher(tmp_path)
    first = pub.publish("alpha", FILES)
    second = pub.publish("beta", FILES)
    assert first.url == (tmp_path / "alpha").resolve().as_uri()
    assert second.url == (tmp_path / "beta").resolve().as_uri()
    assert first.url != second.url


def test_local_publisher_result_has_no_commit_and_deeply_nested_files_are_written(tmp_path):
    result = LocalFolderPublisher(tmp_path).publish("deep", {"index.html": b"i", "assets/a/b/c/pic.png": b"\x89PNG"})
    assert result.commit is None
    assert (tmp_path / "deep" / "assets" / "a" / "b" / "c" / "pic.png").read_bytes() == b"\x89PNG"


def test_local_publisher_rejects_an_empty_file_set_and_keeps_the_existing_site(tmp_path):
    pub = LocalFolderPublisher(tmp_path)
    pub.publish("demo", FILES)
    with pytest.raises(PublishError):
        pub.publish("demo", {})
    assert (tmp_path / "demo" / "index.html").read_bytes() == b"<h1>Hi</h1>"
    with pytest.raises(PublishError):
        pub.publish("fresh", {})
    assert not (tmp_path / "fresh").exists()
    assert sorted(p.name for p in tmp_path.iterdir()) == ["demo"]


def test_local_publisher_writes_file_names_with_spaces_and_non_ascii_letters(tmp_path):
    files = {"index.html": b"<h1>Hi</h1>", "assets/our team.png": b"\x89PNG1", "assets/clínica.jpg": b"\xff\xd8\xff"}
    LocalFolderPublisher(tmp_path).publish("unicode-names", files)
    site = tmp_path / "unicode-names"
    for path, content in files.items():
        assert (site / path).read_bytes() == content
    assert sorted(p.name for p in tmp_path.iterdir()) == ["unicode-names"]


@pytest.mark.parametrize("path", ["..", "a/..", "../", "/", "/index.html", "a\\..\\b", "C:\\x", "a/b\\c"])
def test_check_path_rejects_parent_absolute_and_backslash_paths(path):
    with pytest.raises(PublishError):
        publisher.check_path(path)


def test_github_publish_runs_requests_in_order_and_moves_the_branch_only_after_the_commit():
    fake = FakeGitHub()
    make(fake).publish("demo", FILES)
    steps = [(method, path.removeprefix("/repos/acme/site-demo")) for method, path in fake.calls]
    order = [
        ("POST", "/orgs/acme/repos"),
        ("GET", "/git/ref/heads/main"),
        ("GET", "/git/commits/head1"),
        ("POST", "/git/trees"),
        ("POST", "/git/commits"),
        ("PATCH", "/git/refs/heads/main"),
        ("POST", "/pages"),
    ]
    positions = [steps.index(step) for step in order]
    assert positions == sorted(positions)
    assert steps.count(("POST", "/git/commits")) == 1
    assert steps.count(("PATCH", "/git/refs/heads/main")) == 1


def test_github_commit_message_is_fixed_and_carries_no_token_owner_or_file_content():
    fake = FakeGitHub(repo_exists=True)
    messages = []

    def capture(request):
        if request.method == "POST" and request.url.path.endswith("/git/commits"):
            messages.append(json.loads(request.content)["message"])
        return fake(request)

    GitHubPublisher("secret-token", "acme", httpx.Client(transport=httpx.MockTransport(capture))).publish("demo", FILES)
    assert messages == ["Publish site"]


def test_local_publisher_rejects_empty_file_set_and_keeps_existing_site(tmp_path):
    pub = LocalFolderPublisher(tmp_path)
    pub.publish("demo", {"index.html": b"keep"})
    with pytest.raises(PublishError):
        pub.publish("demo", {})
    assert (tmp_path / "demo" / "index.html").read_bytes() == b"keep"
    assert [p.name for p in tmp_path.iterdir()] == ["demo"]
