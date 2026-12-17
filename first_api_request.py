"""Lesson 1: request one Christmas observation from ACIS. Python standard library only."""

import argparse
import hashlib
import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ENDPOINT = "https://data.rcc-acis.org/StnData"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--station", default="KPHL", help="ACIS station identifier")
    parser.add_argument("--date", default="2009-12-25", type=date.fromisoformat)
    parser.add_argument("--preview", action="store_true", help="Show request without sending it")
    args = parser.parse_args()

    # The payload is our question. ACIS returns elements in this exact order.
    payload = {
        "sid": args.station,
        "sdate": args.date.isoformat(),
        "edate": args.date.isoformat(),
        "elems": ["snwd", "snow"],
        "meta": ["name", "state", "ll", "sids"],
        "output": "json",
    }
    print("POST", ENDPOINT)
    print(json.dumps(payload, indent=2))
    if args.preview:
        return 0

    # ACIS documents a form-encoded 'params' field containing the JSON payload.
    body = urlencode({"params": json.dumps(payload)}).encode("utf-8")
    request = Request(ENDPOINT, data=body, method="POST", headers={
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "application/json",
        "User-Agent": "MYDAF-WhiteChristmas-Learning/0.1",
    })
    try:
        with urlopen(request, timeout=30) as response:
            raw = response.read()
            status = response.status
    except HTTPError as error:
        print(f"HTTP {error.code}: the server rejected the request.", file=sys.stderr)
        return 1
    except (URLError, TimeoutError) as error:
        print(f"Network request failed: {error}", file=sys.stderr)
        print("No observation was downloaded. Check internet/DNS access and retry.", file=sys.stderr)
        return 1

    # Keep the original bytes, exact request, and retrieval details for reproducibility.
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = Path(__file__).resolve().parent / "data" / "raw" / stamp
    output.mkdir(parents=True, exist_ok=False)
    (output / "response.json").write_bytes(raw)
    (output / "request.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    (output / "manifest.json").write_text(json.dumps({
        "endpoint": ENDPOINT, "method": "POST", "http_status": status,
        "retrieved_utc": stamp, "response_sha256": hashlib.sha256(raw).hexdigest(),
        "units": {"snwd": "inches", "snow": "inches"},
    }, indent=2), encoding="utf-8")
    print(f"Saved original response to {output}")

    try:
        result = json.loads(raw)
    except (ValueError, UnicodeError):
        print("The response was not valid JSON. Original bytes retained for inspection.", file=sys.stderr)
        return 1
    if not isinstance(result, dict) or "error" in result:
        print(f"Unexpected response or API error: {result}", file=sys.stderr)
        return 1
    rows = result.get("data")
    if not isinstance(rows, list) or len(rows) != 1 or len(rows[0]) != 3:
        print("Unexpected observation layout; inspect response.json before proceeding.", file=sys.stderr)
        return 1
    observed_date, snow_depth, snowfall = rows[0]
    if observed_date != args.date.isoformat():
        print("Response date differs from requested date; inspect response.json.", file=sys.stderr)
        return 1
    print("Station metadata:", json.dumps(result.get("meta", {}), indent=2))
    print(f"Date: {observed_date}")
    print(f"Snow already on ground (inches): {snow_depth}")
    print(f"New snowfall for observation day (inches): {snowfall}")
    print("M means missing; T means trace. Neither should be blindly parsed as a number.")
    print("Observation-day timing must be reviewed before calling snowfall a calendar-day total.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
