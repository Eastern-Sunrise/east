from __future__ import annotations

from collections import defaultdict
from typing import Any

from east.models import RedditComment, RedditPost, RedditResearchBundle


DEFAULT_ACTOR_ID = "automation-lab/reddit-scraper"


class ApifyRedditCollector:
    def __init__(self, token: str, actor_id: str = DEFAULT_ACTOR_ID) -> None:
        if not token:
            raise ValueError("APIFY_TOKEN is required.")
        from apify_client import ApifyClient

        self._client = ApifyClient(token)
        self._actor_id = actor_id

    def search_topic(
        self,
        topic: str,
        *,
        max_posts: int = 10,
        max_comments_per_post: int = 20,
        subreddit: str | None = None,
        sort: str = "relevance",
        time_filter: str = "year",
        comment_depth: int = 2,
    ) -> RedditResearchBundle:
        if not topic.strip():
            raise ValueError("topic cannot be empty.")

        run_input: dict[str, Any] = {
            "searchQuery": topic,
            "sort": sort,
            "timeFilter": time_filter,
            "maxPostsPerSource": max_posts,
            "includeComments": True,
            "maxCommentsPerPost": max_comments_per_post,
            "commentDepth": comment_depth,
            "deduplicatePosts": True,
            "outputFormat": "default",
        }
        if subreddit:
            run_input["searchSubreddit"] = subreddit

        run = self._client.actor(self._actor_id).call(run_input=run_input)
        dataset_id = _read_any_field(run, "default_dataset_id", "defaultDatasetId")
        if not dataset_id:
            raise RuntimeError("Apify run finished without a default dataset id.")
        item_limit = max_posts * (max_comments_per_post + 1) + 25
        items = self._client.dataset(dataset_id).list_items(limit=item_limit).items

        return normalize_apify_reddit_items(
            topic=topic,
            items=items,
            source=f"apify:{self._actor_id}",
            max_posts=max_posts,
            max_comments_per_post=max_comments_per_post,
        )


def normalize_apify_reddit_items(
    *,
    topic: str,
    items: list[dict[str, Any]],
    source: str,
    max_posts: int,
    max_comments_per_post: int,
) -> RedditResearchBundle:
    posts_by_id: dict[str, RedditPost] = {}
    comments_by_post: dict[str, list[RedditComment]] = defaultdict(list)

    for item in items:
        item_type = item.get("type")
        if item_type == "post" or item.get("title"):
            post = _item_to_post(item)
            posts_by_id[post.id] = post
        elif item_type == "comment" or item.get("body"):
            comment = _item_to_comment(item)
            if comment.body.strip():
                comments_by_post[comment.post_id].append(comment)

    for post_id, comments in comments_by_post.items():
        if post_id in posts_by_id:
            posts_by_id[post_id].comments = comments[:max_comments_per_post]

    posts = sorted(
        posts_by_id.values(),
        key=lambda post: ((post.score or 0) + (post.comment_count or 0), post.title),
        reverse=True,
    )[:max_posts]

    return RedditResearchBundle(
        topic=topic,
        posts=posts,
        source=source,
        raw_item_count=len(items),
    )


def _item_to_post(item: dict[str, Any]) -> RedditPost:
    post_id = str(item.get("id") or item.get("postId") or item.get("url") or "")
    return RedditPost(
        id=post_id,
        title=str(item.get("title") or item.get("postTitle") or "Untitled"),
        body=str(item.get("selfText") or item.get("body") or ""),
        author=item.get("author"),
        subreddit=item.get("subreddit"),
        score=_safe_int(item.get("score")),
        comment_count=_safe_int(item.get("numComments")),
        created_at=item.get("createdAt"),
        url=item.get("url") or _reddit_url_from_permalink(item.get("permalink")),
    )


def _item_to_comment(item: dict[str, Any]) -> RedditComment:
    comment_id = str(item.get("id") or item.get("url") or "")
    post_id = str(item.get("postId") or item.get("parentId") or item.get("postTitle") or "")
    return RedditComment(
        id=comment_id,
        post_id=post_id,
        body=str(item.get("body") or ""),
        author=item.get("author"),
        score=_safe_int(item.get("score")),
        depth=_safe_int(item.get("depth")),
        url=item.get("url") or _reddit_url_from_permalink(item.get("permalink")),
    )


def _safe_int(value: Any) -> int | None:
    if value is None or value == "":
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _reddit_url_from_permalink(permalink: str | None) -> str | None:
    if not permalink:
        return None
    if permalink.startswith("http"):
        return permalink
    return f"https://www.reddit.com{permalink}"


def _read_any_field(value: Any, *field_names: str) -> Any:
    for field_name in field_names:
        field_value = _read_field(value, field_name)
        if field_value:
            return field_value
    return None


def _read_field(value: Any, field_name: str) -> Any:
    if isinstance(value, dict):
        return value.get(field_name)
    if hasattr(value, field_name):
        return getattr(value, field_name)
    for method_name in ("model_dump", "dict"):
        method = getattr(value, method_name, None)
        if callable(method):
            data = method()
            if isinstance(data, dict):
                return data.get(field_name)
    return None
