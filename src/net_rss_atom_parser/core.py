"""Fault-tolerant RSS 2.0 and Atom feed parser."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime

ATOM = "{http://www.w3.org/2005/Atom}"


def _parse_date(value):
    if not value:
        return None
    text = str(value).strip()
    try:
        moment = parsedate_to_datetime(text)
        if moment is not None:
            if moment.tzinfo is None:
                moment = moment.replace(tzinfo=UTC)
            return moment.astimezone(UTC).isoformat()
    except (TypeError, ValueError):
        pass
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
        try:
            moment = datetime.strptime(
                text.replace(":", "", 1) if fmt.endswith("%z") and text.count(":") > 2 else text,
                fmt,
            )
            return moment.replace(tzinfo=UTC).isoformat()
        except ValueError:
            continue
    return None


def _text(element, tag):
    child = element.find(tag)
    if child is None or child.text is None:
        return ""
    return child.text.strip()


def _parse_rss(root):
    channel = root.find("channel")
    items = channel.findall("item") if channel is not None else []
    entries = []
    skipped = 0
    for item in items:
        try:
            link = _text(item, "link")
            enclosures = []
            for enc in item.findall("enclosure"):
                enclosures.append({"url": enc.get("url", ""), "type": enc.get("type", "")})
            entries.append(
                {
                    "title": _text(item, "title"),
                    "link": link,
                    "id": _text(item, "guid") or link,
                    "published": _parse_date(_text(item, "pubDate")),
                    "summary": _text(item, "description"),
                    "enclosures": enclosures,
                }
            )
        except Exception:
            skipped += 1
    title = _text(channel, "title") if channel is not None else ""
    return title, entries, skipped


def _parse_atom(root):
    entries = []
    skipped = 0
    for item in root.findall(f"{ATOM}entry"):
        try:
            link = ""
            for link_el in item.findall(f"{ATOM}link"):
                if link_el.get("rel") in (None, "alternate"):
                    link = link_el.get("href", "")
                    break
            enclosures = [
                {"url": el.get("href", ""), "type": el.get("type", "")}
                for el in item.findall(f"{ATOM}link")
                if el.get("rel") == "enclosure"
            ]
            published = _parse_date(_text(item, f"{ATOM}published")) or _parse_date(
                _text(item, f"{ATOM}updated")
            )
            summary = _text(item, f"{ATOM}summary") or _text(item, f"{ATOM}content")
            entries.append(
                {
                    "title": _text(item, f"{ATOM}title"),
                    "link": link,
                    "id": _text(item, f"{ATOM}id"),
                    "published": published,
                    "summary": summary,
                    "enclosures": enclosures,
                }
            )
        except Exception:
            skipped += 1
    return _text(root, f"{ATOM}title"), entries, skipped


def parse_feed(xml_text):
    raw = str(xml_text)
    upper = raw.upper()
    if "<!DOCTYPE" in upper or "<!ENTITY" in upper:
        raise ValueError("XML DOCTYPE and ENTITY declarations are not allowed")
    root = ET.fromstring(raw)
    if root.tag == "rss":
        title, entries, skipped = _parse_rss(root)
        kind = "rss"
    elif root.tag == f"{ATOM}feed":
        title, entries, skipped = _parse_atom(root)
        kind = "atom"
    else:
        raise ValueError(f"unsupported feed root: {root.tag}")
    entries.sort(key=lambda e: e["published"] or "", reverse=True)
    return {"kind": kind, "title": title, "entries": entries, "skipped": skipped}
