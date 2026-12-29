import base64
import copy

import pytest

from app import images
from app.images import ImageError, extract_images

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 80
JPG = b"\xff\xd8\xff\xe0" + b"\x01" * 80


def data_url(raw, mime="image/png"):
    return f"data:{mime};base64," + base64.b64encode(raw).decode()


def test_data_url_is_replaced_with_asset_path():
    clinic = {"brand": {"logo": {"src": data_url(PNG), "alt": "Logo"}}}
    out, assets = extract_images(clinic)
    src = out["brand"]["logo"]["src"]
    assert src.startswith("assets/") and src.endswith(".png")
    assert assets == {src: PNG}
    assert out["brand"]["logo"]["alt"] == "Logo"
    assert clinic["brand"]["logo"]["src"].startswith("data:")


def test_bare_base64_and_nested_lists():
    clinic = {"doctors": [{"photo": {"src": base64.b64encode(JPG).decode()}}], "gallery": [{"src": data_url(JPG, "image/jpeg")}]}
    out, assets = extract_images(clinic)
    assert out["doctors"][0]["photo"]["src"] == out["gallery"][0]["src"]
    assert len(assets) == 1 and out["gallery"][0]["src"].endswith(".jpg")


def test_urls_and_paths_are_untouched():
    clinic = {"a": {"src": "https://example.com/x.png"}, "b": {"src": "images/hero.jpg"}, "c": {"src": "abc"}}
    out, assets = extract_images(clinic)
    assert out == clinic and assets == {}


def test_rejects_oversized_unsupported_and_invalid():
    with pytest.raises(ImageError):
        extract_images({"a": {"src": data_url(PNG + b"\x00" * images.MAX_IMAGE_BYTES)}})
    with pytest.raises(ImageError):
        extract_images({"a": {"src": data_url(b"<html></html>" * 10, "image/svg+xml")}})
    with pytest.raises(ImageError):
        extract_images({"a": {"src": "data:image/png;base64,@@@"}})
    with pytest.raises(ImageError):
        extract_images({"a": {"src": "data:image/png,rawtext"}})


def test_total_limit(monkeypatch):
    monkeypatch.setattr(images, "MAX_TOTAL_BYTES", 150)
    clinic = {"a": {"src": data_url(PNG)}, "b": {"src": data_url(JPG)}}
    with pytest.raises(ImageError):
        extract_images(clinic)


def test_identical_images_share_one_asset_and_input_is_not_mutated():
    url = data_url(PNG)
    clinic = {"brand": {"logo": {"src": url}}, "photos": [{"src": url}, {"src": url}]}
    result, assets = extract_images(clinic)
    assert len(assets) == 1
    path = next(iter(assets))
    assert result["brand"]["logo"]["src"] == path
    assert [p["src"] for p in result["photos"]] == [path, path]
    assert clinic["brand"]["logo"]["src"] == url


def test_extension_follows_image_content_not_declared_mime():
    gif = b"GIF89a" + b"\x00" * 80
    webp = b"RIFF\x00\x00\x00\x00WEBP" + b"\x00" * 80
    clinic = {k: {"src": v} for k, v in {"a": data_url(JPG, "image/png"), "b": data_url(gif, "image/jpeg"), "c": data_url(webp, "image/png")}.items()}
    out, assets = extract_images(clinic)
    paths = {k: out[k]["src"] for k in "abc"}
    assert paths["a"].endswith(".jpg") and paths["b"].endswith(".gif") and paths["c"].endswith(".webp")
    assert set(assets) == set(paths.values())


@pytest.mark.parametrize("src", ["data:image/svg+xml,%3Csvg%3E%3C/svg%3E", "data:text/plain,hello"])
def test_non_base64_data_urls_are_rejected(src):
    with pytest.raises(ImageError):
        extract_images({"a": {"src": src}})


