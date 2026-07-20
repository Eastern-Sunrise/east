from __future__ import annotations

import json
import os
import re
from datetime import datetime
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
    output_path, raw_output_path = _output_paths(
        topic=topic,
        suffix=suffix,
        output=output,
        raw_output=raw_output,
    )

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


def _output_paths(
    *,
    topic: str,
    suffix: str,
    output: str | None,
    raw_output: str | None,
) -> tuple[Path, Path]:
    if output and raw_output:
        return Path(output), Path(raw_output)

    now = datetime.now()
    date_dir = now.strftime("%Y-%m-%d")
    timestamp = now.strftime("%Y%m%d-%H%M%S")
    base_name = _slug(topic)
    output_dir = Path("outputs") / date_dir

    default_output = output_dir / f"{base_name}-{suffix}-{timestamp}.md"
    default_raw_output = output_dir / f"{base_name}-raw-{timestamp}.json"

    return Path(output) if output else default_output, Path(raw_output) if raw_output else default_raw_output
