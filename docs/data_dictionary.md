# Data Dictionary

## Source dataset

**Online Retail II** — UCI Machine Learning Repository, DOI: https://doi.org/10.24432/C5CG6D.

The source CSV contains eight fields. The pipeline adds `SourceSheet` as lineage metadata.

| Field | Type | Meaning |
|---|---|---|
| `Invoice` | String | Invoice identifier; a `C` prefix indicates a cancellation signal |
| `StockCode` | String | Product/item identifier; normalized to uppercase by this project |
| `Description` | String | Product description; may be missing |
| `Quantity` | Numeric | Units on the invoice line; negative values are retained as quality/transaction signals |
| `InvoiceDate` | Datetime | Timestamp at which the invoice line was generated |
| `Price` | Decimal | Unit price in GBP |
| `Customer ID` | Nullable identifier | Customer identifier; missing values remain missing |
| `Country` | String | Country recorded for the customer |
| `SourceSheet` | String | Pipeline lineage field populated from the source filename or workbook sheet |

## Derived transaction fields

| Field | Definition |
|---|---|
| `CustomerID` | Numeric nullable form of `Customer ID` |
| `UnitPrice` | Numeric form of `Price` |
| `LineValue` | `Quantity × UnitPrice`; sales value, not profit |
| `IsCancellationInvoice` | Invoice identifier starts with `C`, case-insensitive |
| `IsNegativeQuantity` | Quantity is below zero |
| `IsZeroQuantity` | Quantity equals zero |
| `IsNegativePrice` | Unit price is below zero |
| `IsZeroPrice` | Unit price equals zero |
| `HasValidDate` | Invoice date parsed successfully |
| `HasValidProductCode` | Normalized stock code is non-null and non-empty |
| `IsUnidentifiedCustomer` | Customer ID is missing |
| `IsExactDuplicate` | Subsequent exact copy across the eight source business fields after standardization |
| `IsPositiveSalesLine` | Meets primary positive-sales inclusion rules; duplicates retained |
| `IsPositiveSalesLineDeduplicated` | Meets primary rules and is not a subsequent exact duplicate |
| `ProductCategory` | Analyst-defined reporting category |
| `InvoiceDateDate` | Date-only representation |
| `YearMonth` | Calendar month in `YYYY-MM` format |
| `Quarter`, `Year`, `Month` | Derived calendar fields |
| `DayOfWeek`, `Hour` | Invoice timestamp attributes |

## MySQL model

`fact_transaction_line` stores one source invoice line and its measures/quality flags. The fact references:
- `dim_date`
- `dim_product`
- `dim_customer`
- `dim_country`

Invoice number remains a degenerate dimension on the fact table. Unknown/missing dimension members use stable keys.

## Metric definitions

- **Sales value:** sum of `LineValue` for the selected population.
- **Units:** sum of positive quantity in the selected population.
- **Invoices:** distinct invoice identifiers.
- **Identified customers:** distinct non-null customer IDs.
- **Average invoice value:** sales value divided by distinct invoice count within the selected grouping.
- **Sales share:** group sales value divided by primary sales value unless explicitly labelled otherwise.
- **Duplicate sensitivity:** primary duplicate-inclusive result compared with the deduplicated scenario.
- **Cohort retention:** customers in a cohort with a purchase in a later calendar month divided by the original cohort size.
- **RFM:** quintile-based recency, frequency and monetary scores for identified customers.

## Interpretation notes

- Sales value is not profit or margin.
- Cancellation flags do not confirm refunds.
- Exact duplicate flags do not establish that a source row is erroneous.
- Missing customer IDs are not imputed.
- Product categories are analyst-defined.
- Customer and cohort metrics describe observed data only.