def test_image_exactly_at_limit_is_accepted(monkeypatch):
    monkeypatch.setattr(images, "MAX_IMAGE_BYTES", len(PNG))
    out, assets = extract_images({"a": {"src": data_url(PNG)}})
    assert list(assets.values()) == [PNG]
    with pytest.raises(ImageError):
        extract_images({"a": {"src": data_url(PNG + b"\x00")}})


def test_duplicate_images_do_not_count_twice_toward_total(monkeypatch):
    monkeypatch.setattr(images, "MAX_TOTAL_BYTES", len(PNG))
    url = data_url(PNG)
    out, assets = extract_images({"a": {"src": url}, "b": {"src": url}, "c": [{"src": url}]})
    assert len(assets) == 1


def test_data_url_with_non_image_bytes_is_rejected_and_whitespace_in_payload_is_accepted():
    with pytest.raises(ImageError, match="Unsupported image type"):
        extract_images({"a": {"src": data_url(b"just some text" * 10)}})
    encoded = base64.b64encode(PNG).decode()
    spaced = "data:image/png;base64," + encoded[:20] + "\n " + encoded[20:]
    result, assets = extract_images({"a": {"src": spaced}})
    assert list(assets.values()) == [PNG]
    assert result["a"]["src"] in assets


def test_only_src_keys_are_decoded_and_mime_free_data_url_is_accepted():
    encoded = base64.b64encode(PNG).decode()
    clinic = {
        "a": {"src": "data:;base64," + encoded},
        "b": {"href": data_url(PNG), "note": data_url(JPG)},
    }
    out, assets = extract_images(clinic)
    assert list(assets.values()) == [PNG]
    assert out["a"]["src"] in assets
    assert out["b"] == clinic["b"]


def test_invalid_base64_data_url_is_rejected_and_bare_non_image_base64_is_left_alone():
    with pytest.raises(ImageError):
        extract_images({"logo": {"src": "data:image/png;base64,@@@@not-base64@@@@"}})
    text = base64.b64encode(b"plain text that is not an image " * 4).decode()
    out, assets = extract_images({"logo": {"src": text}})
    assert out["logo"]["src"] == text
    assert assets == {}


def test_webp_and_gif_are_decoded_and_empty_payload_is_rejected():
    webp = b"RIFF" + b"\x00\x00\x00\x00" + b"WEBP" + b"\x00" * 40
    gif = b"GIF89a" + b"\x00" * 40
    out, assets = extract_images({"a": {"src": data_url(webp, "image/webp")}, "b": {"src": data_url(gif, "image/gif")}})
    assert out["a"]["src"].endswith(".webp") and out["b"]["src"].endswith(".gif")
    assert set(assets.values()) == {webp, gif}
    with pytest.raises(ImageError):
        extract_images({"a": {"src": "data:image/png;base64,"}})


def test_non_string_src_and_short_base64_strings_are_left_untouched():
    clinic = {"a": {"src": 5}, "b": {"src": None}, "c": {"src": ["x"]}, "d": {"src": "iVBORw0KGgo="}}
    result, assets = extract_images(clinic)
    assert result == clinic
    assert assets == {}


def test_clinic_without_images_and_deeply_nested_images_are_handled():
    plain = {"brand": {"name": "Clinic"}, "services": [{"title": "Care", "tags": ["a", "b"]}]}
    out, assets = extract_images(plain)
    assert out == plain and out is not plain
    assert assets == {}
    nested = {"a": [{"b": {"c": [{"d": {"src": data_url(PNG)}}]}}]}
    out, assets = extract_images(nested)
    path = out["a"][0]["b"]["c"][0]["d"]["src"]
    assert assets == {path: PNG}


def test_asset_paths_are_stable_across_runs_and_distinct_for_different_images():
    clinic = {"a": {"src": data_url(PNG)}, "b": {"src": data_url(JPG, "image/jpeg")}}
    first, assets_first = extract_images(clinic)
    second, assets_second = extract_images(clinic)
    assert first == second
    assert assets_first == assets_second
    assert first["a"]["src"] != first["b"]["src"]
    assert first["a"]["src"].endswith(".png") and first["b"]["src"].endswith(".jpg")
    assert len(assets_first) == 2


