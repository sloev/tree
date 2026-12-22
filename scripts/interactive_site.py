#!/usr/bin/env python3
"""Compile every Markdown record into the sole shared interactive site and route data.

The HTML/CSS/interaction template is intentionally kept separate from the data compiler.
No tree.json or other editable JSON source is read or written.
"""
from __future__ import annotations

import hashlib
import html
import urllib.parse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
import shutil

from compile_content import read_records, private as is_private
from compile_stories import compile_stories
from markdown_render import MarkdownRenderer

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "site" / "template.html"
DOCS = ROOT / "docs"
SITE_URL = "https://sloev.github.io/tree/"  # absolute addresses for link previews


def records(folder: str, schema: str):
    return read_records(folder, schema)


def site_slug(value: str) -> str:
    value = str(value).lower().replace("æ", "ae").replace("ø", "oe").replace("å", "aa")
    return re.sub(r"[^a-z0-9]+", "-", value).strip("-") or "item"


def plain(value, limit=200) -> str:
    """One line of plain text from Markdown or HTML, for link previews."""
    text = re.sub(r"<[^>]+>", " ", str(value or ""))
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", html.unescape(text))
    text = re.sub(r"\s+", " ", re.sub(r"[*`#|]+", "", text)).strip()
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0].rstrip(" ,;:–-") + "…"


def assign_news_ids(items):
    """Give every bulletin an address that survives re-described titles and rebuilds."""
    used = set()
    for item in reversed(items):  # stored newest first; count duplicates from the oldest
        seed = str(item.get("commit") or "") or hashlib.sha1(
            json.dumps([item.get("created_at"), item.get("paths")], default=str).encode("utf-8")).hexdigest()
        base = site_slug(f"{item.get('date') or 'nyhed'}-{seed[:8]}")
        news_id, n = base, 2
        while news_id in used:
            news_id, n = f"{base}-{n}", n + 1
        used.add(news_id)
        item["news_id"] = news_id


def news_top(news_id, title, time_html):
    """Date row with the share button; title is already escaped."""
    attr = title.replace('"', "&quot;")
    return (f'<div class="bulletin-top">{time_html}<button type="button" class="share-btn" data-share="news/{news_id}.html" '
            f'data-share-title="{attr}" aria-label="Del link: {attr}">Del link</button></div>')


def news_heading(news_id, title):
    return f'<h3><a class="title-link" href="news/{news_id}.html" data-news="{news_id}">{title}</a></h3>'


def js(value) -> str:
    # Prevent content values from terminating an inline script element.
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), default=str).replace("</", "<\\/")


def section(body: str, heading: str) -> str:
    match = re.search(
        r"^##\s+" + re.escape(heading) + r"\s*\n(.*?)(?=^##\s|\Z)",
        body, re.I | re.M | re.S,
    )
    return match.group(1).strip() if match else ""


