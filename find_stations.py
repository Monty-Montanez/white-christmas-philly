"""Lesson 3: find ACIS snow-depth stations within 200 miles of central Philadelphia.

Metadata only: this script does not download weather observations or calculate odds.
Python standard library only. Leave the earlier scripts unchanged.
"""

import argparse
import csv
import hashlib
import json
import math
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ENDPOINT = "https://data.rcc-acis.org/StnMeta"
# City-center reference point, NOT the airport weather station's location.
PHILLY_LAT = 39.9526
PHILLY_LON = -75.1636
RADIUS_MILES = 200.0
EARTH_RADIUS_MILES = 3958.7613
START_YEAR, END_YEAR = 1991, 2025
MIN_VALID_CHRISTMASES = 25  # Provisional, as in the earlier lesson.


def distance_miles(latitude, longitude):
    """Haversine distance on a sphere; this is not a road distance."""
    lat1, lat2 = map(math.radians, (PHILLY_LAT, latitude))
    dlat = lat2 - lat1
    dlon = math.radians(longitude - PHILLY_LON)
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_MILES * math.asin(math.sqrt(min(1.0, max(0.0, a))))


def build_payload():
    # First ask for a rectangle enclosing the circle. Filter the circular radius locally.
    angular = RADIUS_MILES / EARTH_RADIUS_MILES
    dlat = math.degrees(angular)
    dlon = math.degrees(math.asin(math.sin(angular) / math.cos(math.radians(PHILLY_LAT))))
    return {
        "bbox": [PHILLY_LON - dlon, PHILLY_LAT - dlat,
                 PHILLY_LON + dlon, PHILLY_LAT + dlat],  # West, South, East, North
        "sdate": "1991-01-01", "edate": "2025-12-31",
        "elems": ["snwd"],  # Any snow-depth data in the window, not necessarily Christmas.
        "meta": ["uid", "name", "state", "ll", "elev", "sids", "valid_daterange"],
        "output": "json",
    }


def preferred_identifier(sids):
    """Keep an explicit ID type so ambiguous station names cannot be misinterpreted."""
    for code in ("6", "5", "2", "1", "10", "7", "8", "3", "4"):
        for sid in sids:
            parts = str(sid).rsplit(" ", 1)
            if len(parts) == 2 and parts[1] == code:
                return str(sid)
    return ""  # Do not silently choose an undocumented identifier type.


def potential_christmases(ranges):
    """Date span is only an upper bound on coverage, not a count of observations."""
    try:
        first, last = map(date.fromisoformat, ranges[0])
    except (ValueError, TypeError, IndexError):
        return "", "", ""
    count = sum(first <= date(year, 12, 25) <= last
                for year in range(START_YEAR, END_YEAR + 1))
    return first.isoformat(), last.isoformat(), count


