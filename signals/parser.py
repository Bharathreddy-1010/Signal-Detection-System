"""Parsing and text extraction helpers."""

from __future__ import annotations

import html
import re
from html.parser import HTMLParser
from urllib.parse import urlparse


class VisibleTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._ignored_depth = 0
        self._parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style", "noscript", "svg"}:
            self._ignored_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "noscript", "svg"} and self._ignored_depth:
            self._ignored_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._ignored_depth:
            return
        cleaned = normalize_space(data)
        if cleaned:
            self._parts.append(cleaned)

    def text(self) -> str:
        return normalize_space(" ".join(self._parts))


def normalize_space(value: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(value or "")).strip()


def html_to_visible_text(value: str) -> str:
    parser = VisibleTextParser()
    parser.feed(value)
    return parser.text()


def source_domain(url: str) -> str:
    netloc = urlparse(url).netloc.lower()
    if netloc.startswith("www."):
        return netloc[4:]
    return netloc


def extract_numbers(text: str) -> list[int]:
    compact_text = text.replace(",", "")
    matches = re.findall(
        r"\b(\d{2,6})(?:\+)?\s*(?:\w+\s+){0,4}?"
        r"(?:hires|employees|jobs|roles|openings|people|workers|positions|"
        r"engineers|technicians|graduates|freshers|advisors|recruits)\b",
        compact_text,
        flags=re.IGNORECASE,
    )
    return sorted({int(match) for match in matches}, reverse=True)


def contains_company(text: str, company: str) -> bool:
    return company.lower() in text.lower()
