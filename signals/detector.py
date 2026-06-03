"""Signal detection orchestration."""

from __future__ import annotations

from collections import defaultdict
from typing import Iterable

from signals.fetcher import enrich_with_article_text, fetch_google_news_items
from signals.models import ContentItem, SignalRecord
from signals.scorer import score_item


def detect_from_items(items: Iterable[ContentItem], per_company_limit: int = 5) -> list[SignalRecord]:
    grouped: dict[str, list[SignalRecord]] = defaultdict(list)
    seen: set[tuple[str, str]] = set()
    for item in items:
        record = score_item(item)
        if record is None:
            continue
        key = (record.company.lower(), record.source_url)
        if key in seen:
            continue
        seen.add(key)
        grouped[record.company].append(record)

    output: list[SignalRecord] = []
    for company, records in grouped.items():
        ranked = sorted(records, key=lambda record: record.signal_score, reverse=True)
        output.extend(ranked[:per_company_limit])
    return sorted(output, key=lambda record: record.signal_score, reverse=True)


def detect_signals(
    companies: Iterable[str],
    rss_limit: int = 8,
    per_company_limit: int = 3,
    enrich_articles: bool = False,
) -> list[SignalRecord]:
    items: list[ContentItem] = []
    for company in companies:
        cleaned_company = company.strip()
        if not cleaned_company:
            continue
        for item in fetch_google_news_items(cleaned_company, limit=rss_limit):
            items.append(enrich_with_article_text(item) if enrich_articles else item)
    return detect_from_items(items, per_company_limit=per_company_limit)
