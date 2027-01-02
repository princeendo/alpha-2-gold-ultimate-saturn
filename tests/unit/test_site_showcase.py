"""Synthetic checks for the GitHub Pages showcase in ``site/``."""

from __future__ import annotations

import json
import re
import struct
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SITE_DIR = ROOT / "site"
MEDIA_DIR = SITE_DIR / "media"
EXPECTED_FEATURES = ("dramatic", "cammy", "music", "gallery", "linn")


class _ShowcaseParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tabs: dict[str, dict[str, str]] = {}
        self.panels: dict[str, dict[str, str]] = {}
        self.local_refs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k: (v or "") for k, v in attrs}
        if attr_map.get("role") == "tab" and "data-feature-tab" in attr_map:
            self.tabs[attr_map["data-feature-tab"]] = attr_map
        if attr_map.get("role") == "tabpanel" and "data-feature-panel" in attr_map:
            self.panels[attr_map["data-feature-panel"]] = attr_map
        for key in ("src", "poster", "data-lightbox-src", "href"):
            val = attr_map.get(key, "")
            if not val or val.startswith(("#", "http://", "https://", "data:")):
                continue
            self.local_refs.append(val.split("?", 1)[0].split("#", 1)[0])


def _png_size(path: Path) -> tuple[int, int]:
    raw = path.read_bytes()
    assert raw[:8] == b"\x89PNG\r\n\x1a\n", f"{path} is not a PNG"
    length, ctype = struct.unpack(">I4s", raw[8:16])
    assert length == 13 and ctype == b"IHDR"
    width, height = struct.unpack(">II", raw[16:24])
    return int(width), int(height)


def test_feature_deck_tabs_and_panels_wired() -> None:
    parser = _ShowcaseParser()
    parser.feed((SITE_DIR / "index.html").read_text(encoding="utf-8"))

    assert set(parser.tabs) == set(EXPECTED_FEATURES)
    assert set(parser.panels) == set(EXPECTED_FEATURES)

    selected = [
        name
        for name, attrs in parser.tabs.items()
        if attrs.get("aria-selected") == "true"
    ]
    assert selected == ["dramatic"]

    for name in EXPECTED_FEATURES:
        tab = parser.tabs[name]
        panel = parser.panels[name]
        assert tab.get("aria-controls") == panel.get("id")
        assert panel.get("aria-labelledby") == tab.get("id")
        if name == "dramatic":
            assert "hidden" not in panel
        else:
            assert "hidden" in panel


def test_site_local_asset_references_exist() -> None:
    parser = _ShowcaseParser()
    parser.feed((SITE_DIR / "index.html").read_text(encoding="utf-8"))

    refs = set(parser.local_refs)

    js_text = (SITE_DIR / "app.js").read_text(encoding="utf-8")
    for match in re.findall(r'"(media/[^"]+)"', js_text):
        refs.add(match.split("?", 1)[0])

    manifest: dict[str, list[dict[str, Any]]] = json.loads(
        (MEDIA_DIR / "models" / "palettes.json").read_text(encoding="utf-8")
    )
    for group in ("regular", "classic"):
        for item in manifest[group]:
            refs.add(str(item["image"]))

    assert refs
    for rel in sorted(refs):
        target = SITE_DIR / rel
        assert target.is_file(), f"Missing site asset: {rel}"
        assert target.stat().st_size > 0, f"Empty site asset: {rel}"


def test_no_gallery_disc_images_tracked() -> None:
    forbidden = [
        p
        for p in MEDIA_DIR.rglob("*")
        if p.is_file() and re.match(r"(?i)^ss\d+\.", p.name)
    ]
    assert forbidden == []


def test_ultimate_branding_image_dimensions() -> None:
    assert _png_size(MEDIA_DIR / "art" / "logo-sfa2g.png") == (620, 424)
    assert _png_size(MEDIA_DIR / "shots" / "loading-ultimate.png") == (352, 240)
