# Project log

## 2026-12-17 - Scope and collection approach

- Selected Christmas snow cover near Philadelphia after exploring several unrelated ideas.
- Deferred Pennsylvania's unusual New Year's drops for a separate future project.
- Primary metric: frequency of >= 1 inch of natural snow on December 25.
- Distinguish snow depth from snowfall; neither should be casually substituted for the other.
- Initial plan was 1991-2020. Superseded below by Monty's 1991-2025 scope decision.
  The 200-mile straight-line radius and >=25 valid Christmases remain provisional
  until actual coverage is inspected.
- Correction: earlier Philly figures used different periods (1951-2015 versus 1991-2020).
  Do not compare station percentages from different periods as if they were equivalent.
- Regional estimates for the Poconos need station-level verification before use.
- Initial collection option was direct GHCN-Daily station files.
- Monty asked to learn APIs; shifted the first learning step to an ACIS POST request.
  ACIS returns snow in inches; raw GHCN-Daily snow values are millimeters.
- First exercise intentionally requests one date/station rather than hiding the process
  inside a fully automated regional collector.
- Standard `python` and `py` commands did not provide a usable interpreter.
  Found Python 3.13.2 at the installed Python313 path.
- Shell internet access failed with DNS resolution errors during the NOAA download check.
  This is an execution/environment limitation, not evidence of absent observations.
- No historical observations have yet been collected successfully in this workspace.
- Validation: Python syntax compilation and request preview passed. The live ACIS
  request also failed with DNS error 11001; API response parsing remains unverified
  against a live response. The script correctly reports failure instead of creating data.
- At initial delivery no Git repository or commits had been created in this workspace.
  Monty subsequently reported making the first commit in his own repository.

## 2026-12-17 - First live response and fixed scope

- Monty ran lesson 1 locally and pasted the API response. Returned metadata identifies
  PHILADELPHIA INTL AP; December 25, 2009 has 8 inches depth and 0.0 inches snowfall.
  This matches the NWS historical cross-check. The assistant's DNS failure did not
  prevent Monty's local request. Raw response files remain on Monty's computer.
- Monty explicitly chose **1991-2025**, 35 possible Christmases, instead of adding
  earlier periods or trend analysis. Use the same window for every station.
- Kept first_api_request.py intact and added christmas_history.py as lesson 2.
- Lesson 2 fetches daily records once, selects December 25 locally, retains raw
  responses and exports a 35-row CSV with missing dates explicit.
- Missing readings are excluded from the frequency denominator. Trace depth is a
  valid below-threshold observation. Accumulated/invalid values require review.
- Keep snow depth and new snowfall separate; inspect station observation times
  before using Christmas-morning or calendar-day snowfall labels.
- Next commit checkpoint: successful lesson 2 run and inspection of station,
  35-row output, missing values, denominator and a known-year cross-check.
- AI assisted with code and documentation. Live validation of lesson 2 is pending
  Monty's run; offline checks are not evidence of actual observed frequencies.
- Lesson 2 validation: request preview and five synthetic unit tests passed, covering
  date filtering, explicit missing years, denominator/threshold rules, trace and
  accumulated values, invalid values, duplicate records and API errors.

### Station discovery

- Added `find_stations.py` to query ACIS station metadata.
- Filtered candidates to 200 straight-line miles from central Philly.
- Kept the study window at 1991–2025.
- Station record spans do not establish actual Christmas coverage.
- Six offline tests passed; live validation remains pending.
- Live collection succeeded: 35/35 valid Christmas snow-depth readings.
ACIS identifies 1995, 1998 and 2009 as meeting the 1-inch threshold:
3/35, or 8.57%.
- The 1995 value conflicts with an older NWS summary table.

### Station discovery: successful live run

- ACIS returned 3,391 station metadata entries.
- The 200-mile filter retained 2,668 candidates and excluded 723.
- No metadata issues were detected by the script.
- Of the candidates, 270 have record spans that could contain
  at least 25 Christmas observations.
