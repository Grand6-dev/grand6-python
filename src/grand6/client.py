"""The client. Standard library only."""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from email.utils import parsedate_to_datetime
from typing import Any, Callable, Iterator, Mapping, Optional, cast

from .types import Article, Entity, NearbyEntity, Page, SearchHit

#: Every list of the API, by the last part of its address.
KINDS = (
    "places", "vehicles", "weapons", "characters", "missions", "activities", "businesses",
    "properties", "collectibles", "robberies", "safes", "animals", "radio", "cheats",
    "glitches", "tricks", "bugs", "easter-eggs", "achievements", "entities",
)
_USER_AGENT = "grand6-python/1.0.0"


class Grand6Error(Exception):
    """An answer that is not a success.

    ``code`` is one of the codes on https://developers.grand6.dev/errors,
    ``retry_after`` holds the seconds to wait after a 429.
    """

    def __init__(self, status: int, code: str, message: str, retry_after: Optional[float] = None) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.retry_after = retry_after


def _seconds(header: Optional[str]) -> float:
    """Retry-After holds seconds or a date."""
    if not header or not header.strip():
        return 1.0
    try:
        return max(0.0, float(header))
    except ValueError:
        pass
    try:
        return max(0.0, parsedate_to_datetime(header).timestamp() - time.time())
    except (TypeError, ValueError):
        return 1.0


class Grand6:
    """Reads the Grand6 API.

    Without a key you have 30 requests an hour for your IP address.

    >>> grand6 = Grand6()
    >>> grand6.list("safes", q="laundry")["data"][0]["attrs"]["code"]  # doctest: +SKIP
    '62412'
    """

    def __init__(
        self,
        key: Optional[str] = None,
        *,
        lang: Optional[str] = None,
        retries: int = 2,
        max_wait: float = 60,
        timeout: float = 20,
        base_url: str = "https://api.grand6.dev",
        opener: Callable[..., Any] = urllib.request.urlopen,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._key = key
        self._lang = lang
        self._retries = retries
        self._max_wait = max_wait
        self._timeout = timeout
        self._base = base_url.rstrip("/")
        self._open = opener
        self._sleep = sleep

    def url(self, path: str, params: Optional[Mapping[str, Any]] = None) -> str:
        """The full address of a call. ``None`` values are left out."""
        values = dict(params or {})
        if self._lang and path != "/v1/status" and path != "/v1/changes":
            values.setdefault("lang", self._lang)
        query = urllib.parse.urlencode(
            {
                name: str(value).lower() if isinstance(value, bool) else value
                for name, value in values.items()
                if value is not None
            }
        )
        return f"{self._base}{path}" + (f"?{query}" if query else "")

    def request(self, path: str, params: Optional[Mapping[str, Any]] = None) -> Any:
        """Reads one address and returns the decoded JSON. Waits and tries again after a 429."""
        headers = {"Accept": "application/json", "User-Agent": _USER_AGENT}
        if self._key:
            headers["X-API-Key"] = self._key
        request = urllib.request.Request(self.url(path, params), headers=headers)
        tries = 0
        while True:
            try:
                with self._open(request, timeout=self._timeout) as response:
                    return json.load(response)
            except urllib.error.HTTPError as error:
                try:
                    body = json.load(error).get("error", {})
                except (ValueError, AttributeError):
                    body = {}
                pause = _seconds(error.headers.get("Retry-After")) if error.code == 429 else None
                if pause is None or tries >= self._retries or pause > self._max_wait:
                    raise Grand6Error(
                        error.code,
                        body.get("code", "unknown"),
                        body.get("message", f"The API answered with status {error.code}."),
                        pause,
                    ) from None
                tries += 1
                self._sleep(pause)

    @staticmethod
    def _path(kind: str, last: Optional[str] = None) -> str:
        if kind not in KINDS:
            raise ValueError(f"Unknown kind {kind!r}. Use one of: {', '.join(KINDS)}")
        if last is None:
            return f"/v1/{kind}"
        if last in ("", ".", ".."):
            raise ValueError("A slug or id is needed.")
        return f"/v1/{kind}/{urllib.parse.quote(last, safe='')}"

    def list(self, kind: str, **params: Any) -> Page[Entity]:
        """One page of a list, for example ``list("vehicles", category="coupe")``."""
        return cast("Page[Entity]", self.request(self._path(kind), params))

    def all(self, kind: str, **params: Any) -> Iterator[Entity]:
        """Every entry of a list, page by page. Each page is one request."""
        return cast("Iterator[Entity]", self._pages(self._path(kind), params))

    def get(self, kind: str, slug: str, **params: Any) -> Entity:
        """One entry, for example ``get("places", "blazed-burgers")``."""
        return cast(Entity, self.request(self._path(kind, slug), params)["data"])

    def search(self, q: str, **params: Any) -> Page[SearchHit]:
        """Entries and news by words in their name or text."""
        return cast("Page[SearchHit]", self.request("/v1/search", {"q": q, **params}))

    def nearby(self, x: float, y: float, **params: Any) -> Page[NearbyEntity]:
        """Entries around a position in game metres, the nearest first."""
        return cast("Page[NearbyEntity]", self.request("/v1/nearby", {"x": x, "y": y, **params}))

    def map(self, **params: Any) -> dict[str, Any]:
        """Points as GeoJSON."""
        return cast("dict[str, Any]", self.request("/v1/map", params))

    def news(self, **params: Any) -> Page[Article]:
        """News, newest first."""
        return cast("Page[Article]", self.request("/v1/news", params))

    def patches(self, **params: Any) -> Page[Article]:
        """Game updates, newest first."""
        return cast("Page[Article]", self.request("/v1/patches", params))

    def status(self) -> dict[str, Any]:
        """Entry counts and the time of the last check."""
        return cast("dict[str, Any]", self.request("/v1/status")["data"])

    def _pages(self, path: str, params: Mapping[str, Any]) -> Iterator[Any]:
        query = dict(params)
        while True:
            page = self.request(path, query)
            yield from page["data"]
            cursor = page["meta"].get("next_cursor")
            if not cursor:
                return
            query["cursor"] = cursor
