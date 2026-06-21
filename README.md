# East

East is a small-feature lab for personal research and product validation.

The project is designed so each feature can run independently. A feature should collect data, save raw evidence, and produce an output that can be reviewed later.

## Feature 1: Reddit Requirements Research

Goal: enter a topic, collect related Reddit posts and comments, then turn the evidence into a requirements analysis.

Current decision:

- Reddit API / PRAW is paused because the Reddit developer application is hard to approve.
- AI API inside this project is paused.
- Apify is used only for Reddit collection.
- The project outputs an evidence pack and raw JSON.
- I will read that evidence pack in this chat and write the Chinese requirements analysis for you.

## Install

Use Python 3.11 or newer.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
```

Copy the env example:

```powershell
Copy-Item .env.example .env
```

Fill in:

- `APIFY_TOKEN`: your Apify API token
- `APIFY_REDDIT_ACTOR_ID`: keep the default unless you want to switch actors

No `OPENAI_API_KEY` is needed.

## Usage

Generate an evidence pack:

```powershell
east reddit-requirements "AI note taking app" --max-posts 10 --max-comments 20
```

The command writes:

- `outputs/<topic>-evidence.md`: readable evidence pack for me to summarize
- `outputs/<topic>-raw.json`: structured raw data for debugging and reuse

You can also generate a simple local draft without any AI API:

```powershell
east reddit-requirements "AI note taking app" --analysis-mode extractive --max-posts 5 --max-comments 10
```

## Human-in-the-Loop Summary Workflow

1. Run the command above.
2. Tell me the topic and generated file path, or paste the evidence pack content.
3. I will write the Chinese requirements analysis in this chat.
4. If needed, we can save that summary back into `outputs/`.

## Project Structure

```text
src/east/
  analyzers/      # Evidence pack and local draft builders
  collectors/     # External data collectors
  features/       # Feature workflows
  cli.py          # CLI entry point
docs/
  ROADMAP.md      # Product and feature plan
tests/            # Unit tests
```

## References

- [Apify Python client quick start](https://docs.apify.com/api/client/python/docs/introduction/quick-start)
- [Apify Reddit Scraper Actor](https://apify.com/automation-lab/reddit-scraper)
