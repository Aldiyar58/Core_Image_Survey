"""Explicit conversions of cell text. Source strings are never overwritten."""
import re

NOT_REPORTED = {"not reported", "note reported", "n/a", "n\\a"}
_NUMBER = re.compile(r"-?\d+([.,]\d+)?([eE]-?\d+)?")


def missing_kind(text: str) -> str | None:
    """'blank', 'not_reported' or None when the cell holds a value."""
    value = str(text).strip()
    if not value:
        return "blank"
    return "not_reported" if value.lower() in NOT_REPORTED else None


def number(text: str) -> float:
    """A single number with decimal comma or point; anything else is NaN, never 0."""
    value = str(text).strip()
    if not _NUMBER.fullmatch(value):
        return float("nan")
    return float(value.replace(",", "."))


def split_list(text: str, separator: str) -> list[str]:
    if missing_kind(text):
        return []
    return [part.strip() for part in str(text).split(separator) if part.strip()]


def split_ratio(text: str) -> tuple[float, float, float] | None:
    """'70/20/10' -> (70, 20, 10) when the three parts add up to 100."""
    parts = [number(p) for p in str(text).split("/")]
    if len(parts) != 3 or not abs(sum(parts) - 100) < 0.5:
        return None
    return parts[0], parts[1], parts[2]
