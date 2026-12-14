"""Helpers for Viomi consumable usage values."""

CONSUMABLES = {
    "main_brush": "Main brush",
    "side_brush": "Side brush",
    "filter": "Filter",
    "mop": "Mop",
}


def consumable_readings_hours(status) -> dict[str, float]:
    """Convert python-miio usage and estimated remaining durations to hours."""
    readings = {}
    for key in CONSUMABLES:
        readings[f"{key}_used"] = getattr(status, key).total_seconds() / 3600
        readings[f"{key}_remaining"] = max(
            0, getattr(status, f"{key}_left").total_seconds() / 3600
        )
    return readings
