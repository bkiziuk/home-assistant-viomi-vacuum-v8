"""Tests for Viomi protocol input and response parsing."""

import unittest

from custom_components.viomi_vacuum_v8.protocol import (
    parse_command_params,
    parse_device_properties,
)


class TestProtocolParsing(unittest.TestCase):
    def test_parses_template_values_without_evaluating_code(self):
        self.assertEqual(parse_command_params(["[1, 'two']"]), [1, "two"])
        self.assertEqual(parse_command_params(["42"]), [42])
        with self.assertRaises(ValueError):
            parse_command_params(["[__import__('os').getcwd()]"])

    def test_maps_valid_properties_and_rejects_short_responses(self):
        self.assertEqual(
            parse_device_properties(
                [3, 50], ["run_state", "battery"], {"charge": "battery"}
            ),
            {"run_state": 3, "battery": 50, "charge": 50},
        )
        with self.assertRaises(ValueError):
            parse_device_properties([3], ["run_state", "battery"], {})


if __name__ == "__main__":
    unittest.main()
