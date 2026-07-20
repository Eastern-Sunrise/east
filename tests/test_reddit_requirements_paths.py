import re
from pathlib import Path

from east.features.reddit_requirements import _output_paths


def test_output_paths_use_date_folder_and_timestamped_names():
    output_path, raw_output_path = _output_paths(
        topic="Google Search",
        suffix="evidence",
        output=None,
        raw_output=None,
    )

    assert re.match(
        r"outputs[/\\]\d{4}-\d{2}-\d{2}[/\\]google-search-evidence-\d{8}-\d{6}\.md$",
        str(output_path),
    )
    assert re.match(
        r"outputs[/\\]\d{4}-\d{2}-\d{2}[/\\]google-search-raw-\d{8}-\d{6}\.json$",
        str(raw_output_path),
    )


def test_output_paths_keep_explicit_overrides():
    output_path, raw_output_path = _output_paths(
        topic="Google Search",
        suffix="evidence",
        output="custom/evidence.md",
        raw_output="custom/raw.json",
    )

    assert output_path == Path("custom/evidence.md")
    assert raw_output_path == Path("custom/raw.json")