def test_data_url_with_extra_parameters_before_base64_is_decoded():
    payload = base64.b64encode(PNG).decode()
    clinic = {"logo": {"src": f"data:image/png;name=a.png;charset=utf-8;base64,{payload}"}}
    out, assets = extract_images(clinic)
    assert list(assets.values()) == [PNG]
    assert out["logo"]["src"] in assets


def test_http_and_relative_src_values_are_left_untouched_with_no_assets():
    clinic = {"brand": {"logo": {"src": "https://example.com/logo.png"}}, "gallery": [{"src": "assets/existing.png"}, {"src": "images/a.jpg"}]}
    out, assets = extract_images(clinic)
    assert out == clinic
    assert assets == {}


@pytest.mark.parametrize("prefix", ["DATA:image/png;base64,", "data:image/png;BASE64,", "Data:Image/PNG;Base64,"])
def test_data_url_keywords_are_case_insensitive(prefix):
    raw = b"\x89PNG\r\n\x1a\n" + b"case" * 4
    result, assets = extract_images({"logo": {"src": prefix + base64.b64encode(raw).decode()}})
    assert list(assets.values()) == [raw]
    assert result["logo"]["src"] in assets


@pytest.mark.parametrize("prefix", [" ", "\n", "\t  "])
def test_data_url_with_leading_whitespace_is_decoded(prefix):
    data = b"\x89PNG\r\n\x1a\n" + b"0" * 16
    src = prefix + "data:image/png;base64," + base64.b64encode(data).decode()
    result, assets = extract_images({"logo": {"src": src}})
    assert list(assets.values()) == [data]
    assert result["logo"]["src"] in assets


@pytest.mark.parametrize(
    "src",
    [
        "data:image/png; base64,aGVsbG8=",
        "data:image/png;name=my photo.png;base64,aGVsbG8=",
        "DATA:image/png;base64",
        "  data:png;base64,aGVsbG8=",
    ],
)
def test_malformed_data_url_is_rejected(src):
    with pytest.raises(ImageError):
        extract_images({"hero": {"src": src}})


@pytest.mark.parametrize(
    "markup",
    [
        b'<svg xmlns="http://www.w3.org/2000/svg"/>',
        b'\xef\xbb\xbf<?xml version="1.0"?>\n<!-- logo -->\n<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN" "svg11.dtd">\n<svg></svg>',
        b'<!DOCTYPE svg [ <!ENTITY a "b"> ]>\n<svg></svg>',
    ],
)
def test_svg_data_urls_become_svg_assets(markup):
    src = "data:image/svg+xml;base64," + base64.b64encode(markup).decode()
    result, assets = extract_images({"brand": {"logo": {"src": src}}})
    path = result["brand"]["logo"]["src"]
    assert path.startswith("assets/") and path.endswith(".svg")
    assert assets == {path: markup}


@pytest.mark.parametrize("markup", [b"<html><svg/></html>", b"<svgx></svgx>", b"<!-- <svg> -->", b"<?xml <svg>"])
def test_non_svg_markup_is_still_rejected(markup):
    src = "data:image/svg+xml;base64," + base64.b64encode(markup).decode()
    with pytest.raises(ImageError):
        extract_images({"logo": {"src": src}})


@pytest.mark.parametrize("markup", [b"<SVG></SVG>", b"<Svg xmlns='http://www.w3.org/2000/svg'/>"])
def test_svg_root_element_is_case_sensitive_and_wrong_case_is_rejected(markup):
    src = "data:image/svg+xml;base64," + base64.b64encode(markup).decode()
    with pytest.raises(ImageError):
        extract_images({"logo": {"src": src}})