- Actual Christmas coverage remains unverified.
- Retained similarly named stations separately pending ID review.
Retained the ACIS observation unchanged and flagged the discrepancy
for source/observation-time review.
- Processed all 270 candidate stations with zero failures.
- 152 stations meet the provisional 25-of-35 coverage minimum.
- Retained the other 118 stations in the audit results.
- Confirmed cached responses are reused on subsequent runs.
- Noticed several high snow-cover frequencies at stations with
  insufficient coverage; retained the cutoff pending review.
- Observation timing and the Philadelphia 1995 source discrepancy
  remain unresolved.
- Reviewed 270 station summaries against 9,450 Christmas records.
- Recalculated valid-reading counts, white-Christmas counts,
  percentages, and coverage eligibility; found no mismatches.
- Of 152 qualified stations, 27 have all 35 Christmas readings.
- Binghamton Airport had the highest frequency among qualified
  stations: 23 of 35 Christmases, or 65.71%.
- Galeton recorded 19 of 35, or 54.29%, with complete coverage.
- Laporte recorded 17 of 31, or 54.84%.
- Missing years sometimes occur in consecutive blocks rather than
  being scattered. Rock Hill, for example, lacks nine Christmas
  readings from 2015 onward.
- Passing the coverage threshold does not guarantee that stations
  represent identical sets of years. Retained this limitation.

### Cartography in ArcGIS Pro

- Imported station coordinates using XY Table To Point:
  longitude as X, latitude as Y, and WGS 1984 (EPSG:4326).
- Filtered the map to the 152 stations with at least 25 valid
  Christmas snow-depth readings.
- Used graduated colors to represent historical snow-cover frequency:
  0–10%, >10–25%, >25–50%, and >50%.
- Created and imported a custom SVG snowflake marker.
- Kept symbol sizes consistent so color represents frequency.
- Styled state polygons and the map background with a navy winter
  palette and added subdued geographic reference labels.
- Retained the existing state-boundary geometry rather than adding
  coastline-processing work.

### Label experiments and layout decisions

- Tested station callouts for Philadelphia Airport, Binghamton,
  Laporte, and Galeton.
- Encountered dropped digits in formatted Arcade labels.
  Verified that the attribute table contained the correct values.
- Switched to direct numeric concatenation and rounding rather
  than the earlier number-format expressions.
- Ultimately removed the statistical callouts because they competed
  with the map. Kept geographic labels for orientation.
- Tested different snowflake sizes and adjusted them in the layout.
- Used a portrait layout with a two-line headline, percentage legend,
  north arrow, scale bar, and a short definition and coverage note.
- Retained the basemap provider's lake naming.
- Deferred additional rankings, routes, and interactive features
  to keep the finished output focused on the Python project.

### Final map export

- Exported the static map as `PhillyWhiteXmas.webp`.
- Final title: “Dreaming of a White Christmas?”
- Study window remains 1991–2025.
- White Christmas means at least 1 inch of reported snow depth
  on December 25.
- Percentages use valid readings, excluding missing observations;
  trace readings count as below the 1-inch threshold.
- The map displays historical observed frequencies, not a forecast.
- Observation-time review and the Philadelphia 1995 discrepancy
  remain unresolved; no source values were manually overwritten.

### Project outcome and assistance

- Built a Python workflow covering API requests, station discovery,
  geographic filtering, resumable downloads, data validation,
  coverage screening, and CSV exports.
- Sixteen offline tests passed across the history, station-finder,
  and batch-collector scripts.
- Used AI assistance for code drafting, debugging, test development,
  and cartographic guidance.
- Ran the API requests locally, inspected outputs, maintained Git
  commits, and created the final cartography in ArcGIS Pro.
- The static map is the finished visual output. Interactive mapping
  remains a possible future extension.

  ### Repository presentation

- Added `PhillyWhiteXmas.png` to the repository.
- Embedded the finished map in the README.
- Kept raw API downloads excluded from Git.
