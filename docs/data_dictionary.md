# Data Dictionary

## Source fields

| Field | Type | Definition |
|---|---|---|
| Invoice | Text | Invoice identifier; values beginning with `C` are cancellation-related signals |
| StockCode | Text | Source product/service identifier |
| Description | Text | Source description; may be missing |
| Quantity | Integer | Units on the invoice line; may be negative for cancellation-related records |
| InvoiceDate | Date/time | Timestamp of the invoice line |
| Price | Decimal | Source unit price |
| Customer ID | Nullable integer | Customer identifier; missing values are retained |
| Country | Text | Country recorded for the invoice |
| SourceSheet | Text | Original worksheet name, added during ingestion |

## Derived transaction fields

| Field | Definition |
|---|---|
| CustomerID | Normalised nullable customer identifier |
| UnitPrice | Numeric form of source `Price` |
| LineValue | `Quantity × UnitPrice`; not profit |
| IsCancellationInvoice | Invoice identifier starts with `C` |
| IsNegativeQuantity | Quantity below zero |
| IsZeroQuantity | Quantity equals zero |
| IsNegativePrice | Unit price below zero |
| IsZeroPrice | Unit price equals zero |
| HasValidDate | Invoice date parsed successfully |
| HasValidProductCode | Stock code is non-null and non-empty |
| IsUnidentifiedCustomer | Customer ID is missing |
| IsExactDuplicate | Subsequent exact copy of the eight source business fields |
| IsPositiveSalesLine | Meets primary positive-sales inclusion rule; duplicates retained |
| IsPositiveSalesLineDeduplicated | Meets primary rule and is not a subsequent exact duplicate |
| ProductCategory | Rule-based product reporting category |
| InvoiceDateDate | Date-only value |
| YearMonth | Calendar month in `YYYY-MM` form |
| Quarter | Calendar quarter |
| Year / Month / DayOfWeek / Hour | Date-part fields |

## MySQL fact columns

`fact_transaction_line` stores the source staging row key, invoice number, dimension keys, invoice timestamp, quantity, unit price, line value, duplicate/cancellation/quality flags, the two sales inclusion flags, and source sheet.

## Metric definitions

- **Sales value:** sum of line value for the selected sales population.
- **Units:** sum of positive quantity for the selected sales population.
- **Invoice count:** distinct invoice identifiers.
- **Identified customers:** distinct non-null customer IDs.
- **Average invoice value:** sales value divided by distinct invoice count within the grouping.
- **Revenue share:** group sales value divided by total primary sales value unless explicitly labelled merchandise share.
- **Cancellation signal value:** signed line value among cancellation-prefix and/or negative-quantity rows; not confirmed refunds.