@pytest.mark.parametrize(
    "markup",
    [
        b"<svg><script>alert(1)</script></svg>",
        b'<svg onload="alert(1)"></svg>',
        b'<svg><a href="javascript:alert(1)"><rect/></a></svg>',
        b"<svg><foreignObject><div/></foreignObject></svg>",
        b"<svg><SCRIPT>x</SCRIPT></svg>",
    ],
)
def test_svg_with_active_content_is_rejected(markup):
    src = "data:image/svg+xml;base64," + base64.b64encode(markup).decode()
    with pytest.raises(ImageError):
        extract_images({"logo": {"src": src}})


def test_plain_svg_shapes_are_still_accepted():
    markup = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><path d="M0 0h10v10z" fill="#123"/></svg>'
    src = "data:image/svg+xml;base64," + base64.b64encode(markup).decode()
    _, assets = extract_images({"logo": {"src": src}})
    assert list(assets.values()) == [markup]


def test_total_exactly_at_limit_is_accepted_and_one_byte_over_is_rejected(monkeypatch):
    monkeypatch.setattr(images, "MAX_TOTAL_BYTES", len(PNG) + len(JPG))
    clinic = {"a": {"src": data_url(PNG)}, "b": {"src": data_url(JPG, "image/jpeg")}}
    out, assets = extract_images(clinic)
    assert sorted(len(v) for v in assets.values()) == sorted([len(PNG), len(JPG)])
    monkeypatch.setattr(images, "MAX_TOTAL_BYTES", len(PNG) + len(JPG) - 1)
    with pytest.raises(ImageError, match="25 MB total"):
        extract_images(clinic)


@pytest.mark.parametrize(
    "markup",
    [
        b"<svg><iframe src='x'/></svg>",
        b"<svg><object data='x'/></svg>",
        b"<svg><EMBED src='x'/></svg>",
        b'<svg><rect onclick\n= "x()"/></svg>',
        b'<svg><a href="JavaScript :alert(1)"/></svg>',
        b"<svg>< script>x</script></svg>",
    ],
)
def test_svg_with_embedding_elements_or_spaced_handlers_is_rejected(markup):
    src = "data:image/svg+xml;base64," + base64.b64encode(markup).decode()
    with pytest.raises(ImageError):
        extract_images({"logo": {"src": src}})


def test_bare_base64_image_over_the_size_limit_is_rejected_and_at_the_limit_accepted(monkeypatch):
    import base64

    monkeypatch.setattr(images, "MAX_IMAGE_BYTES", len(PNG))
    ok, assets = extract_images({"a": {"src": base64.b64encode(PNG).decode()}})
    assert list(assets.values()) == [PNG] and ok["a"]["src"] in assets
    with pytest.raises(ImageError):
        extract_images({"a": {"src": base64.b64encode(PNG + b"\x00").decode()}})


@pytest.mark.parametrize(
    "markup",
    [
        b"<svg ONLOAD=\"alert(1)\"></svg>",
        b'<svg><a xlink:href="JaVaScRiPt:alert(1)"><rect/></a></svg>',
        b"<svg><IFRAME src=x></IFRAME></svg>",
        b"\xef\xbb\xbf<svg><ForeignObject/></svg>",
    ],
)
def test_svg_rejection_ignores_letter_case_and_a_leading_byte_order_mark(markup):
    src = "data:image/svg+xml;base64," + base64.b64encode(markup).decode()
    with pytest.raises(ImageError):
        extract_images({"logo": {"src": src}})


def test_bare_base64_with_line_breaks_is_decoded_to_the_same_asset():
    encoded = base64.b64encode(JPG).decode()
    wrapped = "\r\n".join(encoded[i : i + 64] for i in range(0, len(encoded), 64))
    out, assets = extract_images({"a": {"src": wrapped}, "b": {"src": encoded}})
    assert out["a"]["src"] == out["b"]["src"]
    assert list(assets.values()) == [JPG]


