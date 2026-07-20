from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(slots=True)
class RedditComment:
    id: str
    post_id: str
    body: str
    author: str | None = None
    score: int | None = None
    depth: int | None = None
    url: str | None = None


@dataclass(slots=True)
class RedditPost:
    id: str
    title: str
    body: str = ""
    author: str | None = None
    subreddit: str | None = None
    score: int | None = None
    comment_count: int | None = None
    created_at: str | None = None
    url: str | None = None
    comments: list[RedditComment] = field(default_factory=list)


@dataclass(slots=True)
class RedditResearchBundle:
    topic: str
    posts: list[RedditPost]
    source: str
    raw_item_count: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