def select_stations(result):
    if not isinstance(result, dict) or "error" in result:
        raise ValueError(f"Unexpected response or API error: {result}")
    metadata = result.get("meta")
    if not isinstance(metadata, list):
        raise ValueError("Expected a 'meta' list from StnMeta.")
    rows, issues, seen = [], [], set()
    outside = 0
    for station in metadata:
        if not isinstance(station, dict):
            raise ValueError("Station metadata entry is not an object.")
        uid = str(station.get("uid", "")).strip()
        name = station.get("name", "")
        try:
            longitude, latitude = map(float, station["ll"])
            if not (math.isfinite(longitude) and math.isfinite(latitude)
                    and -180 <= longitude <= 180 and -90 <= latitude <= 90):
                raise ValueError("Invalid coordinates")
        except (KeyError, ValueError, TypeError):
            issues.append({"uid": uid, "name": name, "reason": "missing_or_invalid_coordinates"})
            continue
        distance = distance_miles(latitude, longitude)
        if distance > RADIUS_MILES:
            outside += 1
            continue
        if not uid or uid == "None":
            issues.append({"uid": uid, "name": name, "reason": "missing_uid"})
            continue
        if uid in seen:
            raise ValueError(f"Duplicate unified station ID: {uid}; inspect raw metadata.")
        seen.add(uid)
        sids = station.get("sids", [])
        if not isinstance(sids, list):
            raise ValueError(f"Unexpected station identifier layout for {uid}.")
        sid = preferred_identifier(sids)
        first, last, possible = potential_christmases(station.get("valid_daterange", []))
        rows.append({
            "uid": uid, "station_id_for_request": sid, "name": name,
            "state": station.get("state", ""), "longitude": longitude, "latitude": latitude,
            "elevation_feet": station.get("elev", ""),
            "distance_from_philly_miles": round(distance, 2),
            "snow_depth_record_start": first, "snow_depth_record_end": last,
            "potential_christmases_in_date_span": possible,
            "span_could_allow_25_readings": possible >= MIN_VALID_CHRISTMASES if possible != "" else "",
            "has_supported_request_id": bool(sid), "all_station_ids": json.dumps(sids),
            "christmas_coverage_status": "not_checked",
        })
    # Use actual distance for selection; displayed rounded distances are for readability.
    rows.sort(key=lambda row: (row["distance_from_philly_miles"], row["uid"]))
    return rows, issues, outside


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true", help="Show request without sending it")
    args = parser.parse_args()
    payload = build_payload()
    print("POST", ENDPOINT, flush=True)
    print(json.dumps(payload, indent=2), flush=True)
    if args.preview:
        return 0
    request = Request(ENDPOINT, data=urlencode({"params": json.dumps(payload)}).encode(),
                      method="POST", headers={"Content-Type": "application/x-www-form-urlencoded",
                      "Accept": "application/json", "User-Agent": "MYDAF-WhiteChristmas-Learning/0.3"})
    try:
        with urlopen(request, timeout=90) as response:
            raw, status = response.read(), response.status
    except (HTTPError, URLError, TimeoutError) as error:
        print(f"Request failed: {error}\nNo station list downloaded.", file=sys.stderr)
        return 1
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    root = Path(__file__).resolve().parent / "data"
    raw_dir = root / "raw" / f"stations_{stamp}"
    raw_dir.mkdir(parents=True, exist_ok=False)
    (raw_dir / "request.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    (raw_dir / "response.json").write_bytes(raw)
    manifest = {"endpoint": ENDPOINT, "method": "POST", "retrieved_utc": stamp,
                "http_status": status, "response_sha256": hashlib.sha256(raw).hexdigest()}
    (raw_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    try:
        result = json.loads(raw)
        rows, issues, outside = select_stations(result)
    except (ValueError, TypeError) as error:
        print(f"Validation failed: {error}\nOriginal response: {raw_dir}", file=sys.stderr)
        return 1
    output = root / "processed" / f"stations_{stamp}"
    output.mkdir(parents=True, exist_ok=False)
    fields = ["uid", "station_id_for_request", "name", "state", "longitude", "latitude",
              "elevation_feet", "distance_from_philly_miles", "snow_depth_record_start",
              "snow_depth_record_end", "potential_christmases_in_date_span",
              "span_could_allow_25_readings", "has_supported_request_id", "all_station_ids",
              "christmas_coverage_status"]
    csv_path = output / "candidate_stations_200mi.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    summary = {**manifest, "returned_metadata_entries": len(result["meta"]),
               "within_200_miles": len(rows), "outside_circle": outside,
               "metadata_issues": issues,
               "span_could_allow_25_readings": sum(r["span_could_allow_25_readings"] is True for r in rows),
               "center": {"name": "central Philadelphia", "latitude": PHILLY_LAT, "longitude": PHILLY_LON},
               "distance_method": "spherical haversine, straight-line miles; not driving distance",
               "radius_miles": RADIUS_MILES, "study_years": [START_YEAR, END_YEAR],
               "note": "Candidates only. Date spans do not establish Christmas coverage."}
    (output / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\nStation metadata entries returned: {len(result['meta'])}")
    print(f"Candidates within 200 miles: {len(rows)}")
    print(f"Outside circular radius: {outside}")
    print(f"Metadata entries needing review: {len(issues)}")
    print(f"Date span could allow 25 Christmas readings: {summary['span_could_allow_25_readings']}")
    print("\nNearest 10 candidates:")
    for row in rows[:10]:
        print(f"  {row['name']} ({row['state']}): {row['distance_from_philly_miles']:.2f} miles")
    print("\nCSV:", csv_path)
    print("Original response:", raw_dir / "response.json")
    print("\nActual Christmas coverage is NOT checked yet. No regional observations downloaded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
