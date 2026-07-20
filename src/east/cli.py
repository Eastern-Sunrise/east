from __future__ import annotations

import argparse
import sys

from east.features.reddit_requirements import run_reddit_requirements


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="east")
    subparsers = parser.add_subparsers(dest="command", required=True)

    reddit = subparsers.add_parser(
        "reddit-requirements",
        help="Search Reddit discussions and turn them into a requirements analysis.",
    )
    reddit.add_argument("topic", help="Topic to search on Reddit.")
    reddit.add_argument("--max-posts", type=int, default=10)
    reddit.add_argument("--max-comments", type=int, default=20)
    reddit.add_argument("--subreddit", default=None)
    reddit.add_argument(
        "--sort",
        choices=["hot", "new", "top", "rising", "relevance"],
        default="relevance",
    )
    reddit.add_argument(
        "--time-filter",
        choices=["hour", "day", "week", "month", "year", "all"],
        default="year",
    )
    reddit.add_argument(
        "--analysis-mode",
        choices=["evidence", "extractive"],
        default="evidence",
    )
    reddit.add_argument("--output", default=None)
    reddit.add_argument("--raw-output", default=None)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "reddit-requirements":
            output_path, raw_output_path = run_reddit_requirements(
                topic=args.topic,
                max_posts=args.max_posts,
                max_comments=args.max_comments,
                subreddit=args.subreddit,
                sort=args.sort,
                time_filter=args.time_filter,
                analysis_mode=args.analysis_mode,
                output=args.output,
                raw_output=args.raw_output,
            )
            print(f"Markdown output: {output_path}")
            print(f"Raw data: {raw_output_path}")
            return 0
    except Exception as exc:
        print(f"east: {exc}", file=sys.stderr)
        return 1

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
