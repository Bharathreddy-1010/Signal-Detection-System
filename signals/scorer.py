"""Deterministic confidence scoring for mass hiring signals."""

from __future__ import annotations

import re
from datetime import UTC, datetime

from signals.keywords import (
    HIRING_KEYWORDS,
    NOISE_PHRASES,
    SOURCE_BONUS_DOMAINS,
    STRONG_SIGNAL_PHRASES,
)
from signals.models import ContentItem, SignalRecord
from signals.parser import contains_company, extract_numbers, source_domain
from utils.time import parse_rss_datetime, utc_now_iso


def matched_terms(text: str, weighted_terms: dict[str, int]) -> list[str]:
    lowered = text.lower()
    matches = []
    for term in weighted_terms:
        if " " in term or "-" in term:
            if term in lowered:
                matches.append(term)
        elif re.search(rf"\b{re.escape(term)}\b", lowered):
            matches.append(term)
    return matches


def numeric_signal_bonus(numbers: list[int]) -> tuple[int, str | None]:
    if not numbers:
        return 0, None
    highest = max(numbers)
    if highest >= 10000:
        return 34, f"{highest:,}+ hiring-related number"
    if highest >= 1000:
        return 28, f"{highest:,}+ hiring-related number"
    if highest >= 500:
        return 22, f"{highest:,}+ hiring-related number"
    if highest >= 100:
        return 12, f"{highest:,}+ hiring-related number"
    return 5, f"{highest:,} hiring-related number"


def recency_bonus(published_at: str | None) -> int:
    parsed = parse_rss_datetime(published_at)
    if parsed is None:
        return 0
    age_days = (datetime.now(UTC) - parsed).days
    if age_days <= 14:
        return 10
    if age_days <= 45:
        return 6
    if age_days <= 90:
        return 3
    return -8


def score_item(item: ContentItem) -> SignalRecord | None:
    text = item.combined_text
    if not text:
        return None

    keyword_matches = matched_terms(text, HIRING_KEYWORDS)
    phrase_matches = matched_terms(text, STRONG_SIGNAL_PHRASES)
    noise_matches = matched_terms(text, NOISE_PHRASES)
    numbers = extract_numbers(text)

    if not keyword_matches and not phrase_matches and not numbers:
        return None

    score = 12
    score += sum(HIRING_KEYWORDS[term] for term in keyword_matches[:6])
    score += sum(STRONG_SIGNAL_PHRASES[term] for term in phrase_matches[:4])
    number_bonus, number_reason = numeric_signal_bonus(numbers)
    score += number_bonus
    score += recency_bonus(item.published_at)
    domain = source_domain(item.source_url)
    score += SOURCE_BONUS_DOMAINS.get(domain, 0)
    if contains_company(text, item.company):
        score += 8
    score += sum(NOISE_PHRASES[term] for term in noise_matches)
    score = max(0, min(100, score))

    if score < 35:
        return None

    matched = sorted(set(keyword_matches + phrase_matches))
    signal_type = "mass_hiring"
    if numbers and max(numbers) >= 10000:
        signal_type = "very_large_hiring_wave"
    elif numbers and max(numbers) >= 1000:
        signal_type = "large_hiring_wave"
    elif numbers and max(numbers) >= 500:
        signal_type = "mid_scale_hiring_wave"
    elif "campus drive" in matched or "campus recruitment" in matched:
        signal_type = "campus_hiring_drive"
    elif "engineering hiring" in matched:
        signal_type = "engineering_hiring"

    reason_parts = []
    if matched:
        reason_parts.append(f"matched hiring language: {', '.join(matched[:5])}")
    if number_reason:
        reason_parts.append(f"found {number_reason}")
    if noise_matches:
        reason_parts.append(f"penalized for noise terms: {', '.join(noise_matches)}")
    reason = "; ".join(reason_parts) or "content matched hiring signal rules"

    return SignalRecord(
        company=item.company,
        signal_type=signal_type,
        source_url=item.source_url,
        matched_keywords=matched,
        signal_score=score,
        detected_at=utc_now_iso(),
        reason=reason,
    )
