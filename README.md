# Retail Business Analytics | Online Retail II

**An end-to-end retail analytics case study using Python, MySQL and Power BI — from transaction-level data quality assessment to customer, product and market insights.**

![Python](https://img.shields.io/badge/Python-Data%20Preparation-blue)
![SQL](https://img.shields.io/badge/SQL-MySQL%208-orange)
![Power%20BI](https://img.shields.io/badge/Power%20BI-DAX-yellow)
![Dataset](https://img.shields.io/badge/Rows-1.07M-informational)

## Dashboard preview

The supplied six-page Power BI report is included as `retail_analytics.pbix`. Its visual design has been preserved.

![Executive overview](assets/dashboard/overview.png)

| Report page | Preview |
|---|---|
| Trends | ![Trends](assets/dashboard/trends.webp) |
| Geography | ![Geography](assets/dashboard/geography.png) |
| Products | ![Products](assets/dashboard/products.png) |
| Customers | ![Customers](assets/dashboard/customers.png) |
| Data Quality | ![Data Quality](assets/dashboard/data_quality.png) |
| Data model | ![Model relationships](assets/dashboard/model_relationships.png) |

## Executive summary

I analysed **1,067,371 invoice-line records** from the UCI Online Retail II dataset to understand sales performance, product and country contribution, customer purchasing patterns and the effect of data-quality decisions on reported results.

The primary reporting population contains **1,041,670 positive-sales lines** with **£20.97M** in recorded sales value across **40,077 invoices**. Rather than silently removing repeated rows, I retained them in the primary view and built a deduplicated sensitivity scenario. That decision changes reported sales value by **£496,334.12**, making data-quality treatment a material reporting consideration.

### Key numbers

| Metric | Result |
|---|---:|
| Source transaction lines | 1,067,371 |
| Primary positive-sales lines | 1,041,670 |
| Primary sales value | £20,972,594.57 |
| Units sold | 11,420,305 |
| Distinct invoices | 40,077 |
| Identified customers | 5,878 |
| UK share of primary sales | 85.21% |
| Duplicate-inclusive vs deduplicated sales difference | £496,334.12 |

## Business questions

The analysis was structured around questions a retail analyst could investigate with invoice-line data:

1. What is the scale and quality of the transaction data, and which records require review?
2. How sensitive are reported sales to duplicate treatment?
3. How do sales change over time, and which months have incomplete observation windows?
4. Which countries and merchandise products contribute most to recorded sales?
5. How concentrated is customer value, and how frequently do identified customers purchase?
6. How do customer cohorts behave after their first observed purchase?
7. What operational or commercial actions are reasonable to investigate from these patterns?

## Findings and business implications

| Finding | What it may mean | Suggested action | Metric to monitor |
|---|---|---|---|
| The UK contributes 85.21% of primary sales value. | The recorded business is highly concentrated in its home market. | Protect core-market availability and assess international expansion using market-level repeat purchasing and order economics. | Country sales share, repeat-invoice rate, average invoice value |
| The top 10% of identified customers contribute approximately 63.9% of identified-customer sales value. | A relatively small customer group accounts for a large share of identified-customer value. | Consider a high-value account review and monitor concentration risk. | Top-decile sales share, customer retention |
| 27.6% of identified customers have only one observed invoice. | A sizeable group has no second observed purchase in the dataset window. | Test a second-purchase engagement initiative; evaluate against a holdout where feasible. | Second-purchase rate, 90-day repeat rate |
| Average month-2 cohort retention is 21.2% when each cohort is weighted equally. The customer-weighted rate is 23.1%. | A portion of first-observed customers return in the following calendar month, but retention varies by cohort. | Compare cohorts by acquisition month and test follow-up timing rather than assuming one universal intervention. | Month-2 retention, month-3 retention |
| September–November represented 34.6% of 2010 primary sales. | Sales were concentrated in the final four months of that observed year, with a strong autumn/holiday period. | Review historical stock and campaign readiness before the seasonal peak. | Monthly sales, units, stock availability (not present in this dataset) |
| January–November 2011 sales were 1.8% higher than January–November 2010. | The comparable eleven-month period shows modest growth in recorded sales value. | Investigate customer retention, product mix and market contribution before deciding on acquisition investment. | Like-for-like sales, repeat-customer sales, average invoice value |
| 15.4% of primary sales value is associated with records without a Customer ID. | Customer-level analysis does not cover all recorded sales. | Improve customer identification capture and monitor the share of sales linked to known customers. | Customer ID capture rate by invoice and sales value |
| EIRE records £664,431.78 across 626 invoices and only five identified customers. | The market-level average invoice value is high, but the customer base is very small. | Investigate whether a small number of wholesale or high-volume accounts explain the pattern before treating it as a broad market opportunity. | Customer concentration, invoice value distribution, repeat invoices |

These are descriptive findings and hypotheses for further investigation. They do not prove that a proposed action will cause improved sales or retention.

## Data and analytical method

**Source:** [UCI Machine Learning Repository — Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii)  
**Citation:** Chen, D. (2012). *Online Retail II* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D  
**License:** CC BY 4.0. Attribute the dataset to its creator and UCI when redistributing or adapting it.  
**Currency:** British pounds sterling (GBP, £), as specified by UCI.  
**Period:** 1 December 2009 to 9 December 2011.  
**Grain:** One invoice product line. An invoice can contain multiple lines.

The Kaggle CSV used for this final rebuild has eight source columns: `Invoice`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `Price`, `Customer ID` and `Country`. The pipeline adds a `SourceSheet` lineage field.

### Data preparation

- Parse invoice timestamps and numeric quantity/price fields.
- Trim text fields and normalize `StockCode` to uppercase before duplicate detection, aggregation and database loading.
- Preserve missing Customer IDs; do not create a synthetic customer.
- Flag cancellation-prefix invoices, negative quantities, zero/negative prices, missing descriptions and exact duplicate records.
- Define primary positive sales as non-cancellation invoice lines with positive quantity, positive price, valid date and non-empty stock code.
- Retain exact duplicates in the primary reporting population and calculate a separate deduplicated sensitivity population.
- Derive product reporting categories using explicit, analyst-defined rules.
- Record first/last observed dates so partial calendar months are not mistaken for complete months.

### Duplicate sensitivity

| Scenario | Lines | Sales value | Units | Invoices |
|---|---:|---:|---:|---:|
| Primary — duplicates retained | 1,041,670 | £20,972,594.57 | 11,420,305 | 40,077 |
| Deduplicated sensitivity | 1,007,913 | £20,476,260.45 | 11,205,148 | 40,077 |
| Difference | 33,757 lines | £496,334.12 | 215,157 | 0 |

Duplicate rows are repeated source records, not automatically confirmed errors. The primary and sensitivity views are both retained so reporting decisions remain transparent.

### Analytical techniques

- Exploratory data analysis and data-quality profiling.
- Rule-based data cleaning and feature engineering.
- SQL joins, aggregations, CTEs and window functions.
- Star-schema dimensional modelling.
- Month-over-month analysis and country/product contribution.
- Customer purchase-frequency and revenue-concentration analysis.
- RFM scoring and cohort retention.
- Power BI measures, slicers, conditional formatting and interactive report pages.
- Automated tests and cross-output reconciliation.

## Tools and how they were used

| Tool | Evidence in this project |
|---|---|
| Python | Reproducible ingestion, transformation, profiling and aggregate generation |
| Pandas / NumPy | Data cleaning, quality flags, grouping, RFM and cohort calculations |
| MySQL 8 | Staging, fact/dimension tables, views, analytical SQL and acceptance assertions |
| Power BI | Six-page report, semantic model and interactive visual analysis |
| DAX | Primary sales, deduplicated sensitivity, units, invoices, customers and reporting measures |
| pytest | Automated transformation, baseline and SQL-asset checks |

## Project workflow

```text
Online Retail II CSV
        |
        v
Python ingestion and profiling
        |
        +--> Standardized product codes
        +--> Quality flags and sales populations
        +--> Processed analytical aggregates
        |
        v
MySQL 8 staging table
        |
        v
Star schema
(fact transaction line + date/product/customer/country dimensions)
        |
        +--> SQL analysis, RFM and cohorts
        +--> Validation and acceptance assertions
        |
        v
Power BI semantic model and six-page report
        |
        v
Business findings and recommendations
```

## Repository map

```text
.
├── README.md
├── retail_analytics.pbix
├── requirements.txt
├── src/
│   └── retail_analysis.py
├── scripts/
│   ├── build_mysql_load_file.py
│   ├── build_powerbi_extracts.py
│   ├── check_relational_model.py
│   ├── check_release.py
│   └── validate_mysql_load_file.py
├── sql/
│   ├── 00_create_database.sql
│   ├── 01_create_tables.sql
│   ├── 02_load_staging.sql
│   ├── 03_build_star_schema.sql
│   ├── 04_create_views.sql
│   ├── 05_analytical_queries.sql
│   ├── 06_validation.sql
│   └── 07_acceptance_assertions.sql
├── data/
│   ├── raw/                 # Downloaded source file; excluded from Git
│   ├── processed/           # Python-generated aggregate outputs
│   └── powerbi/             # Compact Power BI import extracts and model references
├── reports/                 # Profiling, pipeline audit and findings
├── docs/
│   ├── DATA_DICTIONARY.md
│   ├── METHODOLOGY_AND_FINDINGS.md
│   └── SETUP.md
├── assets/
│   └── dashboard/           # Report screenshots
└── tests/
```

## Run the project

See [`docs/SETUP.md`](docs/SETUP.md) for the complete execution sequence. In brief:

```bash
python -m venv .venv
# Activate the environment, then:
pip install -r requirements.txt
python src/retail_analysis.py --input data/raw/online_retail_II.csv
python scripts/build_mysql_load_file.py --input data/raw/online_retail_II.csv
python scripts/build_powerbi_extracts.py
pytest -q
```

The source CSV and generated MySQL load file are intentionally excluded from Git to keep the repository manageable. Download the source from UCI/Kaggle and place it at `data/raw/online_retail_II.csv`.

## Validation status

- The Python pipeline was run against the uploaded 1,067,371-row CSV during this rebuild.
- The primary and deduplicated baselines reproduce the established project totals.
- Product identifiers are now uppercased before duplicate detection and grouping. This resolves the `85123A` / `85123a` case split; the normalized product result is £266,923.55, 96,683 units and 5,455 invoices for `85123A`.
- Python RFM and the SQL query library now use the same five segment labels and score logic.
- The automated test suite contains 20 passing tests in the final package; see `docs/METHODOLOGY_AND_FINDINGS.md` for validation scope.
- The supplied PBIX is included unchanged to preserve the report's appearance. Its embedded model was not refreshed in this environment; its visual design is preserved, but its embedded data/segment snapshot should be treated as the supplied report version, not as a newly refreshed model.

## Limitations

- Sales value is not profit: product cost and margin are unavailable.
- Inventory, marketing spend, customer demographics and fulfilment data are not included.
- Cancellation indicators are not confirmed refunds.
- Duplicate flags do not prove the source records are erroneous.
- Customer analysis excludes rows without an identified Customer ID.
- Product categories are rule-based classifications, not an official merchant taxonomy.
- The final observed December windows are partial.
- RFM and cohort outputs describe historical behaviour; they are not predictive models.
- The dataset represents one historical retailer and is not evidence of current market conditions.

## Skills demonstrated

Data analysis · EDA · Data cleaning · Data quality · Python · Pandas · NumPy · MySQL · SQL · CTEs · Window functions · Dimensional modelling · Star schema · ETL · RFM analysis · Cohort analysis · Customer segmentation · Revenue concentration · KPI development · Power BI · DAX · Data visualization · Business recommendations · Data validation