def test_images_inside_lists_nested_in_lists_are_decoded():
    clinic = {"groups": [[{"src": data_url(PNG)}], [[{"src": data_url(JPG, "image/jpeg")}]]]}
    out, assets = extract_images(clinic)
    assert out["groups"][0][0]["src"].endswith(".png")
    assert out["groups"][1][0][0]["src"].endswith(".jpg")
    assert sorted(assets.values(), key=len) == sorted([PNG, JPG], key=len)
    assert len(assets) == 2


@pytest.mark.parametrize(
    "raw,mime,ext",
    [
        (b"RIFF\x24\x00\x00\x00WEBPVP8 " + b"\x00" * 40, "image/webp", "webp"),
        (b"GIF89a" + b"\x00" * 40, "image/gif", "gif"),
        (JPG, "image/png", "jpg"),
        (PNG, "application/octet-stream", "png"),
    ],
)
def test_asset_extension_follows_the_bytes_not_the_declared_mime_type(raw, mime, ext):
    out, assets = extract_images({"logo": {"src": data_url(raw, mime)}})
    assert out["logo"]["src"].endswith("." + ext)
    assert list(assets.values()) == [raw]


def test_empty_and_whitespace_only_src_values_are_left_untouched():
    clinic = {"a": {"src": ""}, "b": {"src": "   "}, "c": [{"src": "\n"}]}
    result, assets = extract_images(clinic)
    assert result == clinic
    assert assets == {}


def test_asset_paths_are_a_sixteen_character_content_hash_inside_assets_and_match_the_stored_keys():
    import hashlib
    import re

    clinic = {"a": {"src": data_url(PNG)}, "b": [{"src": data_url(JPG, "image/jpeg")}]}
    result, assets = extract_images(clinic)
    paths = [result["a"]["src"], result["b"][0]["src"]]
    for path in paths:
        assert re.fullmatch(r"assets/[0-9a-f]{16}\.(png|jpg)", path)
    assert set(paths) == set(assets)
    for path, data in assets.items():
        assert hashlib.sha256(data).hexdigest().startswith(path[len("assets/"):].split(".")[0])


def test_failed_extraction_raises_without_mutating_the_input():
    clinic = {
        "brand": {"logo": {"src": data_url(PNG)}},
        "gallery": [{"src": data_url(JPG, "image/jpeg")}, {"src": "data:image/png;base64,@@@@"}],
    }
    snapshot = copy.deepcopy(clinic)
    with pytest.raises(ImageError):
        extract_images(clinic)
    assert clinic == snapshot


def test_images_nested_under_a_non_string_src_value_are_still_decoded():
    clinic = {"hero": {"src": {"src": data_url(PNG)}}}
    result, assets = extract_images(clinic)
    path = result["hero"]["src"]["src"]
    assert path.startswith("assets/") and path.endswith(".png")
    assert assets == {path: PNG}


def test_svg_with_inline_style_and_gradients_is_accepted_and_keeps_its_bytes():
    markup = b'<svg xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="g"/></defs><rect style="fill:url(#g)" width="4" height="4"/></svg>'
    src = "data:image/svg+xml;base64," + base64.b64encode(markup).decode()
    result, assets = extract_images({"logo": {"src": src}})
    (path, stored), = assets.items()
    assert path.endswith(".svg") and stored == markup
    assert result["logo"]["src"] == path


@pytest.mark.parametrize("raw", [b"RIFF\x24\x00\x00\x00WAVEfmt " + b"\x00" * 40, b"RIFF\x24\x00\x00\x00AVI LIST" + b"\x00" * 40])
def test_riff_containers_that_are_not_webp_are_rejected(raw):
    with pytest.raises(ImageError):
        extract_images({"logo": {"src": data_url(raw, "image/webp")}})


