# Data Lineage and Transformation Rules

1. Read the two source workbook worksheets and require the eight expected columns.
2. Append `SourceSheet` before combining the worksheets.
3. Normalise text fields, parse invoice date, quantity, price, and customer ID.
4. Calculate `LineValue = Quantity × UnitPrice`.
5. Derive cancellation, negative/zero quantity, negative/zero price, date validity, product-code validity, and unidentified-customer flags.
6. Mark subsequent exact duplicates across the eight source business fields. Preserve all raw rows.
7. Derive `IsPositiveSalesLine` using non-cancellation invoice, positive quantity, positive unit price, valid date and non-empty stock code.
8. Derive `IsPositiveSalesLineDeduplicated` by applying the same rule and excluding subsequent exact duplicates.
9. Apply transparent rule-based `ProductCategory` labels. Keep the mapping in source control.
10. Generate aggregate outputs for sales, products, categories, countries, customers, RFM, cohorts, cancellation signals and time patterns.
11. Load all source lines into MySQL staging, build dimensions and fact, then expose primary and deduplicated views.
12. Connect Power BI to the star schema; use explicit DAX measures for the primary and sensitivity scenarios.

## Reconciliation points

- Source row count to staging row count.
- Staging row count to fact row count.
- Primary sales row count, revenue, units, invoices and identified customers.
- Deduplicated sensitivity row count, revenue and units.
- Duplicate row counts at source and within primary sales.
- Fact-to-dimension referential integrity.
- Power BI primary sales measures against `v_sales_primary`.
