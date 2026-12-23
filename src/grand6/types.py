"""Shapes of the answers. They are plain dicts at run time, the types help your editor.

The API can add fields at any time, so read what you need and ignore the rest.
"""

from __future__ import annotations

from typing import Any, Generic, Optional, TypedDict, TypeVar

T = TypeVar("T")


class Position(TypedDict):
    x: float
    y: float
    z: Optional[float]
    precision: str


class Region(TypedDict):
    id: str
    slug: str
    name: str


class Entity(TypedDict):
    """A place, vehicle, weapon, safe, cheat or any other entry."""

    id: str
    kind: str
    category: Optional[str]
    slug: str
    name: str
    summary: Optional[str]
    attrs: dict[str, Any]
    position: Optional[Position]
    region: Optional[Region]
    status: str
    spoiler: bool
    updated_at: str


class NearbyEntity(Entity):
    distance: float


class SearchHit(TypedDict):
    type: str
    id: str
    kind: Optional[str]
    slug: str
    name: str
    summary: Optional[str]
    position: Optional[Position]


class Article(TypedDict):
    """A news post or a game update."""

    id: str
    type: str
    slug: str
    title: str
    summary: Optional[str]
    official: bool
    published_at: str


class ListMeta(TypedDict):
    total: int
    limit: int
    next_cursor: Optional[str]


class Page(TypedDict, Generic[T]):
    data: list[T]
    meta: ListMeta
