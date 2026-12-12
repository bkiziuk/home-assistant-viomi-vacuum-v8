"""Checks for Viomi consumable usage conversion."""

from datetime import timedelta
from types import SimpleNamespace
import unittest

from custom_components.viomi_vacuum_v8.consumables import consumable_readings_hours


class TestConsumableUsage(unittest.TestCase):
    def test_converts_device_durations_to_hours(self):
        status = SimpleNamespace(
            main_brush=timedelta(hours=17),
            main_brush_left=timedelta(hours=343),
            side_brush=timedelta(hours=17),
            side_brush_left=timedelta(hours=163),
            filter=timedelta(hours=17),
            filter_left=timedelta(hours=163),
            mop=timedelta(hours=17),
            mop_left=timedelta(hours=163),
        )
        self.assertEqual(
            consumable_readings_hours(status),
            {
                "main_brush_used": 17,
                "main_brush_remaining": 343,
                "side_brush_used": 17,
                "side_brush_remaining": 163,
                "filter_used": 17,
                "filter_remaining": 163,
                "mop_used": 17,
                "mop_remaining": 163,
            },
        )

    def test_clamps_negative_remaining_life_to_zero(self):
        status = SimpleNamespace(
            main_brush=timedelta(hours=400),
            main_brush_left=timedelta(hours=-40),
            side_brush=timedelta(hours=17),
            side_brush_left=timedelta(hours=163),
            filter=timedelta(hours=17),
            filter_left=timedelta(hours=163),
            mop=timedelta(hours=17),
            mop_left=timedelta(hours=163),
        )
        self.assertEqual(consumable_readings_hours(status)["main_brush_remaining"], 0)

    def test_rejects_incomplete_device_status(self):
        with self.assertRaises(AttributeError):
            consumable_readings_hours(SimpleNamespace())


if __name__ == "__main__":
    unittest.main()
