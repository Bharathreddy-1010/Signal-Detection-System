"""Fetch recent public content for target companies."""

from __future__ import annotations

from pathlib import Path
from urllib.parse import quote_plus
from xml.etree import ElementTree as ET

from signals.models import ContentItem
from signals.parser import html_to_visible_text, normalize_space
from utils.http import FetchError, fetch_text


NEWS_RSS_TEMPLATE = "https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"


def build_news_query(company: str) -> str:
    terms = [
        f'"{company}"',
        "(hiring OR hires OR recruitment OR expansion OR jobs OR \"campus drive\")",
    ]
    return " ".join(terms)


def fetch_google_news_items(company: str, limit: int = 8) -> list[ContentItem]:
    query = quote_plus(build_news_query(company))
    rss_url = NEWS_RSS_TEMPLATE.format(query=query)
    response = fetch_text(rss_url)
    root = ET.fromstring(response.text)
    items: list[ContentItem] = []
    for item in root.findall("./channel/item")[:limit]:
        title = normalize_space(item.findtext("title") or "")
        summary = normalize_space(item.findtext("description") or "")
        link = normalize_space(item.findtext("link") or rss_url)
        published_at = normalize_space(item.findtext("pubDate") or "")
        source_node = item.find("source")
        source_name = normalize_space(source_node.text if source_node is not None else "")
        if title or summary:
            items.append(
                ContentItem(
                    company=company,
                    title=title,
                    summary=summary,
                    source_url=link,
                    published_at=published_at or None,
                    source_name=source_name or None,
                )
            )
    return items


def enrich_with_article_text(item: ContentItem, max_chars: int = 5000) -> ContentItem:
    try:
        response = fetch_text(item.source_url, timeout=8, max_bytes=500_000)
    except FetchError:
        return item
    text = html_to_visible_text(response.text)[:max_chars]
    return ContentItem(
        company=item.company,
        title=item.title,
        summary=item.summary,
        source_url=response.url or item.source_url,
        published_at=item.published_at,
        source_name=item.source_name,
        fetched_text=text,
    )


def load_fixture_items(path: str | Path) -> list[ContentItem]:
    import json

    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    return [ContentItem(**entry) for entry in payload]
