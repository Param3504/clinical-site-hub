import json
import shutil
import subprocess
from pathlib import Path

import pytest

from app import builder
from app.builder import ROOT, TEMPLATE_FILES, BuildError, build_site
from app.validation import prune

SAMPLE = ROOT / "clients" / "demo-meridian" / "clinic.json"

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")


def sample():
    return prune(json.loads(SAMPLE.read_text(encoding="utf-8")))


def test_build_contains_template_images_and_config():
    files = build_site(sample())
    assert set(TEMPLATE_FILES) <= set(files)
    assert "site.config.js" in files
    assert any(p.startswith("images/") for p in files)
    assert all(isinstance(v, bytes) for v in files.values())
    assert files["site.config.js"].startswith(b"window.SITE_CONFIG = {")


def test_output_matches_build_script(tmp_path):
    slug = "parity-check"
    client_dir = ROOT / "clients" / slug
    out = ROOT / "dist" / slug
    client_dir.mkdir()
    try:
        (client_dir / "clinic.json").write_text(json.dumps(sample()), encoding="utf-8")
        subprocess.run(["node", str(ROOT / "scripts" / "build-site.mjs"), slug], check=True, capture_output=True, cwd=ROOT)
        files = build_site(sample())
        for path, data in files.items():
            assert (out / path).read_bytes() == data, path
        built = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
        assert built == set(files)
    finally:
        shutil.rmtree(client_dir, ignore_errors=True)
        shutil.rmtree(out, ignore_errors=True)


def test_missing_node_or_failing_script_raises_build_error(monkeypatch):
    monkeypatch.setattr(builder.shutil, "which", lambda name: None)
    with pytest.raises(BuildError, match="node is required"):
        build_site(sample())
    monkeypatch.undo()
    monkeypatch.setattr(builder, "CONFIG_SCRIPT", ROOT / "scripts" / "does-not-exist.mjs")
    with pytest.raises(BuildError, match="could not be generated"):
        build_site(sample())


def test_build_does_not_mutate_input():
    clinic = sample()
    before = json.dumps(clinic, sort_keys=True)
    build_site(clinic)
    assert json.dumps(clinic, sort_keys=True) == before


def test_build_is_deterministic():
    assert build_site(sample()) == build_site(sample())


def test_special_characters_survive_in_site_config():
    clinic = sample()
    name = 'Dr. "Q" </script><b>& \\ \u2028 Clinic'
    clinic["brand"]["name"] = name
    text = build_site(clinic)["site.config.js"].decode("utf-8")
    prefix = "window.SITE_CONFIG = "
    assert text.startswith(prefix) and text.endswith(";\n")
    config = json.loads(text[len(prefix):-2])

    def strings(node):
        if isinstance(node, str):
            yield node
        elif isinstance(node, dict):
            for v in node.values():
                yield from strings(v)
        elif isinstance(node, list):
            for v in node:
                yield from strings(v)

    assert any(name in s for s in strings(config))


@pytest.mark.parametrize("failure", [subprocess.TimeoutExpired("node", 30), OSError("cannot execute")])
def test_node_that_hangs_or_cannot_start_raises_build_error(monkeypatch, failure):
    def fail(*args, **kwargs):
        raise failure

    monkeypatch.setattr(builder.subprocess, "run", fail)
    with pytest.raises(BuildError, match="could not be generated"):
        build_site(sample())


def test_every_built_path_is_accepted_by_the_publisher_path_check():
    from app.publisher import check_path

    files = build_site(sample())
    assert files and all(isinstance(content, bytes) and content for content in files.values())
    for path in files:
        check_path(path)


def test_template_files_and_images_are_copied_byte_for_byte():
    files = build_site(sample())
    template = ROOT / "site-template"
    for name in TEMPLATE_FILES:
        assert files[name] == (template / name).read_bytes()
    for image in (template / "images").rglob("*"):
        if image.is_file():
            assert files[image.relative_to(template).as_posix()] == image.read_bytes()


def test_different_clinics_differ_only_in_the_site_config():
    first = sample()
    second = sample()
    second["brand"]["name"] = "Another Clinic"
    one = build_site(first)
    two = build_site(second)
    assert set(one) == set(two)
    assert {path for path in one if one[path] != two[path]} == {"site.config.js"}
    assert b"Another Clinic" in two["site.config.js"]


@pytest.mark.parametrize("clinic", [{}, {"brand": {}}, {"brand": None}])
def test_clinic_without_required_fields_raises_build_error(clinic):
    with pytest.raises(BuildError):
        build_site(clinic)
