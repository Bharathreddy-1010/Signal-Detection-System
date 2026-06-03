"""Typed records used by the signal detector."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class ContentItem:
    company: str
    title: str
    summary: str
    source_url: str
    published_at: str | None = None
    source_name: str | None = None
    fetched_text: str | None = None

    @property
    def combined_text(self) -> str:
        parts = [self.title, self.summary, self.fetched_text or ""]
        return " ".join(part for part in parts if part).strip()


@dataclass(frozen=True)
class SignalRecord:
    company: str
    signal_type: str
    source_url: str
    matched_keywords: list[str]
    signal_score: int
    detected_at: str
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
