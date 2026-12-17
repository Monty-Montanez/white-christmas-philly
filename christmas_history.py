"""Lesson 2: collect Philadelphia Christmas observations for 1991-2025.

Uses only Python's standard library. Run this file beside first_api_request.py;
it is independent and does not change the first exercise.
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

ENDPOINT = "https://data.rcc-acis.org/StnData"
START_YEAR = 1991
END_YEAR = 2025
PAYLOAD = {
    "sid": "KPHL",
    "sdate": f"{START_YEAR}-01-01",
    "edate": f"{END_YEAR}-12-31",
    "elems": ["snwd", "snow"],  # Response columns follow this order; both are inches.
    "meta": ["name", "state", "ll", "sids"],
    "output": "json",
}


def parse_snow(raw):
    """Keep missing, trace, accumulated and invalid values distinct."""
    text = str(raw).strip() if raw is not None else ""
    if text == "M" or not text:
        return None, "missing"
    if text == "T":
        return None, "trace"  # Valid below-threshold observation, not an exact zero.
    if text.endswith("A"):
        return None, "accumulated_review"  # Do not assign multi-day snowfall to Christmas.
    try:
        value = float(text)
    except ValueError:
        return None, "invalid_review"
    if not math.isfinite(value) or value < 0:
        return None, "invalid_review"
    return value, "numeric"


def christmas_rows(result):
    """Select December 25; include an explicit missing row for every absent year."""
    if not isinstance(result, dict) or "error" in result:
        raise ValueError(f"API error or unexpected response: {result}")
    if not isinstance(result.get("meta"), dict):
        raise ValueError("Station metadata missing; inspect response before proceeding.")
    if not isinstance(result.get("data"), list) or not result["data"]:
        raise ValueError("API returned no daily records; inspect the station and request.")
    selected = {}
    for record in result["data"]:
        if not isinstance(record, list) or len(record) != 3:
            raise ValueError("Expected [date, snow depth, snowfall] in each daily row.")
        observed = date.fromisoformat(record[0])
        if not START_YEAR <= observed.year <= END_YEAR:
            raise ValueError(f"Unexpected date outside study window: {observed}")
        if (observed.month, observed.day) != (12, 25):
            continue
        if observed.year in selected:
            raise ValueError(f"Duplicate Christmas record: {observed}")
        selected[observed.year] = record

    output = []
    for year in range(START_YEAR, END_YEAR + 1):
        record = selected.get(year)
        depth_raw, snow_raw = record[1:] if record else ("M", "M")
        depth, depth_status = parse_snow(depth_raw)
        snowfall, snowfall_status = parse_snow(snow_raw)
        valid = depth_status in {"numeric", "trace"}
        white = depth >= 1.0 if depth_status == "numeric" else (False if valid else "")
        output.append({
            "station_requested": PAYLOAD["sid"], "date": f"{year}-12-25",
            "record_present": record is not None,
            "snow_depth_raw": depth_raw,
            "snow_depth_inches": depth if depth is not None else "",
            "snow_depth_status": depth_status,
            "snowfall_raw": snow_raw,
            "snowfall_inches": snowfall if snowfall is not None else "",
            "snowfall_status": snowfall_status,
            "white_christmas_ge_1_inch": white,
        })
    return output


def summarize(rows, metadata):
    valid = [r for r in rows if r["snow_depth_status"] in {"numeric", "trace"}]
    white = [r for r in valid if r["white_christmas_ge_1_inch"] is True]
    return {
        "station_requested": PAYLOAD["sid"], "station_metadata": metadata,
        "start_year": START_YEAR, "end_year": END_YEAR,
        "possible_christmases": END_YEAR - START_YEAR + 1,
        "valid_depth_readings": len(valid),
        "missing_depth_readings": sum(r["snow_depth_status"] == "missing" for r in rows),
        "depth_readings_needing_review": sum(r["snow_depth_status"].endswith("review") for r in rows),
        "white_christmases": len(white),
        "white_christmas_years": [int(r["date"][:4]) for r in white],
        "white_christmas_percent": round(100 * len(white) / len(valid), 2) if valid else None,
        "provisional_coverage_min_25": len(valid) >= 25,
        "definition": "Reported December 25 snow depth >= 1 inch; frequency among valid readings.",
        "timing_note": "Station observation time not yet reviewed; do not label all readings Christmas morning.",
        "interpretation": "Historical observed frequency, not a forecast or a smoothed NOAA normal probability.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true", help="Inspect request without sending it")
    args = parser.parse_args()
    print("POST", ENDPOINT, flush=True)
    print(json.dumps(PAYLOAD, indent=2), flush=True)
    if args.preview:
        return 0

    # Same API mechanics as lesson 1; the payload now asks for a date range.
    body = urlencode({"params": json.dumps(PAYLOAD)}).encode("utf-8")
    request = Request(ENDPOINT, data=body, method="POST", headers={
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "application/json", "User-Agent": "MYDAF-WhiteChristmas-Learning/0.2",
    })
    try:
        with urlopen(request, timeout=90) as response:
            raw = response.read()
            status = response.status
    except HTTPError as error:
        print(f"HTTP {error.code}: request rejected; no observations saved.", file=sys.stderr)
        return 1
    except (URLError, TimeoutError) as error:
        print(f"Network request failed: {error}\nNo observations downloaded.", file=sys.stderr)
        return 1

    root = Path(__file__).resolve().parent
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    raw_dir = root / "data" / "raw" / stamp
    raw_dir.mkdir(parents=True, exist_ok=False)
    (raw_dir / "request.json").write_text(json.dumps(PAYLOAD, indent=2), encoding="utf-8")
    (raw_dir / "response.json").write_bytes(raw)
    manifest = {
        "endpoint": ENDPOINT, "method": "POST", "http_status": status,
        "retrieved_utc": stamp, "response_sha256": hashlib.sha256(raw).hexdigest(),
        "units": {"snwd": "inches", "snow": "inches"},
    }
    (raw_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    try:
        result = json.loads(raw)
        rows = christmas_rows(result)
        summary = summarize(rows, result["meta"])
    except (ValueError, TypeError, KeyError) as error:
        print(f"Response validation failed: {error}\nOriginal response retained: {raw_dir}", file=sys.stderr)
        return 1

    processed_dir = root / "data" / "processed" / stamp
    processed_dir.mkdir(parents=True, exist_ok=False)
    csv_path = processed_dir / "philly_christmas_1991_2025.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary["source_response_sha256"] = manifest["response_sha256"]
    (processed_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("\nStation:", result["meta"].get("name", "UNKNOWN - review metadata"))
    print(f"Christmas rows: {len(rows)} (1991-2025)")
    print("Valid snow-depth readings:", summary["valid_depth_readings"])
    print("Missing snow-depth readings:", summary["missing_depth_readings"])
    print("Snow-depth readings needing review:", summary["depth_readings_needing_review"])
    print("White Christmases (>=1 inch):", summary["white_christmases"])
    percent = summary["white_christmas_percent"]
    print("Historical frequency:", f"{percent:.2f}%" if percent is not None else "unavailable")
    print("White Christmas years:", summary["white_christmas_years"])
    print("Meets provisional 25-reading minimum:", summary["provisional_coverage_min_25"])
    print("\nCSV:", csv_path)
    print("Original API response:", raw_dir / "response.json")
    print("\nMissing readings are excluded from the percentage; trace readings count below 1 inch.")
    print("Observation timing still needs review. Do not publish these as finalized map results yet.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
