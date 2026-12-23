"""Typed client of the Grand6 API (https://developers.grand6.dev)."""

from .client import Grand6, Grand6Error, KINDS
from .types import Article, Entity, ListMeta, NearbyEntity, Page, Position, Region, SearchHit

__all__ = [
    "Article",
    "Entity",
    "Grand6",
    "Grand6Error",
    "KINDS",
    "ListMeta",
    "NearbyEntity",
    "Page",
    "Position",
    "Region",
    "SearchHit",
]
__version__ = "1.0.0"
