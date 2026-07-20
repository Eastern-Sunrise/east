from east.analyzers.ai_requirements import EvidencePackAnalyzer, ExtractiveRequirementsAnalyzer
from east.models import RedditComment, RedditPost, RedditResearchBundle


def test_extractive_analyzer_creates_markdown_summary():
    bundle = RedditResearchBundle(
        topic="AI notes",
        source="unit-test",
        raw_item_count=2,
        posts=[
            RedditPost(
                id="p1",
                title="I need better meeting notes",
                body="The hard part is finding action items after calls.",
                comments=[
                    RedditComment(
                        id="c1",
                        post_id="p1",
                        body="I wish every tool could export clean tasks.",
                    )
                ],
            )
        ],
    )

    markdown = ExtractiveRequirementsAnalyzer().analyze(bundle)

    assert "# AI notes" in markdown
    assert "MVP" in markdown
    assert "I wish every tool could export clean tasks." in markdown


def test_evidence_pack_analyzer_creates_api_free_pack():
    bundle = RedditResearchBundle(
        topic="AI notes",
        source="unit-test",
        raw_item_count=1,
        posts=[
            RedditPost(
                id="p1",
                title="I need better meeting notes",
                body="The hard part is finding action items after calls.",
            )
        ],
    )

    markdown = EvidencePackAnalyzer().analyze(bundle)

    assert "# Evidence pack: AI notes" in markdown
    assert "without calling any model API" in markdown
    assert "I need better meeting notes" in markdown
