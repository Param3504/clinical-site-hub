import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE_DIR = ROOT / "site-template"
CONFIG_SCRIPT = ROOT / "scripts" / "site-config.mjs"
TEMPLATE_FILES = ("index.html", "styles.css", "components.js", "app.js")


class BuildError(RuntimeError):
    pass


def render_site_config(clinic: dict[str, Any]) -> bytes:
    node = shutil.which("node")
    if not node:
        raise BuildError("node is required to build sites")
    try:
        result = subprocess.run(
            [node, str(CONFIG_SCRIPT)],
            input=json.dumps(clinic).encode("utf-8"),
            capture_output=True,
            timeout=30,
            check=False,
        )
    except (subprocess.TimeoutExpired, OSError):
        raise BuildError("site config could not be generated") from None
    if result.returncode != 0:
        raise BuildError("site config could not be generated")
    return result.stdout


def build_site(clinic: dict[str, Any]) -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    for name in TEMPLATE_FILES:
        files[name] = (TEMPLATE_DIR / name).read_bytes()
    for image in sorted((TEMPLATE_DIR / "images").rglob("*")):
        if image.is_file():
            files[image.relative_to(TEMPLATE_DIR).as_posix()] = image.read_bytes()
    files["site.config.js"] = render_site_config(clinic)
    return files
