"""Checks for Viomi room schedule parsing."""

import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from custom_components.viomi_vacuum_v8.segments import (
    parse_viomi_room_schedules,
    viomi_segment_clean_params,
)


class TestViomiRoomSchedules(unittest.TestCase):
    def test_reads_rooms_from_inactive_midnight_schedule(self):
        response = ["1_0_32_0_0_0_1_1_11_0_1594139992_2_11_Lounge_13_Kitchen"]
        self.assertEqual(
            parse_viomi_room_schedules(response),
            [("11", "Lounge"), ("13", "Kitchen")],
        )

    def test_ignores_other_and_malformed_schedules(self):
        response = [
            "1_1_32_0_0_0_1_1_11_0_1594139992_1_11_Room",
            "not_a_schedule",
            "1_0_32_0_0_0_1_1_11_0_1594139992_1_bad_Room",
        ]
        self.assertEqual(parse_viomi_room_schedules(response), [])

    def test_builds_viomi_segment_command_parameters(self):
        self.assertEqual(viomi_segment_clean_params(2, [12]), [2, 1, 1, 12])


if __name__ == "__main__":
    unittest.main()
