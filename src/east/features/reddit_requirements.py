from __future__ import annotations

import json
import os
import re
from pathlib import Path

from east.analyzers.ai_requirements import (
    EvidencePackAnalyzer,
    ExtractiveRequirementsAnalyzer,
)
from east.collectors.apify_reddit import ApifyRedditCollector, DEFAULT_ACTOR_ID
from east.config import load_dotenv


def run_reddit_requirements(
    *,
    topic: str,
    max_posts: int,
    max_comments: int,
    subreddit: str | None,
    sort: str,
    time_filter: str,
    analysis_mode: str,
    output: str | None,
    raw_output: str | None,
) -> tuple[Path, Path]:
    load_dotenv()

    collector = ApifyRedditCollector(
        token=os.getenv("APIFY_TOKEN", ""),
        actor_id=os.getenv("APIFY_REDDIT_ACTOR_ID", DEFAULT_ACTOR_ID),
    )
    bundle = collector.search_topic(
        topic,
        max_posts=max_posts,
        max_comments_per_post=max_comments,
        subreddit=subreddit,
        sort=sort,
        time_filter=time_filter,
    )

    if analysis_mode == "evidence":
        analyzer = EvidencePackAnalyzer()
    elif analysis_mode == "extractive":
        analyzer = ExtractiveRequirementsAnalyzer()
    else:
        raise ValueError(f"Unsupported analysis mode: {analysis_mode}")

    markdown = analyzer.analyze(bundle)
    suffix = "evidence" if analysis_mode == "evidence" else "requirements-draft"
    output_path = Path(output or f"outputs/{_slug(topic)}-{suffix}.md")
    raw_output_path = Path(raw_output or f"outputs/{_slug(topic)}-raw.json")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    raw_output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(markdown, encoding="utf-8")
    raw_output_path.write_text(
        json.dumps(bundle.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    return output_path, raw_output_path


def _slug(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-")
    return slug[:80] or "reddit-topic"
