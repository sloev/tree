#!/usr/bin/env python3
"""Render record Markdown to safe HTML for the public site.

One renderer for every Markdown field the site shows (person notes, research
claims and notes, place, source and media bodies, captions). Raw HTML in the
source is escaped, not passed through. Relative links to other records
(``../claims/x.md``) become the site's own routes, and relative image paths
(``../../images/x.jpg``) become ``media/x.jpg``; those images are collected so
the build can copy them into ``docs/media``.
"""
from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import quote

import markdown
from markdown.extensions import Extension
from markdown.treeprocessors import Treeprocessor

ROOT = Path(__file__).resolve().parents[1]

# folder name in content/ -> (query parameter, hash of the view)
ROUTES = {
    "people": ("person", ""),
    "claims": ("claim", "#forskning"),
    "places": ("place", "#kort"),
    "sources": ("source", "#kilder"),
    "media": ("media", "#kilder"),
}
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".tif", ".tiff"}
SAFE_SCHEMES = ("http://", "https://", "mailto:", "?", "#")


class _Rewriter(Treeprocessor):
    def __init__(self, md, renderer):
        super().__init__(md)
        self.renderer = renderer

    def run(self, root):
        for el in root.iter():
            if el.tag == "a":
                href = self.renderer.rewrite(el.get("href", ""), image=False)
                if href is None:
                    el.attrib.pop("href", None)
                    continue
                el.set("href", href)
                if href.startswith(("http://", "https://")):
                    el.set("target", "_blank")
                    el.set("rel", "noopener")
            elif el.tag == "img":
                src = self.renderer.rewrite(el.get("src", ""), image=True)
                if src is None:
                    el.attrib.pop("src", None)
                else:
                    el.set("src", src)
                el.set("loading", "lazy")
            elif el.tag == "table":
                el.set("class", "md-table")


class _SiteExtension(Extension):
    def __init__(self, renderer):
        super().__init__()
        self.renderer = renderer

    def extendMarkdown(self, md):
        # Never pass raw HTML from records through to the page.
        md.preprocessors.deregister("html_block")
        md.inlinePatterns.deregister("html")
        md.treeprocessors.register(_Rewriter(md, self.renderer), "site_links", 0)


class MarkdownRenderer:
    def __init__(self, record_ids: dict[str, dict[str, str]]):
        """record_ids maps a content folder to {file stem: record id}."""
        self.record_ids = record_ids
        self.images: set[Path] = set()
        self._md = markdown.Markdown(
            extensions=["tables", "sane_lists", "fenced_code", _SiteExtension(self)],
            output_format="html",
        )

    def rewrite(self, url: str, image: bool) -> str | None:
        url = (url or "").strip()
        if not url:
            return None
        low = url.lower()
        if low.startswith(SAFE_SCHEMES):
            return url
        if re.match(r"^[a-z][a-z0-9+.-]*:", low):
            return None  # javascript:, data: and other schemes
        path, _, frag = url.partition("#")
        name = Path(path).name
        suffix = Path(name).suffix.lower()
        if suffix in IMAGE_SUFFIXES:
            candidate = ROOT / "images" / name
            if candidate.is_file():
                self.images.add(candidate)
                return "media/" + quote(name)
            return None
        parts = [p for p in Path(path).parts if p not in ("..", ".")]
        if suffix == ".md" and len(parts) >= 2 and parts[-2] in ROUTES:
            folder = parts[-2]
            stem = Path(name).stem
            rid = self.record_ids.get(folder, {}).get(stem, stem)
            query, view = ROUTES[folder]
            return "?" + query + "=" + quote(rid) + view
        return None  # an unresolvable repository path: keep the text, drop the link

    def block(self, text) -> str:
        text = str(text or "").strip()
        if not text:
            return ""
        self._md.reset()
        return self._md.convert(text)

    def inline(self, text) -> str:
        html = self.block(text)
        if html.startswith("<p>") and html.endswith("</p>") and html.count("<p>") == 1:
            html = html[3:-4]
        return html
