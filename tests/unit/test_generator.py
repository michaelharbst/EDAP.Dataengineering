from datetime import datetime, timezone
from random import Random       
from synthetic.generator import generate_duration, generate_project, generate_work_item


def test_generate_duration_is_positive() -> None:
    rng = Random(42)

    duration = generate_duration(rng, median=4.0, sigma=0.5)

    assert duration > 0

def test_generate_work_item() -> None:
    rng = Random(42)
    created_at = datetime(2026, 1, 1, tzinfo=timezone.utc)

    work_item, events = generate_work_item(
        rng, project_key="HEALTHY", item_number=1,
        created_at=created_at, review_median=1.0
    )

    assert work_item.jira_issue_key == "HEALTHY-1"
    assert work_item.created_at == created_at
    assert work_item.status_name == "Done"
    assert work_item.resolved_at is not None

    assert len(events) == 3
    assert [event.to_value for event in events] == [
        "In Progress", "In Review", "Done"
    ]

    assert created_at < events[0].changed_at < events[1].changed_at < events[2].changed_at
    assert work_item.resolved_at == events[-1].changed_at

def test_generate_work_item_skipping_review() -> None:
    created_at = datetime(2026, 1, 1, tzinfo=timezone.utc)

    work_item, events = generate_work_item(
        Random(42), "HEALTHY", 1, created_at,
        review_median=1.0, skip_review=True
    )

    assert work_item.status_name == "Done"
    assert [event.to_value for event in events] == ["In Progress", "Done"]

def test_generate_open_work_item() -> None:
    created_at = datetime(2026, 1, 1, tzinfo=timezone.utc)

    work_item, events = generate_work_item(
        Random(42), "HEALTHY", 1, created_at,
        review_median=1.0, completed=False
    )

    assert work_item.status_name == "In Progress"
    assert work_item.resolved_at is None
    assert work_item.resolution_name is None
    assert len(events) == 1

def test_generate_project() -> None:
    project, work_items, events = generate_project(
        project_key="HEALTHY", project_name="Healthy Team",
        item_count=100, review_median=1.0,
        open_probability=0.1, skip_review_probability=0.05, seed=42
    )

    assert project.jira_project_key == "HEALTHY"
    assert len(work_items) == 100
    assert len({item.jira_issue_id for item in work_items}) == 100
    assert all(item.jira_project_id == "HEALTHY" for item in work_items)
    assert all(event.jira_issue_id in {item.jira_issue_id for item in work_items}
               for event in events)
    assert any(item.resolved_at is None for item in work_items)
    assert any(item.resolved_at is not None for item in work_items)