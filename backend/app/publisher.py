import base64
import os
import re
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Protocol

import httpx

PUBLISHED_DIR = Path(os.getenv("PUBLISHED_DIR", Path(__file__).resolve().parents[1] / "published"))
SLUG_PATTERN = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,60}[a-z0-9])?$")
API = "https://api.github.com"
BRANCH = "main"
OWNER_PATTERN = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")


class PublishError(RuntimeError):
    pass


@dataclass(frozen=True)
class PublishResult:
    url: str
    commit: str | None = None


class Publisher(Protocol):
    def publish(self, slug: str, files: dict[str, bytes]) -> PublishResult: ...


def check_slug(slug: str) -> None:
    if not SLUG_PATTERN.fullmatch(slug):
        raise PublishError("Invalid site slug")


def check_path(path: str) -> None:
    pure = PurePosixPath(path)
    segments = path.split("/")
    if (
        not path
        or pure.is_absolute()
        or ".." in pure.parts
        or "\\" in path
        or "\x00" in path
        or path.startswith(".")
        or any(segment in ("", ".") for segment in segments)
    ):
        raise PublishError("Invalid file path in site output")


class LocalFolderPublisher:
    def __init__(self, root: Path | None = None) -> None:
        self.root = Path(root) if root else PUBLISHED_DIR

    def publish(self, slug: str, files: dict[str, bytes]) -> PublishResult:
        check_slug(slug)
        if not files:
            raise PublishError("No files to publish")
        for path in files:
            check_path(path)
        target = self.root / slug
        staging = previous = None
        try:
            self.root.mkdir(parents=True, exist_ok=True)
            staging = Path(tempfile.mkdtemp(prefix=f".{slug}-", dir=self.root))
            for path, content in files.items():
                destination = staging / path
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(content)
            if target.exists():
                previous = target.rename(staging.with_name(f"{staging.name}.old"))
            staging.rename(target)
        except OSError as error:
            if previous:
                previous.rename(target)
            if staging:
                shutil.rmtree(staging, ignore_errors=True)
            raise PublishError(f"Could not write site files: {type(error).__name__}") from None
        if previous:
            shutil.rmtree(previous, ignore_errors=True)
        return PublishResult(url=target.resolve().as_uri())


class GitHubPublisher:
    def __init__(self, token: str, owner: str, client: httpx.Client | None = None) -> None:
        self.owner = owner
        self.http = client
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }

    def send(self, method: str, path: str, json: dict | None = None) -> httpx.Response:
        try:
            return self.http.request(method, f"{API}{path}", headers=self.headers, json=json)
        except httpx.HTTPError as error:
            raise PublishError(f"GitHub request {method} {path.split('/')[-1]} failed: {type(error).__name__}") from None

    def request(self, method: str, path: str, expected: tuple[int, ...], json: dict | None = None) -> httpx.Response:
        response = self.send(method, path, json)
        if response.status_code not in expected:
            raise PublishError(f"GitHub request {method} {path.split('/')[-1]} failed with status {response.status_code}")
        return response

    def sha(self, method: str, path: str, expected: tuple[int, ...], *keys: str, json: dict | None = None) -> str:
        response = self.request(method, path, expected, json)
        try:
            value = response.json()
            for key in keys:
                value = value[key]
        except (ValueError, KeyError, TypeError):
            value = None
        if not isinstance(value, str):
            raise PublishError(f"GitHub request {method} {path.split('/')[-1]} returned an unexpected response")
        return value

    def ensure_repo(self, repo: str) -> None:
        found = self.request("GET", f"/repos/{self.owner}/{repo}", (200, 404))
        if found.status_code == 200:
            return
        body = {"name": repo, "private": False, "auto_init": True, "description": "Published clinic site"}
        created = self.send("POST", f"/orgs/{self.owner}/repos", body)
        if created.status_code == 404:
            if self.sha("GET", "/user", (200,), "login").lower() != self.owner.lower():
                raise PublishError("GITHUB_OWNER is neither an organization the token can use nor the token's own account")
            created = self.send("POST", "/user/repos", body)
        if created.status_code != 201:
            raise PublishError(f"GitHub repository creation failed with status {created.status_code}")

    def push_files(self, repo: str, files: dict[str, bytes], message: str) -> str:
        base = f"/repos/{self.owner}/{repo}"
        head = self.sha("GET", f"{base}/git/ref/heads/{BRANCH}", (200,), "object", "sha")
        parent = self.sha("GET", f"{base}/git/commits/{head}", (200,), "tree", "sha")
        entries = []
        for path, content in sorted(files.items()):
            blob = self.sha(
                "POST",
                f"{base}/git/blobs",
                (201,),
                "sha",
                json={"content": base64.b64encode(content).decode("ascii"), "encoding": "base64"},
            )
            entries.append({"path": path, "mode": "100644", "type": "blob", "sha": blob})
        tree = self.sha("POST", f"{base}/git/trees", (201,), "sha", json={"tree": entries})
        if tree == parent:
            return head
        commit = self.sha(
            "POST", f"{base}/git/commits", (201,), "sha", json={"message": message, "tree": tree, "parents": [head]}
        )
        self.request("PATCH", f"{base}/git/refs/heads/{BRANCH}", (200,), {"sha": commit, "force": False})
        return commit

    def enable_pages(self, repo: str) -> None:
        self.request(
            "POST",
            f"/repos/{self.owner}/{repo}/pages",
            (201, 409),
            {"source": {"branch": BRANCH, "path": "/"}},
        )

    def publish(self, slug: str, files: dict[str, bytes]) -> PublishResult:
        check_slug(slug)
        if not OWNER_PATTERN.fullmatch(self.owner):
            raise PublishError("GITHUB_OWNER is not a valid GitHub account name")
        if not files:
            raise PublishError("No files to publish")
        for path in files:
            check_path(path)
        if self.http is not None:
            return self.deploy(f"site-{slug}", files)
        with httpx.Client(timeout=30) as http:
            self.http = http
            try:
                return self.deploy(f"site-{slug}", files)
            finally:
                self.http = None

    def deploy(self, repo: str, files: dict[str, bytes]) -> PublishResult:
        self.ensure_repo(repo)
        commit = self.push_files(repo, files, "Publish site")
        self.enable_pages(repo)
        return PublishResult(url=f"https://{self.owner.lower()}.github.io/{repo}/", commit=commit)


def get_publisher() -> Publisher:
    token = os.getenv("GITHUB_TOKEN", "").strip()
    owner = os.getenv("GITHUB_OWNER", "").strip()
    if token and owner:
        return GitHubPublisher(token, owner)
    return LocalFolderPublisher()
