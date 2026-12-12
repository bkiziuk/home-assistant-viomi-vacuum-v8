"""Helpers for reading Viomi room IDs from schedule responses."""


def parse_viomi_room_schedules(schedules):
    """Extract room IDs/names from Viomi's inactive midnight schedules."""
    if not isinstance(schedules, list):
        return []

    rooms = {}
    for schedule in schedules:
        if not isinstance(schedule, str):
            continue

        fields = schedule.split("_")
        if len(fields) < 12 or fields[1] != "0" or fields[3] != "0" or fields[4] != "0":
            continue

        try:
            room_count = int(fields[11])
        except ValueError:
            continue

        for index in range(min(room_count, (len(fields) - 12) // 2)):
            segment_id, name = fields[12 + index * 2 : 14 + index * 2]
            if segment_id.isdigit():
                rooms[segment_id] = name or f"Room {segment_id}"

    return sorted(rooms.items(), key=lambda room: int(room[0]))


def viomi_segment_clean_params(mode, segment_ids):
    """Build set_mode_withroom parameters for selected rooms."""
    return [mode, 1, len(segment_ids), *segment_ids]
