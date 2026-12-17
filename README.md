# MYDAF: Finding a White Christmas

Working question: where near Philadelphia does historical Christmas snow cover become more frequent?

## Lesson 1: one API request

An API lets Python ask a data service a structured question and receive structured data.
This first script requests Philadelphia's Christmas 2009 snow depth and snowfall from
the Regional Climate Centers' Applied Climate Information System (ACIS).
It uses Python 3.10+ and needs no third-party packages or API key.

```powershell
python first_api_request.py --preview
python first_api_request.py
```

On this computer, the normal Python launcher is not configured. The installed interpreter can be invoked directly:

```powershell
& 'C:\Users\dasha\AppData\Local\Programs\Python\Python313\python.exe' .\first_api_request.py
```

Run from the folder containing the script, or pass the script's full path.
The script saves the exact request, original response, retrieval timestamp and SHA-256
under `data/raw/`. Repeated runs create separate snapshots. No sample observations are invented.

## What to inspect

1. **Endpoint:** `https://data.rcc-acis.org/StnData` is the destination.
2. **Method:** POST sends our request parameters in the request body.
3. **Payload:** `sid` chooses the station; dates choose the period; `elems` chooses fields.
4. **Response:** JSON has metadata and daily rows; elements follow request order.
5. **Units:** ACIS `snwd` and `snow` are inches, unlike GHCN-Daily raw files (millimeters).
6. **Missing/trace:** `M` is missing and `T` is trace; preserve their distinction.

We request 2009 as a historical cross-check, not as representative of typical Christmas weather.
Inspect returned station metadata before accepting the station identity.

## Next lessons

- Add observation times/flags and inspect their returned structure.
- Request 1991-2020 and retain December 25 observations.
- Count valid Christmas readings; calculate frequency of depth >= 1 inch.
- Discover nearby stations and apply a 200-mile straight-line radius.
- Provisionally require 25 valid Christmases out of 30 and review coverage by decade.
- Export station points and histories for the map. Routing comes later.

Snow depth is a station observation, not guaranteed to be a standardized Christmas-morning
measurement across all stations. Snowfall often refers to an observation period rather
than midnight-to-midnight. Review observation timing before publishing those labels.
Historical frequency is not a forecast, and our observed-frequency calculation is not
necessarily identical to NOAA's smoothed climate-normal probabilities.

## References

- ACIS documentation: https://docs.rcc-acis.org/acisws/
- ACIS query builder: https://builder.rcc-acis.org/
- NOAA GHCN-Daily: https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily
- NWS Philly Christmas cross-check (1951-2015): https://www.weather.gov/media/phi/reports/KPHLDEC25.pdf

## Assistance and status

Initial script and documentation were AI-assisted. Monty's intended role includes
understanding requests, reviewing assumptions and checking returned data against sources.
See PROJECT_LOG.md for decisions, corrections and execution status.
