# UWG V0.29 — Mission recentering construction pass

## Status

`IMPLEMENTED`: UWG now has a native, persisted typed G3 representation builder for source-grounded relations, quantity mentions, units, equation strings, conditions, temporal and spatial mentions, operation candidates, method candidates, and explicitly typed states and transformations. Components keep proposition IDs, source IDs, locators, and candidate epistemic status. Missing components remain explicitly absent.

`TESTED_PASS`: focused representation and synthesis tests passed (4 tests). Full regression in the repository's locked `.venv` passed: **227 passed, 1 skipped, 0 failed**.

`TESTED_PASS`: candidate graph reconstruction check passed: every persisted typed representation resolves to its stored semantic propositions and source records. SQLite reports `integrity_check=ok`.

`PARTIAL`: independent scientific validation, unit normalization, equation dimensional checking, and complete scientific state-transition models remain unimplemented unless explicit typed evidence and validators are available.

`RELEASE=HOLD`; `FREEZE=HOLD`; no reset, merge, or push.

## Acquisition and knowledge construction

- 12 distinct domains have completed at least one source job: mathematics, physics, chemistry, biology, ecology, earth sciences, astronomy, computer science, linguistics, history, geography, and human sciences.
- 12 completed source jobs across the primary and biology/ecology supplement campaigns contributed **551 candidate propositions**. Raw source text was processed transiently and was not persisted by these campaigns.
- Per source, UWG constructed G1/G2 candidates, G3 structures, typed world representations, and native summaries when there were sufficient persisted propositions. The biology and ecology supplements produced 26 and 7 propositions respectively in the dependency-enabled runtime.
- Two large USGS source attempts remain recorded as blocked in the original campaign. Separate official NASA and NOAA source jobs supply the biology/ecology supplement; the original blocked attempts were not rewritten.
- No cross-domain identity deduplication, source deletion, or scientific truth promotion was performed.

## Persisted evidence

See [machine-readable pass evidence](UWG_MISSION_RECENTERING_BUILD_PASS_2026-12-03.json), [primary campaign](../domain_acquisition_2026-12-03.json), [dependency-enabled biology/ecology supplement](../domain_acquisition_biology_ecology_dependency_enabled_2026-12-03.json), and [persistent V0.29 queue](../HISTORICAL_ADAPTATION_QUEUE_V0.29.json).

The live candidate metrics at verification were **101,557 nodes**, **52,202 relations**, **14 typed world representations**, **1,208,946,688 bytes**, with SQLite integrity `ok`. These values are candidate-state measurements, not release claims.

## Source basis

Acquisition used selected official informational pages: [NASA Biosphere research](https://science.nasa.gov/earth-science/research/biosphere/) and [NOAA ecosystem science](https://oceanservice.noaa.gov/facts/ecosci.html). Their source statements remain attributed candidates in UWG; the campaign did not independently verify them.

## Architecture boundary

UWG owns the shared source-grounded world graph, typed representations, provenance, and transformation primitives. Brody and other Obsidia engines retain their cognitive responsibilities. This pass adds UWG infrastructure and compatibility-facing records; it does not reconstruct or claim complete recovery of donor engines.

## Next construction work

- Improve representation of units, equations, temporal/spatial frames, conditions, exceptions, and explicitly sourced states where the source structures support it.
- Continue authorized acquisition beyond hydrology and beyond this selected 12-domain source set.
- Connect domain-specific knowledge to encountered scientific problems and resume those problems after acquisition.
- Continue canonical consumer/reference integration without deleting historical or candidate records.
- Refresh the broader consolidated report set after the remaining construction pass.
