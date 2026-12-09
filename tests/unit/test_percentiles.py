import pytest

from analytics.percentiles import calculate_percentile


def test_median():
    values = [1.0, 3.0, 5.0, 7.0, 9.0]

    assert calculate_percentile(values, 50) == pytest.approx(5.0)


def test_p85():
    values = [1.0, 2.0, 3.0, 4.0, 5.0]

    assert calculate_percentile(values, 85) == pytest.approx(4.4)


def test_empty_dataset():
    assert calculate_percentile([], 85) is None


def test_single_value():
    assert calculate_percentile([5.0], 85) == pytest.approx(5.0)


def test_unsorted_values():
    values = [9.0, 1.0, 5.0, 3.0, 7.0]

    assert calculate_percentile(values, 50) == pytest.approx(5.0)