"""Synthetic tests of analysis rules; these are not weather observations."""

import unittest

from christmas_history import christmas_rows, parse_snow, summarize


class ChristmasHistoryTests(unittest.TestCase):
    def test_missing_trace_and_accumulations_stay_distinct(self):
        self.assertEqual(parse_snow("M"), (None, "missing"))
        self.assertEqual(parse_snow("T"), (None, "trace"))
        self.assertEqual(parse_snow("2.0A"), (None, "accumulated_review"))
        self.assertEqual(parse_snow("nan"), (None, "invalid_review"))
        self.assertEqual(parse_snow("-9999"), (None, "invalid_review"))

    def test_only_christmas_and_missing_years_are_explicit(self):
        rows = christmas_rows({"meta": {}, "data": [
            ["1991-12-24", "9", "9"], ["1991-12-25", "0", "0"],
        ]})
        self.assertEqual(len(rows), 35)
        self.assertEqual(rows[0]["snow_depth_inches"], 0)
        self.assertFalse(rows[1]["record_present"])
        self.assertEqual(rows[1]["white_christmas_ge_1_inch"], "")

    def test_denominator_uses_valid_depth_and_includes_trace(self):
        rows = christmas_rows({"meta": {}, "data": [
            ["1991-12-25", "1", "0"],
            ["1992-12-25", "T", "0"],
            ["1993-12-25", "M", "8"],
            ["1994-12-25", "0.9", "5"],
            ["1995-12-25", "2A", "0"],
        ]})
        summary = summarize(rows, {})
        self.assertEqual(summary["valid_depth_readings"], 3)
        self.assertEqual(summary["white_christmases"], 1)
        self.assertEqual(summary["white_christmas_percent"], 33.33)
        self.assertEqual(summary["white_christmas_years"], [1991])
        self.assertEqual(summary["missing_depth_readings"], 31)
        self.assertEqual(summary["depth_readings_needing_review"], 1)

    def test_all_missing_is_unavailable_not_zero_percent(self):
        rows = christmas_rows({"meta": {}, "data": [["1991-12-25", "M", "M"]]})
        self.assertIsNone(summarize(rows, {})["white_christmas_percent"])

    def test_duplicate_and_api_errors_stop_processing(self):
        record = ["1991-12-25", "1", "0"]
        with self.assertRaises(ValueError):
            christmas_rows({"meta": {}, "data": [record, record]})
        with self.assertRaises(ValueError):
            christmas_rows({"error": "Unknown station"})
        with self.assertRaises(ValueError):
            christmas_rows({"meta": {}, "data": []})


if __name__ == "__main__":
    unittest.main()
