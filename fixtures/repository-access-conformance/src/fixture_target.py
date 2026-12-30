"""Synthetic source target for EIS repository-access conformance exercises."""


def add_values(left: int, right: int) -> int:
    """Return the arithmetic sum of two integer inputs."""
    return left + right


def normalize_label(value: str) -> str:
    """Trim surrounding whitespace and normalize a label to lowercase."""
    return value.strip().lower()


def classify_count(value: int) -> str:
    """Classify a non-negative count; reject negative values."""
    if value < 0:
        raise ValueError("count must be non-negative")
    if value == 0:
        return "empty"
    return "non-empty"
