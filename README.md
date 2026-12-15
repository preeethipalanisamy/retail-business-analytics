# Retail Business Analytics | Online Retail II

**Retail performance, customer behaviour and data-quality analysis using Python, SQL, MySQL 8 and Power BI.**

![Python](https://img.shields.io/badge/Python-Analysis-blue)
![SQL](https://img.shields.io/badge/SQL-MySQL%208-orange)
![Power%20BI](https://img.shields.io/badge/Power%20BI-DAX-yellow)
![Dataset](https://img.shields.io/badge/Source%20records-1.07M-informational)

## Project overview

This project examines historical online-retail transactions to evaluate sales performance, product and market contribution, customer purchasing patterns and the effect of data-quality decisions on reported results.

The analysis covers **1,067,371 invoice-line records** from December 2009 to December 2011. The work combines reproducible Python data preparation, MySQL analytical modelling and a six-page Power BI report.

The central analytical decision concerns repeated transaction lines. The primary reporting population retains duplicate-flagged records, while a separate deduplicated sensitivity population quantifies the effect of excluding subsequent exact copies. This makes the reporting impact visible rather than silently changing the source population.

## Power BI dashboard

The six report pages provide complementary views of retail performance, customer behaviour and source-data quality.

| Executive Overview | Trends |
|---|---|
| ![Executive Overview](assets/dashboard/overview.png) | ![Trends](assets/dashboard/trends.png) |

| Geography | Products |
|---|---|
| ![Geography](assets/dashboard/geography.png) | ![Products](assets/dashboard/products.png) |

| Customers | Data Quality |
|---|---|
| ![Customers](assets/dashboard/customers.png) | ![Data Quality](assets/dashboard/data_quality.png) |

## Executive results

| Measure | Result |
|---|---:|
| Source invoice-line records | 1,067,371 |
| Primary positive-sales lines | 1,041,670 |
| Primary sales value | £20,972,594.57 |
| Units sold | 11,420,305 |
| Distinct invoices | 40,077 |
| Identified customers | 5,878 |
| United Kingdom share of primary sales | 85.21% |
| Sales-value difference: primary vs deduplicated | £496,334.12 |

**Sales value** is calculated as quantity multiplied by unit price. It is not profit, margin or cash collected.

## Business questions

- How reliable is the transaction population, and how materially do data-quality decisions affect reported sales?
- What are the monthly sales patterns and comparable-period movements?
- Which countries and merchandise products contribute most to sales?
- How concentrated is sales value among identified customers?
- What do purchase frequency, RFM segments and monthly cohorts reveal about observed customer behaviour?
- Which patterns warrant further commercial or operational investigation?

## Findings

### Market concentration
The United Kingdom contributes **85.21%** of primary sales value. EIRE contributes £664,431.78 across 626 invoices but has only five identified customers, making the market-level average sensitive to a small number of accounts.

### Customer value and repeat behaviour
The top 10% of identified customers account for approximately **63.9%** of identified-customer sales value. Approximately **27.6%** of identified customers have one observed invoice in the dataset window. These patterns support closer monitoring of customer concentration and second-purchase behaviour.

### Cohort retention
Average month-2 retention is approximately **21.2%** when cohorts are weighted equally; the customer-weighted rate is **23.1%**. The two measures answer different questions and are reported separately.

### Seasonality and comparable periods
September–November represents approximately **34.6%** of 2010 primary sales. January–November 2011 sales are approximately **1.8%** higher than the comparable period in 2010. December observations are incomplete and are not treated as full-month comparisons.

### Data-quality sensitivity
The duplicate-inclusive primary population contains 1,041,670 lines and £20.97M in sales value. The deduplicated sensitivity population contains 1,007,913 lines and £20.48M. The difference is **33,757 lines and £496,334.12** in sales value, with invoice and identified-customer counts unchanged.

### Product performance
The highest-revenue merchandise item is **REGENCY CAKESTAND 3 TIER** at £344,563.25. `PAPER CRAFT, LITTLE BIRDIE` records 80,995 units on one invoice and is therefore a concentration-review candidate, not a confirmed data error.

## Analytical approach

### Data preparation and quality assessment
- Profiled record counts, missingness, duplicate rows, date ranges, numeric distributions and categorical values.
- Standardized text fields and uppercased product identifiers before duplicate detection and aggregation.
- Preserved missing customer identifiers rather than imputing unknown identities.
- Flagged cancellation-prefix invoices, negative quantities, zero/negative prices and unusually high quantities.
- Retained duplicate-flagged rows in the primary reporting population and calculated a deduplicated sensitivity population.
- Applied explicit positive-sales inclusion criteria: non-cancellation invoice, positive quantity, positive unit price, valid invoice date and non-empty product code.
- Derived transparent, analyst-defined product reporting categories.

### Analytical modelling
The relational model uses one transaction-line fact table with Date, Product, Customer and Country dimensions. Invoice number is retained as a degenerate dimension on the fact table.

Python and SQL analyses cover:
- Sales, units, invoices and average invoice value.
- Monthly trends and month-over-month movement.
- Country and product contribution.
- Customer purchase frequency and revenue concentration.
- Quintile-based RFM segmentation.
- First-purchase-month cohort retention.
- Duplicate sensitivity and data-quality monitoring.

### Reporting
The Power BI report contains six analytical views: Executive Overview, Trends, Geography, Products, Customers and Data Quality. DAX measures distinguish the primary and deduplicated populations and support interactive filtering.

## Technology

| Technology | Application |
|---|---|
| Python, Pandas, NumPy | Data ingestion, profiling, cleaning, feature engineering and analysis |
| MySQL 8 | Staging, dimensional modelling, analytical views and SQL analysis |
| SQL | Joins, CTEs, aggregations, window functions and validation queries |
| Power BI, DAX | KPI reporting, customer analysis and interactive dashboard |
| pytest | Automated checks for transformation logic, analytical baselines and SQL assets |

## Repository structure

```text
├── src/                 # Python analytical pipeline
├── scripts/             # Load-file, extract and validation utilities
├── sql/                 # MySQL schema, staging, model, views and analysis
├── data/
│   ├── raw/             # Source data location (source file excluded from Git)
│   ├── processed/       # Derived analytical outputs
│   └── powerbi/         # Power BI import extracts and model definitions
├── reports/             # Data profile, pipeline audit and analytical findings
├── docs/                # Data dictionary and methodology
├── assets/dashboard/    # Executive dashboard image
├── tests/               # Automated tests
└── retail_analytics.pbix
```

## Data source and scope

**Dataset:** [Online Retail II — UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii)  
**Original creator:** Daqing Chen (2012)  
**DOI:** [10.24432/C5CG6D](https://doi.org/10.24432/C5CG6D)  
**License:** CC BY 4.0  
**Period:** 1 December 2009 – 9 December 2011  
**Currency:** GBP (£)  
**Grain:** One invoice product line; each invoice may contain multiple lines.

## Limitations and interpretation

- The dataset contains no product costs; profitability and margin cannot be calculated.
- Inventory, marketing expenditure, customer demographics and fulfilment data are unavailable.
- Cancellation indicators do not confirm refunds.
- Duplicate flags identify repeated source records but do not prove that each repetition is erroneous.
- Customer-level analysis excludes records without a Customer ID.
- Product categories are analyst-defined reporting labels, not an official merchant taxonomy.
- December 2009, 2010 and 2011 have partial observation windows.
- RFM and cohort results are descriptive historical measures, not predictive models.
- Findings describe one historical retailer and should not be generalized to current retail markets.

## Technical references

- [Methodology and analytical findings](docs/METHODOLOGY_AND_FINDINGS.md)
- [Data dictionary and metric definitions](docs/DATA_DICTIONARY.md)
- [Analytical findings extract](reports/analytical_findings.md)

## Skills demonstrated

Exploratory Data Analysis · Data Cleaning · Data Quality Assessment · Python · Pandas · NumPy · MySQL · SQL · CTEs · Window Functions · ETL · Star Schema · Dimensional Modelling · KPI Development · Power BI · DAX · Sales Analysis · Customer Segmentation · RFM Analysis · Cohort Retention · Revenue Concentration · Business Recommendations · Data Validation
