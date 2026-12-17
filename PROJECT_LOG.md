# Project log

## 2026-12-17 - Scope and collection approach

- Selected Christmas snow cover near Philadelphia after exploring several unrelated ideas.
- Deferred Pennsylvania's unusual New Year's drops for a separate future project.
- Primary metric: frequency of >= 1 inch of natural snow on December 25.
- Distinguish snow depth from snowfall; neither should be casually substituted for the other.
- Initial plan: 1991-2020, 200-mile straight-line radius, >=25 valid Christmases per station.
  These remain provisional until actual coverage is inspected.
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
- No Git repository, commits, or remote have been created. This is a retrospective
  project log plus the first script, not a reconstructed commit history.
- First live ACIS request succeeded locally. Returned station metadata confirms Philadelphia International Airport. Christmas 2009 reported 8 inches of snow depth and 0.0 inches of new snowfall, matching the NWS historical reference.
