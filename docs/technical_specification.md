# Technical Specification — Retail Business EDA & Intelligence

## 1. Purpose

An exploration-first business analytics project built on UCI Online Retail II. The system ingests invoice-line records, profiles data quality, creates transparent analytical flags, produces business analysis outputs, stores the transaction model in MySQL 8 and presents results through a six-page Power BI report.

## 2. Source and grain

- Source: UCI Online Retail II workbook, two worksheets covering December 2009 through 9 December 2011.
- Dataset page: https://archive.ics.uci.edu/dataset/502/online+retail+ii
- Source grain: one product line within an invoice; an invoice can contain multiple rows.
- Raw rows: 1,067,371.
- Required source fields: Invoice, StockCode, Description, Quantity, InvoiceDate, Price, Customer ID, Country.
- `SourceSheet` is added during ingestion for lineage.

## 3. Analytical measures

`LineValue = Quantity × UnitPrice`. It represents recorded line sales value, not profit, margin, cash collected or net revenue after confirmed refunds.

The primary positive-sales population includes rows where invoice does not begin with `C`, quantity and unit price are positive, invoice date parses successfully and stock code is non-empty.

Exact duplicates are flagged and retained in the primary population. A second scenario excludes subsequent exact copies across the eight source business fields. Duplicate detection does not prove a repeated row is erroneous.

## 4. Verified analytical baseline

| Measure | Primary | Deduplicated sensitivity |
|---|---:|---:|
| Sales lines | 1,041,670 | 1,007,913 |
| Sales value | 20,972,594.568 | 20,476,260.448 |
| Units | 11,420,305 | 11,205,148 |
| Distinct invoices | 40,077 | 40,077 |
| Identified customers | 5,878 | 5,878 |

The primary population retains 33,757 duplicate-flagged positive-sales rows. The sales-value difference between scenarios is 496,334.120.

## 5. Product taxonomy

`ProductCategory` is a rule-based analytical label, not a source field. Values are `merchandise`, `administrative_or_adjustment`, `shipping_or_service`, `test_or_sample` and `gift_voucher`. The mapping is in `src/retail_analysis.py`. The merchandise-only ranking excludes non-merchandise categories; total primary sales retains them for reconciliation.

## 6. Customer analysis

Customer-level outputs exclude records without a Customer ID. Missing IDs are not combined into a synthetic customer. RFM uses recency, distinct invoice frequency and recorded monetary value. Cohort retention uses first observed purchase month. These are descriptive measures, not lifetime value or intent.

The final Power BI customer page uses the SQL-generated RFM snapshot. The Python pipeline's RFM output uses a different segment taxonomy; see `docs/validation_status.md`.

## 7. Cancellation and anomaly handling

Cancellation invoice prefixes and negative quantities are retained as separate signals. They are not confirmed refunds or returns. High-quantity records are a review queue; no transaction is deleted automatically.

## 8. Database design

MySQL uses a staging table, four dimensions (`dim_date`, `dim_customer`, `dim_country`, `dim_product`) and one transaction-line fact table. The fact table retains all source rows and flags for primary and deduplicated populations. See `docs/architecture.md` and `sql/`.

## 9. Power BI report

The included `retail_analytics.pbix` contains six pages: Overview, Trends, Geography, Products, Customers and Data Quality. The report uses the MySQL model, DAX measures, slicers, visual interactions, tables, bar/line/bubble charts and conditional-formatting matrices. The page-by-page specification is in `docs/powerbi_dashboard_specification.md`.

Drill-through pages and custom report-tooltip pages were intentionally deferred and are not included in this release.

## 10. Non-goals and limitations

- No profit or margin analysis: product costs are absent.
- No inventory, fulfilment, delivery, marketing, demographics or causal analysis.
- No predictive ML model: the project is exploration-first.
- December 2009, December 2010 and December 2011 have shortened observed windows.
- Product classifications are provisional rules and should be reviewed before operational use.
- One product-level aggregate discrepancy and different Python/SQL RFM taxonomies are documented in `docs/validation_status.md`.

## Date dimension coverage

The MySQL date dimension is a continuous daily calendar from 1 December 2009 through 9 December 2011 (739 dates), plus an unknown member. It carries month-level first/last observed positive-sales dates and a calendar-boundary flag. The flag means positive sales are observed on the first and last calendar days; it does not prove every intervening day contains transactions.
