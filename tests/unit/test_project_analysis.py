from datetime import datetime, timezone
from random import Random

from analytics.project_analysis import analyze_project
from synthetic.generator import generate_work_item


def test_analyze_project():
    rng = Random(42)
    created_at = datetime(2026, 1, 1, tzinfo=timezone.utc)

    item1, events1 = generate_work_item(
        rng, "TEST", 1, created_at, 2.0
    )

    item2, events2 = generate_work_item(
        rng, "TEST", 2, created_at, 2.0
    )

    item3, events3 = generate_work_item(
        rng, "TEST", 3, created_at, 2.0, completed=False
    )

    result = analyze_project(
        1, [item1, item2, item3], events1 + events2 + events3
    )

    assert result.project_id == 1
    assert result.sample_count == 2
    assert len(result.points) == 2
    assert result.p50 is not None
    assert result.p85 is not None
    assert result.p85 >= result.p50

    assert {point.key for point in result.points} == {
        "TEST-1", "TEST-2"
    }


def test_analyze_empty_project():
    result = analyze_project(1, [], [])

    assert result.sample_count == 0
    assert result.p50 is None
    assert result.p85 is None
    assert result.points == []