def build():
    if not TEMPLATE.is_file():
        raise SystemExit("Missing site/template.html; refusing to replace the front page")

    people_records = records("people", "person/v1")
    claims_records = records("claims", "claim/v1")
    media_records = records("media", "media/v1")
    place_records = records("places", "place/v1")
    source_records = records("sources", "source/v1")
    # One Markdown renderer for every record text the site displays.
    md = MarkdownRenderer({
        folder: {path.stem: str(meta["id"]) for meta, _body, path in recs}
        for folder, recs in (("people", people_records), ("claims", claims_records),
                             ("places", place_records), ("sources", source_records),
                             ("media", media_records))
    })
    # The site configuration is a single Markdown record at content/site-config.md.
    import yaml
    cfg_path = ROOT / "content" / "site-config.md"
    cfg_match = re.match(r"\A---\s*\n(.*?)\n---\s*\n?(.*)\Z", cfg_path.read_text(encoding="utf-8"), re.S)
    if not cfg_match:
        raise SystemExit("content/site-config.md has no YAML front matter")
    config = yaml.safe_load(cfg_match.group(1)) or {}
    vault_path = ROOT / "content" / "private-vault.md"
    vault_match = re.match(r"\A---\s*\n(.*?)\n---\s*\n?(.*)\Z", vault_path.read_text(encoding="utf-8"), re.S)
    if not vault_match:
        raise SystemExit("content/private-vault.md has no YAML front matter")
    vault = yaml.safe_load(vault_match.group(1)) or {}
    if vault.get("schema") != "private-vault/v1" or not isinstance(vault.get("blob"), dict):
        raise SystemExit("Private vault Markdown record is invalid")
    enrichment_path = ROOT / "content" / "person-enrichment.md"
    enrichment_match = re.match(r"\A---\s*\n(.*?)\n---\s*\n?(.*)\Z", enrichment_path.read_text(encoding="utf-8"), re.S)
    if not enrichment_match:
        raise SystemExit("content/person-enrichment.md has no YAML front matter")
    enrichment = yaml.safe_load(enrichment_match.group(1)) or {}
    if enrichment.get("schema") != "person-enrichment/v1" or not isinstance(enrichment.get("people"), dict):
        raise SystemExit("Person enrichment Markdown record is invalid")
    research_path = ROOT / "content" / "research-enrichment.md"
    research_match = re.match(r"\A---\s*\n(.*?)\n---\s*\n?(.*)\Z", research_path.read_text(encoding="utf-8"), re.S)
    if not research_match:
        raise SystemExit("content/research-enrichment.md has no YAML front matter")
    research_extra = yaml.safe_load(research_match.group(1)) or {}
    if research_extra.get("schema") != "research-enrichment/v1" or not isinstance(research_extra.get("claims"), dict):
        raise SystemExit("Research enrichment Markdown record is invalid")
    activity_path = ROOT / "content" / "activity.md"
    activity_match = re.match(r"\A---\s*\n(.*?)\n---\s*\n?(.*)\Z", activity_path.read_text(encoding="utf-8"), re.S)
    if not activity_match:
        raise SystemExit("content/activity.md has no YAML front matter")
    activity = yaml.safe_load(activity_match.group(1)) or {}
    if activity.get("schema") != "activity/v1":
        raise SystemExit("Activity Markdown record is invalid")

    migration_path = ROOT / "content" / "migrations" / "migration-events.md"
    migration_match = re.match(r"\A---\s*\n(.*?)\n---\s*\n?(.*)\Z", migration_path.read_text(encoding="utf-8"), re.S)
    if not migration_match:
        raise SystemExit("content/migrations/migration-events.md has no YAML front matter")
    migration_data = yaml.safe_load(migration_match.group(1)) or {}
    if migration_data.get("schema") != "migration-events/v1":
        raise SystemExit("Migration event Markdown record has an invalid schema")
    if not isinstance(migration_data.get("events"), list) or not isinstance(migration_data.get("local_notes"), list):
        raise SystemExit("Migration event record must contain events and local_notes lists")

    map_records = records("maps", "map/v1")
    if len(map_records) != 1:
        raise SystemExit("Expected exactly one content/maps map/v1 record")
    map_meta = map_records[0][0]
    map_data = {k: map_meta[k] for k in ("W", "H", "bbox", "dk", "se", "de") if k in map_meta}
    world_land_path = ROOT / "content" / "maps" / "world-land.geojson"
    world_geo = json.loads(world_land_path.read_text(encoding="utf-8"))
    map_data["world_land"] = [feature["geometry"] for feature in world_geo.get("features", []) if feature.get("geometry") and feature["geometry"].get("type") in ("Polygon", "MultiPolygon")]
    if not all(k in map_data for k in ("W", "H", "bbox", "dk", "se", "de")):
        raise SystemExit("Map Markdown record is missing required geometry fields")

    people = []
    for meta, body, _path in people_records:
        hidden = is_private(meta)
        person = dict(meta)
        extra = enrichment["people"].get(str(meta["id"]), {})
        person.update({
            "name": "Privat person" if hidden else str(meta.get("name") or meta["id"]),
            "private": hidden,
            "share": None if hidden else "people/" + site_slug(meta["id"]) + ".html",
            "born": None if hidden else meta.get("born"),
            "bplace": None if hidden else meta.get("bplace"),
            "died": None if hidden else meta.get("died"),
            "dplace": None if hidden else meta.get("dplace"),
            "living": bool(meta.get("living")),
            "occ": [] if hidden else (meta.get("occ") or []),
            "src": [] if hidden else (meta.get("src") if "src" in meta else extra.get("src") or []),
            "res": [] if hidden else (meta.get("res") if "res" in meta else extra.get("res") or []),
            "note": "" if hidden else (meta.get("note") or body or None),
            "note_html": "" if hidden else md.block(meta.get("note") or body),
            "rel": None if hidden else (meta.get("rel") if "rel" in meta else extra.get("rel")),
            "sibof": None if hidden else (meta.get("sibof") if "sibof" in meta else extra.get("sibof")),
            "step": None if hidden else (meta.get("step") if "step" in meta else extra.get("step")),
            "spouse": None if hidden else meta.get("spouse"),
            "relationship_claims": None if hidden else (meta.get("relationship_claims") if "relationship_claims" in meta else extra.get("relationship_claims")),
            "father": meta.get("father"),
            "mother": meta.get("mother"),
            "sex": meta.get("sex") or "U",
            "line": meta.get("line") or "maternal",
            "conf": meta.get("conf") or "told",
        })
        people.append(person)

    places = {}
    place_urls = {}
    place_details = []
    for meta, place_body, _path in place_records:
        name = str(meta.get("name") or meta["id"])
        coords = meta.get("data")
        if isinstance(coords, list) and len(coords) >= 3:
            places[name] = coords
            place_slug = site_slug(meta["id"])
            place_urls[name] = "?place=" + str(meta["id"]) + "#kort"
        place_details.append({"id": str(meta["id"]), "name": name, "share": "places/" + site_slug(meta["id"]) + ".html", "data": coords, "body_html": md.block(place_body), "meta": meta})

    photos = []
    imgs = []
    for meta, media_body, _path in media_records:
        file = str(meta.get("file") or "")
        if not file:
            continue
        source = (ROOT / file).resolve()
        if ROOT.resolve() not in source.parents or not source.is_file():
            continue
        photos.append({
            "id": str(meta.get("id") or Path(file).stem),
            "file": file,
            "title": meta.get("title") or Path(file).stem,
            "caption": meta.get("caption") or "",
            "caption_html": md.inline(meta.get("caption")),
            "credit": meta.get("credit") or "",
            "link": meta.get("link") or file,
            "person_ids": [str(x) for x in (meta.get("person_ids") or [])],
            "claim_ids": [str(x) for x in (meta.get("claim_ids") or [])],
            "source_ids": [str(x) for x in (meta.get("source_ids") or [])],
            "evidence_role": meta.get("evidence_role") or "unverified",
            "original_url": meta.get("original_url"),
            "accessed": meta.get("accessed"),
            "rights": meta.get("rights"),
            "body_html": md.block(media_body),
            "meta": meta,
        })

    claims = []
    for meta, body, _path in claims_records:
        extra = research_extra["claims"].get(str(meta["id"]), {})
        claims.append({
            "id": str(meta["id"]),
            "share": "research/" + site_slug(meta["id"]) + ".html",
            "branch": meta.get("branch") or "",
            "title": meta.get("title") or str(meta["id"]),
            "status": meta.get("status") or "needs",
            "body_html": md.block(body),
            "claim": section(body, "Claim"),
            "claim_html": md.block(section(body, "Claim")),
            "evidence_html": md.block(section(body, "Evidence")),
            "missing_html": md.block(section(body, "Missing")),
            "next_html": md.block(section(body, "Next")),
            "evidence": section(body, "Evidence"),
            "missing": section(body, "Missing"),
            "next": section(body, "Next"),
            "sources": meta.get("sources") if "sources" in meta else extra.get("sources") or [],
            "person_ids": meta.get("person_ids") if "person_ids" in meta else extra.get("person_ids") or [],
            "research_notes": [
                dict(n, text_html=md.block(n.get("text"))) if isinstance(n, dict) else n
                for n in (meta.get("research_notes") if "research_notes" in meta else extra.get("research_notes") or [])
            ],
            "dossier": meta.get("dossier") or extra.get("dossier"),
        })

    # Migration events are deliberately separate from the single map-geometry record.
    # Validate all references so no orphaned or private person can leak onto the public map.
    public_people = {str(meta["id"]): meta for meta, _body, _path in people_records if not is_private(meta)}
    claim_index = {str(item["id"]): item for item in claims}
    source_index = {str(meta["id"]): meta for meta, _body, _path in source_records}
    migration_events = []
    allowed_event_types = {
        "contract_destination",
        "contract_destination_transcription",
        "emigration_destination_secondary",
        "settlement_identification_hypothesis",
        "archive_search_target",
    }
    allowed_layers = {"documentary-lead", "hypothesis", "research-target"}
    for event in migration_data["events"]:
        if not isinstance(event, dict) or not event.get("id") or event.get("event_type") not in allowed_event_types:
            raise SystemExit("Invalid migration event: every event needs an id and supported event_type")
        person_id = str(event.get("person_id") or "")
        claim_id = str(event.get("claim_id") or "")
        if person_id not in public_people:
            raise SystemExit(f"Migration event {event['id']} references a missing/private person: {person_id}")
        if claim_id not in claim_index:
            raise SystemExit(f"Migration event {event['id']} references a missing claim: {claim_id}")
        if event.get("layer") not in allowed_layers:
            raise SystemExit(f"Migration event {event['id']} has an invalid map layer")
        try:
            lat, lon = float(event["latitude"]), float(event["longitude"])
        except (KeyError, TypeError, ValueError):
            raise SystemExit(f"Migration event {event['id']} needs numeric latitude and longitude")
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise SystemExit(f"Migration event {event['id']} has coordinates outside valid ranges")
        event = dict(event)
        source_ids = [str(value) for value in (event.get("source_ids") or [])]
        missing_sources = [value for value in source_ids if value not in source_index]
        if missing_sources:
            raise SystemExit(f"Migration event {event['id']} references missing source records: {', '.join(missing_sources)}")
        event["source_ids"] = source_ids
        event["source_titles"] = [
            str(source_index[value].get("label") or source_index[value].get("title") or value)
            for value in source_ids
        ]
        event["person_name"] = str(public_people[person_id].get("name") or person_id)
        event["claim_title"] = str(claim_index[claim_id].get("title") or claim_id)
        migration_events.append(event)
    migration_notes = []
    for note in migration_data["local_notes"]:
        if not isinstance(note, dict) or not note.get("id") or str(note.get("claim_id") or "") not in claim_index:
            raise SystemExit("Invalid local migration note or missing claim reference")
        migration_notes.append(dict(note))

    if config.get("photo_order"):
        order = {str(name): index for index, name in enumerate(config["photo_order"])}
        photos.sort(key=lambda item: (order.get(item["file"], len(order)), item["file"]))

    # Keep image paths in exactly the same order as DATA.photos. The person
    # drawer resolves a photo object to its array index, then reads IMGS[index].
    # Building IMGS before the custom photo sort silently paired captions with
    # different image files (including the Sofus gravestone under Evald).
    imgs = ["media/" + Path(item["file"]).name for item in photos]

    source_details = [{"id": str(meta["id"]), "share": "sources/" + site_slug(meta["id"]) + ".html", "title": str(meta.get("label") or meta.get("title") or meta["id"]), "meta": meta, "body_html": md.block(body)} for meta, body, _path in source_records]
    media_details = [{"id": str(meta["id"]), "share": "media/" + site_slug(meta["id"]) + ".html", "title": str(meta.get("title") or meta["id"]), "meta": meta, "body_html": md.block(body)} for meta, body, _path in media_records]
    data = {
        "people": people,
        "place_details": place_details,
        "source_details": source_details,
        "media_details": media_details,
        "places": places,
        "place_urls": place_urls,
        "lines": config.get("lines") or {},
        "cats": config.get("cats") or [],
        "photos": photos,
        "links": config.get("links") or [],
        "sources": config.get("sources") or [],
        "private_blob": vault["blob"],
        "migrations": {"events": migration_events, "local_notes": migration_notes},
    }
    research = {"claims": claims}

    bulletins = [x for x in activity.get("bulletins") or [] if isinstance(x, dict)]
    assign_news_ids(bulletins)
    news_records = []  # (meta, body, path) like the other records, for the share pages
    def bulletin_timestamp(item):
        value = item.get("created_at") or item.get("date") or ""
        try:
            parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            return parsed.timestamp()
        except (TypeError, ValueError, OverflowError):
            return 0

    def bulletin_inline(text):
        """Escape, then allow **bold**, *italic*, [text](https://…) and bare https links."""
        out = html.escape(text, quote=False)
        out = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
                     lambda m: '<a href="' + html.escape(m.group(2), quote=True) + '" target="_blank" rel="noopener">' + m.group(1) + '</a>', out)
        out = re.sub(r'(?<!["=>])(https://[^\s<)]+[^\s<).,;])',
                     lambda m: '<a href="' + m.group(1) + '" target="_blank" rel="noopener">' + m.group(1) + '</a>', out)
        out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
        out = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", out)
        return out

    def bulletin_body(text):
        parts = []
        for para in re.split(r"\n\s*\n", str(text or "").strip()):
            lines = [l for l in para.splitlines() if l.strip()]
            if not lines:
                continue
            bullets = [l for l in lines if l.startswith("• ")]
            head = [l for l in lines if not l.startswith("• ")]
            if head:
                parts.append("<p>" + bulletin_inline(" ".join(head)) + "</p>")
            if bullets:
                parts.append('<ul class="bulletin-points">' + "".join("<li>" + bulletin_inline(b[2:]) + "</li>" for b in bullets) + "</ul>")
        return "".join(parts)

    # The page routes on the query parameter alone (see initialClaim/initialSource in the template).
    link_routes = {"person": "?person={}", "claim": "?claim={}", "source": "?source={}",
                   "place": "?place={}", "media": "?media={}"}
    link_names = {"person": "Person", "claim": "Forskningsspor", "source": "Kilde", "place": "Sted", "external": "Original"}

    def chip_label(text):
        # Keep "(1854–1932)" together when a long name wraps.
        return re.sub(r"(\([^()]{1,24}\))$", r'<span class="nowrap">\1</span>', html.escape(str(text or "")))

    bulletin_html = ""
    for item in sorted(bulletins, key=bulletin_timestamp, reverse=True):
        date = html.escape(str(item.get("date") or ""))
        label = html.escape(str(item.get("date_label") or date))
        kind = html.escape(str(item.get("label") or "Opdatering"))
        title = html.escape(str(item.get("title") or "Opdatering om slægtsforskningen"))
        created_at = html.escape(str(item.get("created_at") or date))
        images = ""
        for img in item.get("images") or []:
            src = str(img.get("src") or "")
            if not re.fullmatch(r"media/[\w.\-]+", src):
                continue
            alt = html.escape(str(img.get("alt") or ""), quote=True)
            href = html.escape("?media=" + urllib.parse.quote(str(img.get("id") or ""), safe=""), quote=True)
            images += f'<a class="bulletin-thumb" href="{href}" title="{alt}"><img src="{html.escape(src, quote=True)}" alt="{alt}" loading="lazy"></a>'
        chips = ""
        for link in item.get("links") or []:
            kind_key = str(link.get("type") or "")
            if kind_key == "external":
                href_raw = str(link.get("href") or "")
                if not href_raw.startswith("https://"):
                    continue
                extra = ' target="_blank" rel="noopener"'
            elif kind_key in link_routes:
                href_raw = link_routes[kind_key].format(urllib.parse.quote(str(link.get("id") or ""), safe=""))
                extra = ""
            else:
                continue
            chips += (f'<a class="bulletin-link bl-{kind_key}" href="{html.escape(href_raw, quote=True)}"{extra}>'
                      f'<span class="kind">{link_names[kind_key]}</span> {chip_label(link.get("label"))}</a>')
        if item.get("more"):
            chips += f'<span class="bulletin-link muted">+ {int(item["more"])} flere</span>'
        news_id = item["news_id"]
        body_html = bulletin_body(item.get("body"))
        news_records.append(({"id": news_id, "title": item.get("title") or "Opdatering om slægtsforskningen",
                              "text": body_html, "image": next((str(i.get("src")) for i in item.get("images") or []), "")}, "", Path(news_id)))
        time_html = f'<time datetime="{date}">{label}</time>'
        bulletin_html += (
            f'<article class="bulletin-item auto-bulletin" data-news-id="{news_id}" data-created-at="{created_at}">'
            f'{news_top(news_id, title, time_html)}<span class="conf probable">{kind}</span>'
            f'{news_heading(news_id, title)}{body_html}'
            + (f'<div class="bulletin-thumbs">{images}</div>' if images else "")
            + (f'<div class="bulletin-links">{chips}</div>' if chips else "")
            + '</article>'
        )

    # Homepage statistics are computed from Markdown source records, never snapshots.
    def confirmed_date(value):
        match = re.fullmatch(r"(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?", str(value or ""))
        if not match:
            return None
        try:
            return datetime(int(match.group(1)), int(match.group(2) or 1), int(match.group(3) or 1))
        except ValueError:
            return None

    def display_date(value):
        parsed = confirmed_date(value)
        if not parsed:
            return str(value or "")
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(value)):
            return parsed.strftime("%d.%m.%Y")
        if re.fullmatch(r"\d{4}-\d{2}", str(value)):
            return parsed.strftime("%m.%Y")
        return parsed.strftime("%Y")

    oldest = {"born": None, "died": None}
    for meta, _body, _path in people_records:
        if meta.get("conf") != "record" or is_private(meta):
            continue
        for field in ("born", "died"):
            parsed = confirmed_date(meta.get(field))
            if parsed and (oldest[field] is None or parsed < oldest[field][0]):
                oldest[field] = (parsed, meta)

    current_counts = {
        "people": len(people_records),
        "claims": len(claims_records),
        "sources": len(source_records),
        "places": len(place_records),
        "media": len(media_records),
    }
    snapshot = activity.get("stats_snapshot") or {
        "date": "2026-11-18", "people": 494, "claims": 78,
        "sources": 19, "places": 54, "media": 11,
    }
    count_labels = [("people", "personer"), ("claims", "forskningsspor"), ("sources", "kilder"), ("places", "steder")]
    growth = []
    for key, label in count_labels:
        previous = snapshot.get(key)
        if isinstance(previous, int):
            delta = current_counts[key] - previous
            growth.append(f"{delta:+d} {label}")
    snapshot_date = str(snapshot.get("date") or "sidste opgørelse")
    try:
        snapshot_date = datetime.strptime(snapshot_date[:10], "%Y-%m-%d").strftime("%d.%m.%Y")
    except ValueError:
        pass
    open_claims = sum(1 for meta, _body, _path in claims_records if meta.get("status") in ("needs", "hypothesis", "conflict"))
    stat_items = [
        ("Personer", current_counts["people"], "i stamtræet"),
        ("Forskningsspor", current_counts["claims"], "samlede poster"),
        ("Åbne spor", open_claims, "kræver mere arbejde"),
        ("Kilder", current_counts["sources"], "registrerede kildeposter"),
        ("Steder", current_counts["places"], "stedsposter"),
        ("Billedposter", current_counts["media"], "knyttet til slægten"),
    ]
    stats_html = '<div class="home-stats-grid">' + "".join(
        f'<div class="home-stat"><span class="home-stat-value">{value:,}</span><span class="home-stat-label">{html.escape(label)}</span><span class="home-stat-note">{html.escape(note)}</span></div>'
        for label, value, note in stat_items
    ) + '</div>'
    oldest_html = []
    for field, label in (("born", "Ældste dokumenterede fødsel"), ("died", "Ældste dokumenterede dødsfald")):
        item = oldest[field]
        if item:
            _parsed, meta = item
            name = str(meta.get("name") or meta.get("id"))
            link = "people/" + site_slug(meta["id"]) + ".html"
            oldest_html.append(f'<div class="home-oldest-item"><span>{html.escape(label)}</span><a href="{html.escape(link, quote=True)}">{html.escape(name)}</a><b>{html.escape(display_date(meta.get(field)))}</b></div>')
    growth_text = " · ".join(growth) if growth else "ingen sammenlignelige tal"
    stats_html += '<div class="home-stats-bottom">' + "".join(oldest_html) + f'<p class="home-growth">Ændring siden {html.escape(snapshot_date)}: {html.escape(growth_text)}</p></div>'

    # Stories: HTML fragments from content/stories/*.md → __STORIES__ 4-tuples.
    people_by_id = {str(p["id"]): p for p in people}
    stories_json = compile_stories(ROOT / "content" / "stories", people_by_id)

    template = TEMPLATE.read_text(encoding="utf-8")

    # The hand-written bulletins in the template get addresses in the same way.
    def static_bulletin(match):
        time_html, day, kind, title, text = match.groups()
        news_id = day + "-" + site_slug(html.unescape(title))[:60].strip("-")
        news_records.append(({"id": news_id, "title": html.unescape(title), "text": text, "image": ""}, "", Path(news_id)))
        return (f'<article class="bulletin-item" data-news-id="{news_id}">{news_top(news_id, title, time_html)}{kind}'
                f'{news_heading(news_id, title)}{text}</article>')
    template = re.sub(r'<article class="bulletin-item">(<time datetime="([\d-]+)">[^<]*</time>)(<span class="conf[^>]*>[^<]*</span>)<h3>(.*?)</h3>(.*?)</article>',
                      static_bulletin, template, flags=re.S)
    replacements = {
        "__STORIES__": stories_json,

        "__DATA__": js(data),
        "__MAP__": js(map_data),
        "__RECENT__": js(activity.get("people") or {}),
        "__IMGS__": js(imgs),
        "__RESEARCH__": js(research),
        "__AUTO_BULLETIN__": bulletin_html,
        "__STATS__": stats_html,
        # Keep the original encrypted private-person unlock behavior.
        "__UNLOCK_JS__": (ROOT / "site" / "unlock.js").read_text(encoding="utf-8"),
    }
    for marker, value in replacements.items():
        if marker not in template:
            raise SystemExit(f"Template placeholder missing: {marker}")
        template = template.replace(marker, value)

    if "__" in template and re.search(r"__[A-Z_]+__", template):
        raise SystemExit("Unexpanded template placeholder remains")


    # Copy only approved, referenced media into the publication directory.
    media_out = DOCS / "media"
    media_out.mkdir(parents=True, exist_ok=True)
    for item in photos:
        src = (ROOT / item["file"]).resolve()
        if ROOT.resolve() in src.parents and src.is_file():
            shutil.copy2(src, media_out / Path(item["file"]).name)
    # Images embedded in record Markdown (../../images/x.jpg -> media/x.jpg).
    for src in sorted(md.images):
        shutil.copy2(src, media_out / src.name)
    for meta, _body, _path in source_records:
        local_copy = meta.get("local_copy")
        if local_copy:
            src = (ROOT / str(local_copy)).resolve()
            if ROOT.resolve() not in src.parents or not src.is_file():
                raise SystemExit(f"Missing/outside source local_copy: {meta['id']}: {local_copy}")
            dst = media_out / "files" / "captures" / src.name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)

    # Each record has a small page of its own: the address people share. It carries the
    # preview (title, text, image) and sends the reader on to the interactive view.
    def write_redirect(path: Path, title: str, target: str, description="", image="", canonical=""):
        path.parent.mkdir(parents=True, exist_ok=True)
        safe = html.escape(target, quote=True)
        e = lambda v: html.escape(str(v), quote=True)
        address = SITE_URL + (canonical or path.relative_to(DOCS).as_posix())
        preview = (
            '<meta property="og:type" content="article"><meta property="og:site_name" content="Slægten Gårdsted og Gedde">'
            '<meta property="og:title" content="' + e(title) + '"><meta property="og:url" content="' + e(address) + '">'
        )
        if description:
            preview += '<meta name="description" content="' + e(description) + '"><meta property="og:description" content="' + e(description) + '">'
        if image:
            preview += ('<meta property="og:image" content="' + e(SITE_URL + urllib.parse.quote(image)) + '">'
                        '<meta name="twitter:card" content="summary_large_image">')
        page = (
            '<!doctype html><html lang="da"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<link rel="canonical" href="' + e(address) + '"><title>' + html.escape(title) + '</title>' + preview +
            '<noscript><meta http-equiv="refresh" content="0;url=' + safe + '"></noscript>'
            '</head><body><p>Åbner i den fælles slægtsvisning. '
            '<a href="' + safe + '">Fortsæt</a>.</p><script>location.replace(' +
            js(target) + ')</script></body></html>'
        )
        path.write_text(page, encoding="utf-8")

    person_view = {p["id"]: p for p in people}
    def photo_for(key, rid):
        return next(("media/" + Path(p["file"]).name for p in photos if rid in p[key]), "")

    def person_preview(meta):
        p = person_view[meta["id"]]
        if p["private"] or p["living"]:
            return "", ""
        year = lambda v: (re.search(r"\d{4}", str(v or "")) or [""])[0]
        life = [("Født " + year(p["born"]) if year(p["born"]) else "") + (f" i {p['bplace']}" if year(p["born"]) and p["bplace"] else ""),
                ("Død " + year(p["died"]) if year(p["died"]) else "") + (f" i {p['dplace']}" if year(p["died"]) and p["dplace"] else ""),
                ", ".join(map(str, p["occ"][:3]))]
        return plain(". ".join(x for x in life if x)), photo_for("person_ids", str(meta["id"]))

    claims_by_id = {c["id"]: c for c in claims}
    previews = {
        "person": person_preview,
        "claim": lambda m: (plain(claims_by_id[str(m["id"])]["claim_html"]), photo_for("claim_ids", str(m["id"]))),
        "place": lambda m: ("Fødsler, dødsfald og bopæle i " + str(m.get("name") or m["id"]), ""),
        "source": lambda m: (plain(m.get("description")), photo_for("source_ids", str(m["id"]))),
        "media": lambda m: (plain(m.get("caption")), "media/" + Path(str(m["file"])).name if m.get("file") else ""),
        "news": lambda m: (plain(m["text"]), m["image"]),
    }

    legacy = [
        ("people", people_records, "person", lambda m: person_view[m["id"]]["name"]),
        ("places", place_records, "place", lambda m: str(m.get("name") or m["id"])),
        ("research", claims_records, "claim", lambda m: str(m.get("title") or m["id"])),
        ("sources", source_records, "source", lambda m: str(m.get("label") or m.get("title") or m["id"])),
        ("media", media_records, "media", lambda m: str(m.get("title") or m["id"])),
    ]
    legacy.append(("news", news_records, "news", lambda m: str(m["title"])))
    index_targets = {
        "news": "../#nyheder",
        "people": "../#personer", "places": "../#kort", "research": "../#forskning",
        "sources": "../#kilder", "media": "../#kilder",
    }
    for folder, items, query, title_for in legacy:
        out_dir = DOCS / folder
        out_dir.mkdir(parents=True, exist_ok=True)
        suffix = {"person":"", "place":"#kort", "claim":"#forskning",
                  "source":"#kilder", "media":"#kilder", "news":"#nyhed"}[query]
        active_pages = {"index.html"}
        for meta, _body, source_path in items:
            rid = str(meta["id"])
            target = "../?" + query + "=" + rid + suffix
            # Preserve both the record-ID URL and the historical filename URL.
            # Older generators sometimes used the Markdown filename as the slug.
            slugs = {site_slug(rid), site_slug(source_path.stem)}
            description, image = previews[query](meta)
            for slug in slugs:
                filename = slug + ".html"
                active_pages.add(filename)
                write_redirect(out_dir / filename, title_for(meta), target,
                               description, image, folder + "/" + site_slug(rid) + ".html")
        # Retire orphaned pages left by the former static generator. Keep their
        # URLs alive, but send them to the corresponding shared register rather
        # than leaving a second design or broken links to the removed CSS.
        for old_page in out_dir.glob("*.html"):
            if old_page.name not in active_pages:
                write_redirect(old_page, old_page.stem, index_targets[folder])
        write_redirect(out_dir / "index.html", folder, index_targets[folder])

    # Public to-do page: manual retrieval tasks for the family researcher.
    tasks_path = ROOT / "content" / "tasks.md"
    if tasks_path.exists():
        tm = re.match(r"\A---\s*\n(.*?)\n---\s*\n?(.*)\Z", tasks_path.read_text(encoding="utf-8"), re.S)
        if not tm:
            raise SystemExit("content/tasks.md has no YAML front matter")
        tdata = yaml.safe_load(tm.group(1)) or {}
        if tdata.get("schema") != "manual-tasks/v1":
            raise SystemExit("content/tasks.md has an invalid schema")
        people_names = {str(m["id"]): str(m.get("name") or m["id"]) for m, _b, _p in people_records}
        e = lambda v: html.escape(str(v or ""), quote=True)
        def link(url, text=None):
            return '<a href="' + e(url) + '" target="_blank" rel="noopener">' + e(text or url) + '</a>'
        tasks = [t for t in (tdata.get("tasks") or []) if str(t.get("status") or "open") != "done"]
        parts = []
        for g in tdata.get("groups") or []:
            gt = [t for t in tasks if t.get("group") == g.get("id")]
            if not gt:
                continue
            parts.append('<section><h2>' + e(g.get("title")) + '</h2><p class="how">' + e(g.get("how")) + '</p>')
            for t in gt:
                persons = []
                for pid in t.get("persons") or []:
                    if str(pid) not in people_names:
                        raise SystemExit(f"tasks.md: unknown person id {pid}")
                    persons.append('<a href="../?person=' + e(pid) + '">' + e(people_names[str(pid)]) + '</a>')
                fetch = ''.join('<li>' + e(x) + '</li>' for x in t.get("fetch") or [])
                parts.append(
                    '<article class="task" id="' + e(t.get("id")) + '"><h3>' + e(t.get("title")) + '</h3>'
                    + '<p>' + e(t.get("why")) + '</p>'
                    + ('<p class="who">Personer: ' + ', '.join(persons) + '</p>' if persons else '')
                    + '<dl><dt>Hvor</dt><dd>' + link(t.get("url")) + '</dd>'
                    + '<dt>Login</dt><dd>' + e(t.get("login")) + '</dd>'
                    + '<dt>Hent</dt><dd><ul>' + fetch + '</ul></dd>'
                    + '<dt>Filnavn</dt><dd><code>' + e(t.get("filename")) + '</code></dd>'
                    + '<dt>Læg den i</dt><dd>' + link(tdata.get("upload_url"), "Ingest_me (din private forskningsmappe)") + '</dd></dl></article>'
                )
            parts.append('</section>')
        done = tdata.get("done") or []
        done_html = ('<section><h2>Klaret</h2><ul>' + ''.join('<li>' + e(x) + '</li>' for x in done) + '</ul></section>') if done else ''
        page_html = (
            '<!doctype html><html lang="da"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>' + e(tdata.get("title")) + '</title><style>'
            'body{font:15px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif;background:#f3f5f2;color:#1b2422;margin:0}'
            'main{max-width:860px;margin:0 auto;padding:24px 20px 64px}h1,h2,h3{font-family:Georgia,serif;font-weight:400}'
            'h2{margin-top:2.2em;border-bottom:1px solid #c3ccc7;padding-bottom:.3em}.how,.meta{color:#4d5955}'
            '.task{background:#fbfcfa;border:1px solid #d9e0dc;border-radius:8px;padding:4px 18px 10px;margin:14px 0}'
            'dl{display:grid;grid-template-columns:8em 1fr;gap:4px 12px}dt{color:#6f7c77}dd{margin:0}dd ul{margin:0;padding-left:1.2em}'
            'code{font-size:.85em;word-break:break-all}a{color:#7a2e1f}'
            '@media (prefers-color-scheme:dark){body{background:#121614;color:#eef2ef}.task{background:#1a1f1d;border-color:#2b3330}.how,.meta,dt{color:#b9c3bf}a{color:#e08a74}}'
            '</style></head><body><main><p><a href="../">← Til slægtssiden</a></p>'
            '<h1>' + e(tdata.get("title")) + '</h1>'
            '<p>' + e(tm.group(2).strip()) + '</p>'
            '<p class="meta">Opdateret ' + e(tdata.get("updated")) + ' · ' + str(len(tasks)) + ' åbne opgaver. Navngivning: ' + e(tdata.get("naming")) + '</p>'
            + ''.join(parts) + done_html + '</main></body></html>'
        )
        (DOCS / "opgaver").mkdir(parents=True, exist_ok=True)
        (DOCS / "opgaver" / "index.html").write_text(page_html, encoding="utf-8")

    persons_dir = DOCS / "persons"
    persons_dir.mkdir(parents=True, exist_ok=True)
    write_redirect(persons_dir / "index.html", "Personer", "../#personer")
    old_css = DOCS / "assets" / "site.css"
    if old_css.exists():
        old_css.unlink()

    site_output = ROOT / "site" / "index.html"
    site_output.write_text(template, encoding="utf-8")

    split_marker = '<div class="wrap">'
    if split_marker not in template:
        raise SystemExit("Original interactive page wrapper is missing")
    split = template.index(split_marker)
    page = (
        '<!doctype html>\n<html lang="da">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        + template[:split] + '</head>\n<body>\n' + template[split:] + '\n</body>\n</html>\n'
    )
    DOCS.mkdir(exist_ok=True)
    (DOCS / "index.html").write_text(page, encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")

    required = ('id="stamtrae"', 'id="drawer"', 'function renderPed', 'function renderKort', 'function renderTal')
    if not all(token in page for token in required):
        raise SystemExit("Interactive front-page smoke test failed")

    print(
        f"Built original interactive front page from Markdown: "
        f"{len(people)} people, {len(claims)} research claims, "
        f"{len(places)} mapped places, {len(photos)} photos"
    )


if __name__ == "__main__":
    build()
