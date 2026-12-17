"""Synthetic geographic/metadata checks, not actual station records."""
import unittest
from find_stations import (PHILLY_LAT, PHILLY_LON, build_payload, distance_miles,
                           potential_christmases, preferred_identifier, select_stations)


class StationFinderTests(unittest.TestCase):
    def station(self, **updates):
        item = {"uid": 1, "name": "SYNTHETIC", "ll": [PHILLY_LON, PHILLY_LAT],
                "sids": ["TEST 5"], "valid_daterange": [["1991-01-01", "2025-12-31"]]}
        item.update(updates)
        return item

    def test_center_and_known_latitude_distance(self):
        self.assertAlmostEqual(distance_miles(PHILLY_LAT, PHILLY_LON), 0)
        self.assertAlmostEqual(distance_miles(PHILLY_LAT + 1, PHILLY_LON), 69.09, places=1)

    def test_bbox_order_and_snwd_only(self):
        payload = build_payload()
        west, south, east, north = payload["bbox"]
        self.assertTrue(west < PHILLY_LON < east)
        self.assertTrue(south < PHILLY_LAT < north)
        self.assertEqual(payload["elems"], ["snwd"])

    def test_circle_removes_rectangle_corner(self):
        west, south, east, north = build_payload()["bbox"]
        rows, issues, outside = select_stations({"meta": [self.station(),
            self.station(uid=2, ll=[east, north])]})
        self.assertEqual(len(rows), 1)
        self.assertEqual(outside, 1)
        self.assertEqual(issues, [])

    def test_span_counts_christmas_dates_not_calendar_years(self):
        self.assertEqual(potential_christmases([["1991-12-26", "2025-12-24"]])[2], 33)
        self.assertEqual(potential_christmases([["1991-01-01", "2025-12-31"]])[2], 35)
        self.assertEqual(potential_christmases([]), ("", "", ""))

    def test_identifier_and_colocated_stations(self):
        self.assertEqual(preferred_identifier(["KPHL 5", "USW00013739 6"]), "USW00013739 6")
        rows, _, _ = select_stations({"meta": [self.station(), self.station(uid=2)]})
        self.assertEqual(len(rows), 2)  # Nearby stations are not automatically duplicates.
        with self.assertRaises(ValueError):
            select_stations({"meta": [self.station(), self.station()]})

    def test_bad_coordinates_are_reported(self):
        rows, issues, _ = select_stations({"meta": [self.station(ll=[None, None])]})
        self.assertFalse(rows)
        self.assertEqual(len(issues), 1)


if __name__ == "__main__":
    unittest.main()
