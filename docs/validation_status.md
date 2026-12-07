# Release 3.2 — Validation Status

## Automated checks executed during package review

- Python test suite: **18 passed**.
- Release-level report check: **Release checks passed**.
- Audit baseline and duplicate sensitivity match the expected primary/deduplicated metrics.
- Monthly outputs contain 25 periods and the expected December observation endpoints.
- MySQL load preflight report records 1,067,371 rows and 21 columns.
- Independent SQLite relational-model cross-check: PASS; 1,067,371 fact rows, zero orphan dimension keys, 25/25 monthly aggregates matched.

## MySQL and Power BI owner verification

The project owner reports successful local execution of the MySQL build, views, analysis, validation and acceptance assertions. Reported acceptance values match the Release 3.2 baseline.

The project owner also built and reviewed the Power BI report in Power BI Desktop. The PBIX package was inspected and contains the six expected pages: Overview, Trends, Geography, Products, Customers and Data Quality.

This package review did not independently connect to the owner's local MySQL server or refresh the PBIX in Power BI Desktop. A fresh machine requires source data, a local database build and valid connector credentials.

## Release 3.2 baseline

| Metric | Expected |
|---|---:|
| Raw rows | 1,067,371 |
| Fact rows | 1,067,371 |
| Primary sales lines | 1,041,670 |
| Primary sales value | 20,972,594.568 |
| Primary units | 11,420,305 |
| Primary invoices | 40,077 |
| Identified customers | 5,878 |
| Deduplicated sales lines | 1,007,913 |
| Deduplicated sales value | 20,476,260.448 |
| Exact duplicate rows flagged | 34,335 |
| Positive-sales duplicate rows | 33,757 |
| Duplicate sales-value impact | 496,334.120 |
| Continuous calendar dates | 739 |
| Date rows including unknown member | 740 |
| Monthly periods | 25 |
| Full boundary months | 16 |
| Partial boundary months | 9 |

## Known reconciliation items

### Product-level difference

The Python-generated merchandise aggregate records `WHITE HANGING HEART T-LIGHT HOLDER` at 262,931.16, 5,356 invoices and 96,086 units. The final MySQL/Power BI result supplied during review records 266,923.55, 5,455 invoices and 96,683 units. Overall primary totals reconcile, but this product-level difference remains unresolved. Both outputs are preserved.

### RFM implementation differences

The Python RFM extract uses its own quintile rules and segment labels. The final Power BI Customers page uses the SQL-generated six-segment snapshot: Champions, Hibernating, Loyal Customers, At Risk, Potential Loyalists and Others. These outputs are not interchangeable.

## Interpretation guardrails

- Sales value is not profit or margin.
- Duplicate flags are review evidence, not proof of error.
- Cancellation signals are not confirmed refunds.
- Missing customer IDs are excluded from customer segmentation.
- Product categories are analyst-defined and provisional.
- High-quantity candidates are not automatically deleted.
- All three December windows are partial.
- Boundary coverage does not prove every intervening date contains transactions.
- RFM/cohort outputs are descriptive, not predictive.
