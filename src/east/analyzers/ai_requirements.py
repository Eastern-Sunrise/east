from __future__ import annotations

import re
from collections import Counter

from east.models import RedditPost, RedditResearchBundle


class EvidencePackAnalyzer:
    def analyze(self, bundle: RedditResearchBundle) -> str:
        posts = bundle.posts
        comments = [comment for post in posts for comment in post.comments]

        lines = [
            f"# Evidence pack: {bundle.topic}",
            "",
            "## Scope",
            f"- Source: {bundle.source}",
            f"- Posts: {len(posts)}",
            f"- Comments: {len(comments)}",
            f"- Raw records: {bundle.raw_item_count}",
            "",
            "## How to use this file",
            "- Paste this Markdown or the raw JSON into the chat.",
            "- I will turn it into a Chinese requirements analysis without calling any model API from this project.",
            "",
            "## Posts and comments",
        ]

        for index, post in enumerate(posts, start=1):
            lines.append(_format_post(index, post))

        return "\n\n".join(lines).strip() + "\n"


class ExtractiveRequirementsAnalyzer:
    def analyze(self, bundle: RedditResearchBundle) -> str:
        posts = bundle.posts
        comments = [comment for post in posts for comment in post.comments]
        pain_sentences = _select_sentences(posts, limit=8)
        top_terms = _top_terms(posts)

        lines = [
            f"# {bundle.topic} 需求分析（抽取式草稿）",
            "",
            "## 研究范围",
            f"- 数据源：{bundle.source}",
            f"- 帖子数：{len(posts)}",
            f"- 评论数：{len(comments)}",
            f"- 原始记录数：{bundle.raw_item_count}",
            "",
            "## 初步结论",
            f"- 这个主题的讨论集中在：{', '.join(top_terms) if top_terms else '暂未形成明显关键词'}。",
            "- 以下结论由规则抽取生成，适合用于检查抓取结果；正式需求分析建议切换到 AI 模式。",
            "",
            "## 可能的高频痛点",
        ]

        if pain_sentences:
            lines.extend(f"- {sentence}" for sentence in pain_sentences)
        else:
            lines.append("- 暂未抽取到明显痛点句，需要增加帖子或评论数量。")

        lines.extend(
            [
                "",
                "## MVP 功能假设",
                "- 搜集并聚合该主题下的真实用户讨论。",
                "- 按痛点、场景、替代方案和购买/使用阻力进行归类。",
                "- 为每条需求保留原始帖子或评论链接，便于回看证据。",
                "",
                "## 代表性帖子",
            ]
        )
        for post in posts[:5]:
            url = f" ({post.url})" if post.url else ""
            lines.append(f"- {post.title}{url}")

        return "\n".join(lines).strip() + "\n"


def format_research_corpus(bundle: RedditResearchBundle, max_chars: int = 40_000) -> str:
    chunks: list[str] = [
        f"Topic: {bundle.topic}",
        f"Source: {bundle.source}",
        f"Posts: {len(bundle.posts)}",
    ]

    for index, post in enumerate(bundle.posts, start=1):
        chunks.append(_format_post(index, post))

    corpus = "\n\n".join(chunks)
    if len(corpus) <= max_chars:
        return corpus
    return corpus[:max_chars] + "\n\n[TRUNCATED]"


def _format_post(index: int, post: RedditPost) -> str:
    comment_lines = []
    for comment in post.comments[:10]:
        body = _squash(comment.body)
        if body:
            comment_lines.append(f"  - comment by {comment.author or 'unknown'}: {body}")

    parts = [
        f"## Post {index}: {post.title}",
        f"subreddit: {post.subreddit or 'unknown'}",
        f"score: {post.score}, comments: {post.comment_count}",
        f"url: {post.url or 'unknown'}",
        f"body: {_squash(post.body)}",
    ]
    if comment_lines:
        parts.append("comments:\n" + "\n".join(comment_lines))
    return "\n".join(parts)


def _select_sentences(posts: list[RedditPost], limit: int) -> list[str]:
    markers = (
        "need",
        "wish",
        "want",
        "problem",
        "issue",
        "hard",
        "difficult",
        "annoy",
        "frustrat",
        "can't",
        "cannot",
        "should",
        "would love",
    )
    candidates: list[str] = []
    for post in posts:
        texts = [post.title, post.body, *(comment.body for comment in post.comments)]
        for text in texts:
            for sentence in re.split(r"(?<=[.!?])\s+", _squash(text)):
                lowered = sentence.lower()
                if 30 <= len(sentence) <= 240 and any(marker in lowered for marker in markers):
                    candidates.append(sentence)
    return candidates[:limit]


def _top_terms(posts: list[RedditPost], limit: int = 8) -> list[str]:
    stop_words = {
        "about",
        "after",
        "again",
        "could",
        "from",
        "have",
        "just",
        "like",
        "more",
        "need",
        "that",
        "this",
        "what",
        "when",
        "with",
        "would",
        "your",
    }
    words: list[str] = []
    for post in posts:
        texts = [post.title, post.body, *(comment.body for comment in post.comments)]
        for text in texts:
            words.extend(
                word
                for word in re.findall(r"[A-Za-z][A-Za-z0-9_-]{3,}", text.lower())
                if word not in stop_words
            )
    return [word for word, _ in Counter(words).most_common(limit)]


def _squash(text: str | None) -> str:
    return re.sub(r"\s+", " ", text or "").strip()
