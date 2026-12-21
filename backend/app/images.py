import base64
import binascii
import copy
import hashlib
import re
from typing import Any

MAX_IMAGE_BYTES = 5 * 1024 * 1024
MAX_TOTAL_BYTES = 25 * 1024 * 1024
DATA_URL = re.compile(r"^data:([\w.+-]+/[\w.+-]+)?((?:;[\w.+=-]+)*?)(;base64)?,(.*)$", re.DOTALL | re.IGNORECASE)
BARE_BASE64 = re.compile(r"^[A-Za-z0-9+/\r\n]{64,}={0,2}$")
SIGNATURES = (
    (b"\x89PNG\r\n\x1a\n", "png"),
    (b"\xff\xd8\xff", "jpg"),
    (b"GIF87a", "gif"),
    (b"GIF89a", "gif"),
)
SVG_PROLOG = re.compile(rb"\s+|<\?.*?\?>|<!--.*?-->|<!DOCTYPE[^>\[]*(?:\[.*?\]\s*)?>", re.DOTALL)
SVG_ROOT = re.compile(rb"<svg[\s/>]")
SVG_ACTIVE = re.compile(rb"<\s*(?:script|foreignObject|iframe|object|embed)\b|\bon[a-z]+\s*=|javascript\s*:", re.IGNORECASE)


class ImageError(ValueError):
    pass


def is_svg(data: bytes) -> bool:
    position = 3 if data.startswith(b"\xef\xbb\xbf") else 0
    while match := SVG_PROLOG.match(data, position):
        position = match.end()
    return SVG_ROOT.match(data, position) is not None


def sniff(data: bytes) -> str | None:
    for magic, ext in SIGNATURES:
        if data.startswith(magic):
            return ext
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    if is_svg(data):
        return "svg"
    return None


def decode(src: str) -> bytes | None:
    text = src.lstrip()
    match = DATA_URL.match(text)
    if not match and text[:5].lower() == "data:":
        raise ImageError("Image data URL is malformed")
    if match:
        if not match.group(3):
            raise ImageError("Only base64 data URLs are supported")
        payload = match.group(4)
    elif BARE_BASE64.match(src):
        payload = src
    else:
        return None
    try:
        data = base64.b64decode(re.sub(r"\s+", "", payload), validate=True)
    except (binascii.Error, ValueError):
        if match:
            raise ImageError("Image data is not valid base64")
        return None
    if not match and sniff(data) is None:
        return None
    return data


def extract_images(clinic: dict[str, Any]) -> tuple[dict[str, Any], dict[str, bytes]]:
    result = copy.deepcopy(clinic)
    assets: dict[str, bytes] = {}
    total = 0

    def visit(node: Any) -> None:
        nonlocal total
        if isinstance(node, dict):
            src = node.get("src")
            if isinstance(src, str):
                data = decode(src)
                if data is not None:
                    if len(data) > MAX_IMAGE_BYTES:
                        raise ImageError("An image is larger than the 5 MB limit")
                    ext = sniff(data)
                    if ext is None:
                        raise ImageError("Unsupported image type")
                    if ext == "svg" and SVG_ACTIVE.search(data):
                        raise ImageError("SVG images cannot contain scripts or embedded content")
                    path = f"assets/{hashlib.sha256(data).hexdigest()[:16]}.{ext}"
                    if path not in assets:
                        total += len(data)
                        if total > MAX_TOTAL_BYTES:
                            raise ImageError("Images are larger than the 25 MB total limit")
                        assets[path] = data
                    node["src"] = path
            for value in node.values():
                visit(value)
        elif isinstance(node, list):
            for item in node:
                visit(item)

    visit(result)
    return result, assets
