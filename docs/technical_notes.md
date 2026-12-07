# Technical Notes — Release 3.2

## Processing rules

- Source grain: one product line per invoice.
- Both source worksheets are combined after adding `SourceSheet` lineage.
- Primary sales includes non-cancellation invoices with positive quantity and unit price, valid dates and non-empty stock codes.
- Exact duplicates are flagged and retained in primary sales.
- Deduplicated sensitivity excludes subsequent exact copies across the eight source business fields.
- `LineValue = Quantity × UnitPrice`; this is sales value, not profit.
- Cancellation-prefix invoices and negative quantities are signals, not confirmed refunds.
- Missing Customer IDs remain in sales analysis but are excluded from identified-customer segmentation.
- Product taxonomy is a transparent, rule-based reporting classification.
- High-quantity candidates are review records, not automatic deletions.

## Python pipeline

`src/retail_analysis.py` reads the UCI workbook and generates profile, audit and aggregate outputs. Full row-level gzip exports are opt-in with `--export-detail`.

The Python RFM extract uses its own quintile scoring and segment labels. The final Power BI Customers page uses the SQL-generated RFM snapshot with a different segment taxonomy. These outputs are not interchangeable.

## MySQL model

MySQL 8 scripts create a staging table, one invoice-line fact table, and date, product, customer and country dimensions. The date dimension is a continuous calendar from 1 December 2009 through 9 December 2011 (739 dates) plus an unknown member. SQL RFM recency uses timestamp-level elapsed whole days and deterministic tie-breakers.

## Power BI

`retail_analytics.pbix` contains six pages: Overview, Trends, Geography, Products, Customers and Data Quality. The report uses DAX measures for primary sales, deduplicated sensitivity, units, invoices, identified customers, average invoice value and duplicate impact. It includes slicers, visual interactions, conditional formatting and weekday/hour and cohort matrices.

The customer page uses SQL RFM and cohort snapshots. Drill-through pages and custom report-tooltip pages were deliberately deferred and are not part of this release.

## Known reconciliation item

The Python merchandise aggregate and MySQL/Power BI product ranking differ for `WHITE HANGING HEART T-LIGHT HOLDER`. See `validation_status.md`. Overall primary totals reconcile; the product-level difference remains open.

## Environment boundary

The Python tests and release checks pass. The project owner reports successful local execution of MySQL build/validation and completion of the Power BI report. This package review did not independently run the owner's local MySQL instance or Power BI Desktop.
