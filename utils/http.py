"""Small HTTP helpers using only the Python standard library."""

from __future__ import annotations

from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


USER_AGENT = (
    "Mozilla/5.0 (compatible; MassHiringSignalDetector/1.0; "
    "+https://example.com/signal-detector)"
)


@dataclass(frozen=True)
class HttpResponse:
    url: str
    status: int
    text: str


class FetchError(RuntimeError):
    """Raised when a public URL cannot be fetched."""


def fetch_text(url: str, timeout: int = 12, max_bytes: int = 1_000_000) -> HttpResponse:
    request = Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(request, timeout=timeout) as response:
            raw = response.read(max_bytes)
            charset = response.headers.get_content_charset() or "utf-8"
            text = raw.decode(charset, errors="replace")
            return HttpResponse(url=response.geturl(), status=response.status, text=text)
    except (HTTPError, URLError, TimeoutError) as exc:
        raise FetchError(f"Could not fetch {url}: {exc}") from exc
