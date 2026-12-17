"""Describe a set of changed public files as one concrete Nyhedsbulletin story.

The story names what was added or changed (the news note's own text, the
research claim's own summary, the people and sources touched) and carries
links to those records and thumbnails of any published scans, so a reader can
see the evidence directly from the bulletin.

Used by scripts/update_newsbulletin.py (new pushes and --rewrite-all).
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"

META_FILES = {"content/activity.md", "content/STATUS.md", "content/README.md",
              "content/tasks.md", "content/human-todos.md", "content/site-config.md",
              "content/private-vault.md"}


def parse_record(text):
    match = re.match(r"\A---\s*\n(.*?)\n---\s*\n?(.*)\Z", text, re.S)
    if not match:
        return {}, text.strip()
    try:
        meta = yaml.safe_load(match.group(1)) or {}
    except yaml.YAMLError:
        meta = {}
    return (meta if isinstance(meta, dict) else {}), match.group(2).strip()


def read(path):
    file = ROOT / path
    if not file.is_file():
        return None
    return parse_record(file.read_text(encoding="utf-8"))


def is_private(meta):
    born = str(meta.get("born") or "")
    return (meta.get("private") is True or meta.get("living") is True
            or bool(re.match(r"^(19(2[6-9]|[3-9]\d)|20\d\d)", born) and not meta.get("died")))


def years(meta):
    def year(value):
        m = re.search(r"\d{4}", str(value or ""))
        return m.group(0) if m else ""
    b, d = year(meta.get("born")), year(meta.get("died"))
    if b and d:
        return f"{b}–{d}"
    if b:
        return f"f. {b}"
    if d:
        return f"d. {d}"
    return ""


def html_links_to_md(text):
    return re.sub(r"<a\s[^>]*href=['\"]([^'\"]+)['\"][^>]*>(.*?)</a>", r"[\2](\1)", text, flags=re.S | re.I)


def paragraphs(body):
    """Body text as paragraphs, without headings, tables, images or HTML comments.

    Only absolute https links survive; links to repository files or site routes
    become plain text (the bulletin carries its own record links)."""
    body = re.sub(r"<!--.*?-->", "", html_links_to_md(body), flags=re.S)
    body = re.sub(r"(?<!!)\[([^\]]+)\]\((?!https://)[^)]*\)", r"\1", body)
    out = []
    for block in re.split(r"\n\s*\n", body):
        lines = [l.strip() for l in block.strip().splitlines() if l.strip()]
        lines = [l for l in lines if not l.startswith(("#", "|", "![", "```"))]
        if not lines:
            continue
        lines = [re.sub(r"^[-*]\s+", "• ", l) for l in lines]
        out.append(" ".join(lines) if not any(l.startswith("• ") for l in lines) else "\n".join(lines))
    return out


def clip(text, limit):
    if len(text) <= limit:
        return text
    cut = text[:limit]
    stop = max(cut.rfind(". "), cut.rfind("; "))
    if stop > limit * 0.5:
        return cut[:stop + 1]
    return cut.rsplit(" ", 1)[0] + " …"


LEAD_WORDS = r"(Foreløbigt spor(?: / Arbejdshypotese)?|Arbejdshypotese|Tekstlead|Korrektion|Kildegennemgang|Bekræftet|Delvist dokumenteret)"


def lead_label(text):
    """Split a leading '**Foreløbigt spor.**' or 'Foreløbigt spor:' into a label and the rest."""
    m = re.match(r"\*\*([^*]{3,60}?)[.:]?\*\*\s*[.:]?\s*(.*)\Z", text, re.S)
    if m and not re.match(r"(Dato|Kilde|Kilder|Usikkerhed|Status)\b", m.group(1)):
        return m.group(1).strip().rstrip(".:"), m.group(2).strip()
    m = re.match(LEAD_WORDS + r"\s*[.:]\s*(.*)\Z", text, re.S)
    if m:
        return m.group(1), m.group(2).strip()
    return None, text


def news_parts(meta, body):
    """Title, label and paragraphs of a content/news note in any of its house styles."""
    title = str(meta.get("title") or "").strip()
    label = None
    heading = re.search(r"(?m)^#\s+(.+)$", body)
    if not title and heading:
        title = re.sub(r"^Nyhed(?:sbulletin)?\s*[:—–-]?\s*", "", heading.group(1)).strip()
    kept = []
    for line in body.splitlines():
        m = re.match(r"\*\*(Dato|Type|Status):\*\*\s*(.*)", line.strip())
        if m:
            if m.group(1) == "Type" and not label:
                label = m.group(2).strip().capitalize()
            elif m.group(1) == "Status":
                kept.append(m.group(2).strip())
            continue
        kept.append(line)
    paras = paragraphs("\n".join(kept))
    if paras:
        lead, paras[0] = lead_label(paras[0])
        label = label or lead
        if not paras[0]:
            paras = paras[1:]
    if not title and paras:
        title = clip(re.split(r"(?<=[.!?])\s", paras[0], 1)[0], 110)
    return title, label, paras


_PEOPLE = None


def public_people():
    """Public (non-private) people: id -> meta, and unique full names -> id."""
    global _PEOPLE
    if _PEOPLE is None:
        by_id, names = {}, {}
        for record in (CONTENT / "people").glob("*.md"):
            meta, _ = parse_record(record.read_text(encoding="utf-8"))
            if not meta.get("id") or is_private(meta):
                continue
            by_id[str(meta["id"])] = meta
            name = str(meta.get("name") or "").strip()
            if len(name.split()) >= 2 and len(name) >= 10:
                names.setdefault(name, []).append(str(meta["id"]))
        _PEOPLE = (by_id, {n: ids[0] for n, ids in names.items() if len(ids) == 1})
    return _PEOPLE


def mentioned_people(text):
    """People named in the text, by record id (e.g. p111242) or by unique full name."""
    by_id, names = public_people()
    found = []
    for ident in re.findall(r"\b((?:as_)?[ap]\d+(?:_\d+)?)\b", text):
        if ident in by_id and ident not in found:
            found.append(ident)
    for name, ident in names.items():
        if ident not in found and re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", text):
            found.append(ident)
    return [(i, by_id[i]) for i in found]


def describe(paths):
    """Return a bulletin dict (title, label, body, links, images) or None."""
    paths = [p for p in dict.fromkeys(paths) if p not in META_FILES]
    news, claims, people, sources, places, media = [], [], [], [], [], []
    media_files = []
    for path in paths:
        if path.startswith("images/") or path.startswith("media/files/"):
            media_files.append(path)
            continue
        if not (path.startswith("content/") and path.endswith(".md")):
            continue
        rec = read(path)
        if rec is None:
            continue
        meta, body = rec
        folder = path.split("/")[1]
        ident = str(meta.get("id") or Path(path).stem)
        if folder == "news":
            news.append((meta, body))
        elif folder == "claims":
            claims.append((ident, meta, body))
        elif folder == "people":
            if not is_private(meta):
                people.append((ident, meta))
        elif folder == "sources":
            sources.append((ident, meta))
        elif folder == "places":
            places.append((ident, meta))
        elif folder == "media":
            media.append((ident, meta))

    # People named in news notes and claims are linked too.
    text = " ".join(b for _m, b in news) + " " + " ".join(b for _i, _m, b in claims)
    have = {p[0] for p in people}
    for ident, meta in mentioned_people(text):
        if ident not in have:
            people.append((ident, meta))
            have.add(ident)

    # Research claims named by id in a news note are linked as well.
    have_claims = {c[0] for c in claims}
    for record in (CONTENT / "claims").glob("*.md"):
        ident = record.stem
        if ident not in have_claims and len(ident) > 12 and re.search(r"(?<![\w-])" + re.escape(ident) + r"(?![\w-])", text):
            meta, body = parse_record(record.read_text(encoding="utf-8"))
            if news:
                claims.append((str(meta.get("id") or ident), meta, body))
                have_claims.add(ident)

    # Media records whose image file changed, and published scans attached to
    # the claims or people in this update, are shown as thumbnails.
    media_index = []
    for record in sorted((CONTENT / "media").glob("*.md")):
        meta, _ = parse_record(record.read_text(encoding="utf-8"))
        if meta.get("id") and meta.get("file") and (ROOT / str(meta["file"])).is_file():
            media_index.append(meta)
    claim_ids = {c[0] for c in claims}
    person_ids = {p[0] for p in people}
    shown = {}
    for ident, meta in media:
        if meta.get("file") and (ROOT / str(meta["file"])).is_file():
            shown[ident] = meta
    for meta in media_index:
        if meta.get("file") in media_files:
            shown[str(meta["id"])] = meta
    for meta in media_index:
        if len(shown) >= 6:
            break
        if claim_ids & {str(x) for x in meta.get("claim_ids") or []}:
            shown.setdefault(str(meta["id"]), meta)
    if not news and not claims and len(shown) < 6:
        for meta in media_index:
            if len(shown) >= 6:
                break
            if person_ids & {str(x) for x in meta.get("person_ids") or []}:
                shown.setdefault(str(meta["id"]), meta)
    images = [{"id": str(m["id"]), "src": "media/" + Path(str(m["file"])).name,
               "alt": str(m.get("title") or m["id"])} for m in list(shown.values())[:6]]

    if not (news or claims or people or sources or places or images):
        return None

    label = None
    body_parts = []
    if news:
        title, label, paras = news_parts(*news[0])
        body_parts.append(clip("\n\n".join(paras), 1400))
        for meta2, body2 in news[1:4]:
            t2, _l2, p2 = news_parts(meta2, body2)
            first = clip(" ".join(p2[:1]), 300)
            body_parts.append(f"**{t2}.** {first}" if t2 else first)
        if len(news) > 4:
            body_parts.append(f"Samt {len(news) - 4} andre arbejdsnotater.")
        label = label or "Arbejdsnotat"
    elif claims:
        ident, meta, body = claims[0]
        title = str(meta.get("title") or ident)
        paras = paragraphs(body)
        if paras:
            _l, paras[0] = lead_label(paras[0])
        body_parts.append(clip(" ".join(p for p in paras[:2] if not p.startswith("• ")), 700))
        status = {"confirmed": "Bekræftet forskningsspor", "partial": "Delvist dokumenteret",
                  "needs": "Kræver mere belæg", "hypothesis": "Arbejdshypotese",
                  "conflict": "Modstridende kilder"}.get(str(meta.get("status") or ""))
        label = status or "Forskningsspor"
    elif images and not people:
        title = "Nye billeder og scanninger: " + ", ".join(i["alt"] for i in images[:2])
        captions = [str(m.get("caption") or "") for m in shown.values() if m.get("caption")]
        body_parts.append(clip(" ".join(captions[:3]), 700))
        label = "Billeder"
    elif people:
        names = [str(m.get("name")) for _i, m in people]
        title = ("Personoplysninger: " + ", ".join(names[:2])
                 + (f" og {len(names) - 2} andre" if len(names) > 2 else ""))
        rows = []
        for _i, m in people[:8]:
            bits = [b for b in (years(m), str(m.get("bplace") or "").strip(), str(m.get("occ") or "").strip()) if b]
            rows.append(f"• {m.get('name')}" + (" (" + ", ".join(bits) + ")" if bits else ""))
        if len(people) > 8:
            rows.append(f"• … og {len(people) - 8} flere")
        body_parts.append("Opdaterede personkort:\n" + "\n".join(rows))
        label = "Personer"
    elif sources:
        title = "Kilder: " + ", ".join(str(m.get("label") or m.get("title") or i) for i, m in sources[:2])
        label = "Kilder"
    else:
        title = "Steder: " + ", ".join(str(m.get("name") or i) for i, m in places[:3])
        label = "Steder"

    links = []
    for ident, meta, _b in claims[:6]:
        links.append({"type": "claim", "id": ident, "label": str(meta.get("title") or ident)})
    for ident, meta in people[:12]:
        y = years(meta)
        links.append({"type": "person", "id": ident, "label": str(meta.get("name")) + (f" ({y})" if y else "")})
    for ident, meta in sources[:6]:
        links.append({"type": "source", "id": ident, "label": str(meta.get("label") or meta.get("title") or ident)})
        url = meta.get("url") or meta.get("original_url")
        if isinstance(url, str) and url.startswith("https://"):
            links.append({"type": "external", "href": url, "label": "Scanning/original: " + str(meta.get("label") or meta.get("title") or ident)})
    for ident, meta in places[:4]:
        links.append({"type": "place", "id": ident, "label": str(meta.get("name") or ident)})
    more = max(0, len(people) - 12) + max(0, len(claims) - 6) + max(0, len(sources) - 6)

    if label and title.lower().startswith(label.lower()):
        title = title[len(label):].lstrip(" :.—–-").strip() or title
    title = re.sub(r"^" + LEAD_WORDS + r"\s*[.:—–-]\s*", "", title).strip() or title
    title = title[:1].upper() + title[1:]

    return {
        "title": title,
        "label": label,
        "body": "\n\n".join(p for p in body_parts if p.strip()),
        "links": links,
        "more": more,
        "images": images,
        "people": [i for i, _m in people],
    }