def test_url_safe_base64_and_missing_padding_in_data_urls_are_rejected_and_input_is_unchanged():
    raw = PNG + b"\xfb\xff\xfe"
    encoded = base64.b64encode(raw).decode()
    assert "+" in encoded or "/" in encoded
    url_safe = encoded.replace("+", "-").replace("/", "_")
    unpadded = base64.b64encode(PNG + b"\x01").decode().rstrip("=")
    assert len(unpadded) % 4 != 0
    for payload in (url_safe, unpadded):
        clinic = {"hero": {"src": f"data:image/png;base64,{payload}"}}
        snapshot = copy.deepcopy(clinic)
        with pytest.raises(ImageError):
            extract_images(clinic)
        assert clinic == snapshot


def test_a_root_level_list_of_image_nodes_is_decoded_without_touching_the_input():
    clinic = [{"src": data_url(PNG)}, {"src": data_url(JPG, "image/jpeg")}, {"src": "assets/x.png"}]
    before = copy.deepcopy(clinic)
    out, assets = extract_images(clinic)
    assert clinic == before
    assert out[0]["src"].endswith(".png") and out[1]["src"].endswith(".jpg")
    assert out[2]["src"] == "assets/x.png"
    assert sorted(assets.values(), key=len) == sorted([PNG, JPG], key=len)
    assert set(assets) == {out[0]["src"], out[1]["src"]}


def test_extracting_already_extracted_output_changes_nothing_and_returns_no_assets():
    clinic = {"brand": {"logo": {"src": data_url(PNG)}}, "photos": [{"src": data_url(JPG, "image/jpeg")}]}
    first, assets = extract_images(clinic)
    second, again = extract_images(first)
    assert assets and second == first
    assert again == {}


def test_svg_with_byte_order_mark_prolog_and_comment_is_accepted_as_svg():
    svg = b'\xef\xbb\xbf<?xml version="1.0"?>\n<!-- logo -->\n<svg xmlns="http://www.w3.org/2000/svg" width="4" height="4"></svg>'
    out, assets = extract_images({"logo": {"src": data_url(svg, "image/svg+xml")}})
    assert out["logo"]["src"].endswith(".svg")
    assert list(assets.values()) == [svg]


def test_oversized_non_image_bytes_report_the_size_limit_before_the_type_check(monkeypatch):
    monkeypatch.setattr(images, "MAX_IMAGE_BYTES", 50)
    clinic = {"brand": {"logo": {"src": data_url(b"plain text " * 10, "text/plain")}}}
    with pytest.raises(ImageError, match="5 MB limit"):
        extract_images(clinic)


@pytest.mark.parametrize(
    "raw,mime",
    [
        (b"BM" + b"\x00" * 80, "image/bmp"),
        (b"II*\x00" + b"\x00" * 80, "image/tiff"),
        (b"\x00\x00\x01\x00" + b"\x00" * 80, "image/x-icon"),
        (b"%PDF-1.4\n" + b"\x00" * 80, "image/png"),
    ],
)
def test_bmp_tiff_icon_and_pdf_bytes_are_rejected_whatever_the_declared_type(raw, mime):
    clinic = {"logo": {"src": data_url(raw, mime)}}
    before = copy.deepcopy(clinic)
    with pytest.raises(ImageError):
        extract_images(clinic)
    assert clinic == before


@pytest.mark.parametrize(
    "markup",
    [
        b"<svg xmlns='http://www.w3.org/2000/svg' xmlns:xlink='http://www.w3.org/1999/xlink'><a xlink:href='javascript:alert(1)'><rect/></a></svg>",
        b"<svg xmlns='http://www.w3.org/2000/svg'><a href='JaVaScRiPt :alert(1)'><rect/></a></svg>",
    ],
)
def test_svg_links_with_javascript_urls_are_rejected_and_input_is_unchanged(markup):
    clinic = {"logo": {"src": data_url(markup, "image/svg+xml")}}
    before = copy.deepcopy(clinic)
    with pytest.raises(ImageError):
        extract_images(clinic)
    assert clinic == before
