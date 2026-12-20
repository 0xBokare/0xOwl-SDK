"""Summarize reviewed local Bowl diagnostic exports without a browser connection."""

from typing import Any


def _object(value: object) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("Expected a report object")
    return value


def summarize_report(report: object) -> dict[str, int | None]:
    """Return aggregate counts only. Missing sections produce None."""
    root = _object(report)
    if (
        root.get("format") != "bowl-diagnostics"
        or type(root.get("version")) is not int
        or root["version"] != 1
    ):
        raise ValueError("Unsupported Bowl diagnostic format")
    sections = _object(root.get("sections"))

    def field(group: str, key: str, limit: int | None = None) -> int | None:
        section = _object(sections.get(group, {}))
        if key not in section:
            return None
        value = section[key]
        if limit is not None:
            if not isinstance(value, list) or len(value) > limit:
                raise ValueError("Invalid series")
            return len(value)
        if type(value) is not int or not 0 <= value <= 9007199254740991:
            raise ValueError("Invalid count")
        return int(value)

    return {
        "requests": field("network", "requests"),
        "failures": field("network", "failures"),
        "transferredBytes": field("network", "transferredBytes"),
        "samples": field("performance", "samples", 60),
        "events": field("timeline", "events", 200),
        "scanned": field("accessibility", "scanned"),
    }
