from statistics import quantiles


def calculate_percentile(
        values: list[float],
        percentile: int
) -> float | None:

    if not 0 <= percentile <= 100:
        raise ValueError("Percentile must be between 0 and 100.")

    if not values:
        return None

    if percentile == 0:
        return min(values)

    if percentile == 100:
        return max(values)

    if len(values) == 1:
        return values[0]

    return quantiles(
        values, n=100, method="inclusive"
    )[percentile - 1]