# Release Notes

## Release 3.1 — database and reporting hardening

- Added a streaming preflight validator for the full MySQL load CSV; verified 1,067,371 rows, 21 columns, binary flags, key counts, text lengths and numeric ranges.
- Changed missing-value export to empty fields and explicit `NULLIF` conversion in MySQL staging, avoiding ambiguity around `\\N` with the CSV escape character.
- Added fail-fast MySQL acceptance assertions for row counts, analytical totals, duplicate sensitivity and dimension-key integrity.
- Added first/last observed dates and boundary-span flags to monthly Python and Power BI outputs; documented all three shortened December observation windows.
- Added regression coverage for monthly observation windows.
- Added a full-load SQLite relational-model cross-check; all key metrics reconciled and no orphan dimension keys were found. MySQL execution remains separately unverified.
- Corrected the Power BI identified-customer measure to count nonzero customer keys from the filtered fact table rather than the entire customer dimension.
- Added merchandise sales and duplicate-line DAX measures.

## Release 3.0

- Optimised the Python aggregation workflow using observed categorical groupings.
- Made full million-row detail exports opt-in; aggregate outputs are the default.
- Added low-compression-level gzip for optional detail outputs.
- Added MySQL 8 staging, star-schema, load, view, analysis and validation scripts.
- Added a complete MySQL load-file generator and a 1,067,371-row local CSV export.
- Added Power BI aggregate extracts, relationship specification, DAX measures and dashboard design.
- Added technical specification, architecture, data dictionary, lineage, analytical report, execution/troubleshooting handbook, testing record and interview handbook.
- Added release-level acceptance tests.
- Preserved the primary duplicate-inclusive scenario and the deduplicated sensitivity scenario.

## Release 2.0 baseline retained

- Duplicate-inclusive primary sales definition.
- Exact duplicate flags and deduplicated sensitivity.
- Rule-based product classification.
- High-quantity review queue.

## Release 3.2

- Changed MySQL date dimension generation to a continuous calendar from the first to last valid source date.
- Added month-level observed date boundaries and an explicit calendar-boundary coverage flag.
- Updated monthly SQL view and Power BI comparison measures to qualify partial observation windows.
- Aligned SQL RFM recency with timestamp-level elapsed whole days and added deterministic NTILE tie-breakers.
- Added documentation clarifying that calendar-boundary coverage does not prove every intervening day is represented.
