# East Roadmap

## Product Direction

East is a personal automation toolbox for research, product discovery, and small repeatable workflows.

Every feature should follow three rules:

1. It can run independently.
2. It saves raw evidence for review.
3. Its collectors, analyzers, and output formats can be replaced later.

## Phase 1: Reddit Requirements Research

Input a topic, collect Reddit discussions, and generate a requirements analysis.

### Current MVP

- Use Apify Reddit Scraper to search a topic.
- Collect top posts and comments.
- Normalize the result into one JSON structure.
- Generate a Markdown evidence pack.
- Keep AI API calls outside the project for now.
- Let Codex summarize the evidence in the chat.
- Keep a local extractive draft mode for quick checks.

### Output Shape

The final requirements analysis should contain:

- Topic conclusion
- User segments and use cases
- Frequent pain points
- Current workarounds and substitutes
- MVP feature suggestions
- Risks, anti-requirements, and open validation questions
- Representative evidence links

## Phase 2: Platform Basics

- Add a local web UI or dashboard.
- Add task history.
- Export Markdown, JSON, and CSV.
- Support multiple collectors: Apify, Reddit API, search engines, forums.
- Support optional analyzer adapters later: local model, OpenAI-compatible API, Claude-compatible API.

## Phase 3: More Small Features

- Competitor review analysis from App Store, Product Hunt, G2, Reddit.
- Topic radar for recurring keyword monitoring.
- Content research pack generation.
- User feedback clustering from CSV or Excel.
- PRD draft generation from research evidence.
