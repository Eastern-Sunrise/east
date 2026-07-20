from east.collectors.apify_reddit import _read_any_field, _read_field, normalize_apify_reddit_items


def test_normalize_apify_items_groups_comments_under_posts():
    bundle = normalize_apify_reddit_items(
        topic="test topic",
        source="test",
        max_posts=5,
        max_comments_per_post=2,
        items=[
            {
                "type": "post",
                "id": "p1",
                "title": "Need a better workflow",
                "selfText": "Current tools are hard to use.",
                "score": 12,
                "numComments": 2,
            },
            {
                "type": "comment",
                "id": "c1",
                "postId": "p1",
                "body": "I wish it had cleaner export.",
                "score": 4,
            },
        ],
    )

    assert bundle.topic == "test topic"
    assert len(bundle.posts) == 1
    assert bundle.posts[0].comments[0].body == "I wish it had cleaner export."


def test_read_field_supports_apify_run_objects():
    class RunObject:
        default_dataset_id = "dataset-123"

    assert _read_field({"defaultDatasetId": "dataset-abc"}, "defaultDatasetId") == "dataset-abc"
    assert _read_field(RunObject(), "default_dataset_id") == "dataset-123"
    assert (
        _read_any_field(RunObject(), "default_dataset_id", "defaultDatasetId")
        == "dataset-123"
    )
