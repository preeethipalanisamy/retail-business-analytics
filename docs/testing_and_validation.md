# Testing and Validation Record

## Automated Python tests

The package review executed the test suite:

```text
18 passed
```

Tests cover transformation rules, duplicate handling, cancellation exclusions, baseline reconciliation, monthly observation windows, SQL asset structure, MySQL load-field order, reference DAX measures and relational-model cross-check assets.

## Release-level checks

The package review executed:

```text
Release checks passed
```

The release check validates core audit counts, primary/deduplicated metrics, duplicate sensitivity, December observation endpoints, load validation report presence, SQLite cross-check status, required SQL acceptance assertions and Power BI monthly extract presence.

## Relational cross-check

`reports/relational_model_crosscheck.json` records PASS for an independent SQLite model populated from the full MySQL load CSV. It reproduces the primary/deduplicated totals, matches all 25 monthly aggregates and reports zero orphan dimension keys. This does not validate MySQL-specific syntax or server behaviour.

## MySQL and Power BI owner execution

The project owner reports successful MySQL build, views, analysis and acceptance assertions in MySQL 8. The owner also built and reviewed the six-page PBIX in Power BI Desktop. The PBIX was inspected structurally and contains the six expected pages.

The review environment did not independently connect to the owner's local MySQL server or refresh the PBIX.

## Known reconciliation items

The Python merchandise aggregate and final MySQL/Power BI product ranking differ for `WHITE HANGING HEART T-LIGHT HOLDER`; see `validation_status.md`. The Python and SQL RFM implementations also use different segment taxonomies. Neither difference has been silently reconciled.

## Acceptance baseline

- Source/staging/fact rows: 1,067,371.
- Primary sales lines: 1,041,670.
- Primary sales value: 20,972,594.568 (tolerance 0.001).
- Primary units: 11,420,305.
- Primary invoices: 40,077.
- Identified customers: 5,878.
- Deduplicated lines: 1,007,913.
- Deduplicated sales value: 20,476,260.448 (tolerance 0.001).
- Exact duplicate rows flagged: 34,335.
- Positive-sales duplicate rows: 33,757.
- Date dimension: 739 continuous dates plus unknown member.
- Monthly periods: 25; 16 full-boundary and 9 partial-boundary months.
