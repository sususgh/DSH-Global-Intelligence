"""Polling and change detection for registered public RSS/Atom feeds."""

from __future__ import annotations

import hashlib
import json
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit


@dataclass(frozen=True, slots=True)
class FeedItem:
    item_id: str
    title: str
    url: str
    published: str | None = None


@dataclass(frozen=True, slots=True)
class FeedSnapshot:
    feed_url: str
    checked_at: str
    fingerprint: str
    items: tuple[FeedItem, ...]


@dataclass(frozen=True, slots=True)
class FeedChange:
    feed_url: str
    checked_at: str
    added_items: tuple[FeedItem, ...]
    removed_item_ids: tuple[str, ...]
    changed: bool


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def parse_feed(xml_data: bytes, feed_url: str) -> tuple[FeedItem, ...]:
    root = ET.fromstring(xml_data)
    items: list[FeedItem] = []
    for element in root.iter():
        if _local_name(element.tag) not in {"item", "entry"}:
            continue
        fields = {_local_name(child.tag): (child.text or "").strip() for child in element}
        title = fields.get("title", "")
        link = fields.get("link", "")
        if not link:
            for child in element:
                if _local_name(child.tag) == "link":
                    link = child.attrib.get("href", "")
                    if link:
                        break
        item_id = fields.get("guid") or fields.get("id") or link or title
        if title and item_id:
            items.append(FeedItem(
                item_id=item_id,
                title=title,
                url=link or feed_url,
                published=fields.get("pubdate") or fields.get("published")
                or fields.get("updated") or fields.get("date") or None,
            ))
    return tuple(items)


def fetch_feed(feed_url: str, *, timeout: float = 15.0) -> tuple[FeedItem, ...]:
    parsed_url = urlsplit(feed_url)
    if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
        raise ValueError("feed URL must use HTTP or HTTPS")
    request = urllib.request.Request(
        feed_url,
        headers={"User-Agent": "DSH-Global-Intelligence/0.1 (+public research feed monitor)"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = response.read(5_000_001)
    if len(payload) > 5_000_000:
        raise ValueError("feed exceeds 5 MB safety limit")
    return parse_feed(payload, feed_url)


def _fingerprint(items: tuple[FeedItem, ...]) -> str:
    serialized = json.dumps([asdict(item) for item in items], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


class FeedMonitor:
    """Compare feed results with a local JSON snapshot to detect additions/removals."""

    def __init__(self, state_path: str | Path):
        self.state_path = Path(state_path)

    def check(self, feed_url: str, *, items: tuple[FeedItem, ...] | None = None) -> FeedChange:
        current_items = items if items is not None else fetch_feed(feed_url)
        now = datetime.now(UTC).isoformat()
        state = self._load()
        previous_raw = state.get(feed_url)
        previous = {
            item["item_id"]: FeedItem(**item)
            for item in previous_raw.get("items", [])
        } if previous_raw else {}
        current = {item.item_id: item for item in current_items}
        added = tuple(current[key] for key in sorted(current.keys() - previous.keys()))
        removed = tuple(sorted(previous.keys() - current.keys()))
        fingerprint = _fingerprint(current_items)
        changed = previous_raw is None or previous_raw.get("fingerprint") != fingerprint
        state[feed_url] = {
            "checked_at": now,
            "fingerprint": fingerprint,
            "items": [asdict(item) for item in current_items],
        }
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        self.state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
        return FeedChange(feed_url, now, added, removed, changed)

    def _load(self) -> dict:
        if not self.state_path.exists():
            return {}
        return json.loads(self.state_path.read_text(encoding="utf-8"))
