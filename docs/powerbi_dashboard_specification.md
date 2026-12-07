# Power BI Dashboard Specification — Retail Business EDA & Intelligence

## Objective and artifact

The report presents sales, time, geography, product, customer and data-quality analysis. The final artifact is `retail_analytics.pbix`.

The PBIX package contains six pages:

1. Overview
2. Trends
3. Geography
4. Products
5. Customers
6. Data Quality

## Data model

The model is built around `fact_transaction_line`, with four dimensions:

| Table | Role | Key |
|---|---|---|
| `fact_transaction_line` | Invoice-line fact | `fact_line_key` |
| `dim_date` | Date dimension | `date_key` |
| `dim_product` | Product dimension | `product_key` |
| `dim_customer` | Customer dimension | `customer_key` |
| `dim_country` | Country dimension | `country_key` |

The intended relationship pattern is one-to-many from each dimension to the fact, with single-direction filtering. Invoice number remains on the fact table. The RFM snapshot is related to customer identity; cohort retention is an aggregated monthly snapshot.

## Page specifications

### Overview
Sales KPIs, monthly sales trend, sales value by country, top merchandise products, category sales mix and narrative observations. The merchandise ranking excludes service/adjustment/test/voucher classifications; total sales retains all qualifying primary sales categories.

### Trends
Metric selection for sales value, invoice count and units; monthly trend; weekday comparison; weekday-by-hour heatmap. Invoice timestamps represent recorded invoice times, not browsing behaviour or store opening hours.

### Geography
Country performance table, market comparison bubble chart and country sales contribution. The comparison bubble chart excludes the United Kingdom to make smaller markets visible; the table retains the full country ranking.

### Products
Top merchandise products with sales value, invoice count and units; sales contribution by product category; review note for unusual high-volume concentration.

### Customers
Customer count and sales value by SQL RFM segment; cohort retention matrix; segment interpretation and methodology. RFM/cohort are full-period snapshots. The Python RFM extract uses a different segment taxonomy and is not the source for the final dashboard segment visuals.

### Data Quality
Primary versus deduplicated scenario; source-level quality signal counts; partial December windows; methodology, limitations and reporting decision. Quality signal counts may overlap.

## DAX and report features

The report includes measures for primary sales, deduplicated sales, units, distinct invoices, identified customers, average invoice value, duplicate revenue impact, merchandise contribution and related reporting metrics. It uses slicers, visual interactions, data labels, table data bars, conditional formatting and matrix heatmaps.

The report uses the native bottom page tabs. No top page-navigation bar is used. Drill-through and custom report-tooltip pages were intentionally deferred.

## Verification boundary

The PBIX package contains the six expected pages and was reviewed structurally. The project owner built and viewed the report in Power BI Desktop. A fresh refresh on another machine requires a configured MySQL connector, database and credentials.
