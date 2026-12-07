# Retail Business EDA & Intelligence

An end-to-end retail analytics project built on the **UCI Online Retail II** transaction dataset. It demonstrates an auditable analyst workflow: profile invoice-line data, define sales populations, quantify duplicate sensitivity, build a MySQL star schema, analyse business performance with SQL, and communicate findings through a six-page Power BI report.

## Project at a glance

| Area | Implementation |
|---|---|
| Business domain | Retail sales, products, markets and customer behaviour |
| Dataset | UCI Online Retail II |
| Grain | One row per invoice product line |
| Observation period | 1 Dec 2009 – 9 Dec 2011 |
| Source rows | 1,067,371 |
| Python | pandas, NumPy, openpyxl |
| Database | MySQL 8 |
| BI | Power BI Desktop, DAX |
| Testing | pytest, release assertions, independent SQLite relational cross-check |
| Analytical release | 3.2 |

## Business problem

Retail transaction exports are operational records, not ready-made management information. An analyst must profile the source, distinguish positive sales from cancellation-related records, make duplicate treatment transparent, preserve data lineage, establish reusable metrics and build reporting that supports decisions without overstating what the data proves.

The project investigates:
- Recorded sales value, units and invoice activity.
- The effect of duplicate handling on reported sales.
- Country and merchandise contribution.
- Monthly, weekday and recorded invoice-hour patterns.
- Identified-customer RFM segments and repeat-purchase cohorts.
- Data-quality signals and analytical limitations.

This is descriptive analysis. It does not claim causal impact or unmeasured business outcomes.

## End-to-end architecture

```text
UCI Online Retail II workbook
          |
          v
Python ingestion, profiling and transformation
          |
          +--> Quality flags, inclusion rules and audit outputs
          +--> Processed business aggregates
          |
          v
MySQL 8 staging table
          |
          v
Star schema: transaction-line fact + date/product/customer/country dimensions
          |
          +--> Reusable SQL views
          +--> CTE/window-function analysis, RFM and cohort queries
          +--> Validation and acceptance assertions
          |
          v
Power BI semantic model and DAX measures
          |
          v
Six-page retail analytics report
```

### Python workflow

`src/retail_analysis.py`:
- Reads both workbook sheets and adds source-sheet lineage.
- Normalises text and parses dates/numeric fields.
- Creates flags for cancellation-prefix invoices, negative/zero quantities, negative/zero prices, missing customer IDs, invalid dates/product codes and exact duplicates.
- Retains exact duplicates in the primary sales population and creates a separate deduplicated sensitivity population.
- Applies a transparent rule-based product taxonomy.
- Produces monthly, country, product, merchandise, category, customer, RFM, cohort, cancellation-signal and time-pattern outputs.
- Writes data-profile, audit and analytical report files.
- Keeps full row-level detail export optional.

### MySQL 8 workflow

| SQL file | Purpose |
|---|---|
| `00_create_database.sql` | Creates the project schema |
| `01_create_tables.sql` | Creates staging, fact and dimension tables |
| `02_load_staging.sql` | Loads the generated CSV using `LOAD DATA LOCAL INFILE` |
| `03_build_star_schema.sql` | Builds the dimensions and transaction-line fact |
| `04_create_views.sql` | Creates reusable primary, deduplicated and performance views |
| `05_analytical_queries.sql` | Business analysis, RFM, cohort, time patterns and review queries |
| `06_validation.sql` | Relational and analytical validation |
| `07_acceptance_assertions.sql` | Fail-fast release assertions |

The fact table grain is one source invoice line. The four dimensions are date, product, customer and country. Invoice number remains a degenerate dimension on the fact table.

### Power BI report

`retail_analytics.pbix` contains six report pages:

| Page | Main purpose |
|---|---|
| Overview | Sales KPIs, monthly trend, country contribution, top merchandise products and category mix |
| Trends | Monthly sales, weekday analysis and weekday-by-hour heatmap |
| Geography | Country performance table, market comparison bubble chart and country contribution |
| Products | Top merchandise products and category sales contribution |
| Customers | Customer count and sales value by SQL RFM segment, plus cohort-retention matrix |
| Data Quality | Primary/deduplicated comparison, quality signals, partial December windows, methodology and reporting decision |

The report uses DAX measures for primary sales, deduplicated sensitivity, units, distinct invoices, identified customers, average invoice value, duplicate impact and merchandise contribution. It also uses slicers, visual interactions, data labels, table data bars and conditional formatting.

The Customers page uses the SQL-generated RFM snapshot. The Python pipeline also creates an RFM extract using a different segment taxonomy; those two outputs are not interchangeable. Drill-through pages and custom report-tooltip pages were deliberately deferred and are not included in this release.

## Local setup

### Requirements

- Python 3.10 or later (the test run for this package used Python 3.13).
- MySQL Server 8.0+ and MySQL Workbench or compatible client.
- Power BI Desktop.
- Packages in `requirements.txt`.

### Python environment

```bash
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
```

```bash
python src/retail_analysis.py
```

The default run creates aggregate outputs in `data/processed/` and reports in `reports/`.

Optional full row-level gzip exports:

```bash
python src/retail_analysis.py --export-detail
```

These exports can be large and are not required for the standard workflow.

### Build the MySQL database

Run these scripts in order:

1. `sql/00_create_database.sql`
2. `sql/01_create_tables.sql`
3. `sql/02_load_staging.sql`
4. `sql/03_build_star_schema.sql`
5. `sql/04_create_views.sql`
6. `sql/05_analytical_queries.sql`
7. `sql/06_validation.sql`
8. `sql/07_acceptance_assertions.sql`

For `LOAD DATA LOCAL INFILE`, enable local-infile support on the MySQL server and client connection. The CSV path in `02_load_staging.sql` is relative to the project root; adjust it if your SQL client resolves file paths differently.

### Open Power BI

Open `retail_analytics.pbix` in Power BI Desktop. On a different machine, configure the MySQL connector, update the server/database connection, supply credentials and refresh after building the database. The PBIX is the finished report artifact; refreshing it elsewhere requires the local database and source data workflow.

## Analytical definitions

### Primary sales population

A transaction line qualifies when:
- Invoice is not cancellation-prefixed.
- Quantity is positive.
- Unit price is positive.
- Invoice date is valid.
- Stock code is present and non-empty.

Exact duplicates are retained and flagged in the primary scenario.

### Deduplicated sensitivity

A separate population excludes subsequent exact copies across the eight source business fields. It is a sensitivity scenario, not automatically the corrected truth.

### Sales value

`Sales Value = Quantity × Unit Price`

No product cost data is available; sales value is not profit or margin.

### Customer analysis

Rows with missing Customer IDs remain in sales analysis but are excluded from identified-customer counts, RFM segmentation and cohort analysis. Missing IDs are not merged into one synthetic customer.

### Quality and classification rules

Cancellation-prefix invoices and negative quantities are signals, not confirmed refunds or returns. High-quantity candidates are review flags, not automatic deletions. Product categories are analyst-defined, rule-based labels that should be reviewed before operational use.

### Time coverage

The last observed transaction dates for December are:
- 23 Dec 2009
- 23 Dec 2010
- 9 Dec 2011

These are shortened observed windows, not complete calendar months. The continuous date dimension and monthly boundary metadata support cautious comparisons; boundary coverage does not prove every intervening date contains transactions.

## Key findings

Release 3.2 primary and sensitivity baseline:

| Metric | Result |
|---|---:|
| Source transaction lines | 1,067,371 |
| Primary positive-sales lines | 1,041,670 |
| Primary sales value | 20,972,594.568 |
| Primary units | 11,420,305 |
| Distinct invoices | 40,077 |
| Identified customers | 5,878 |
| Deduplicated positive-sales lines | 1,007,913 |
| Deduplicated sales value | 20,476,260.448 |
| Exact duplicate rows flagged | 34,335 |
| Positive-sales duplicate rows retained | 33,757 |
| Sales-value difference between scenarios | 496,334.120 |

Other findings:
- United Kingdom: approximately **85.21%** of primary sales value.
- Merchandise: approximately **95.93%** of primary sales value under the rule-based taxonomy.
- Highest-revenue month: **November 2011**, approximately **1.51 million**.
- Highest-revenue merchandise item: **REGENCY CAKESTAND 3 TIER**.
- **PAPER CRAFT, LITTLE BIRDIE** records 168,469.60 across one invoice and 80,995 units. It is a review candidate, not a proven error.
- The SQL RFM snapshot contains 5,878 customers. Champions contains 1,345 customers and contributes approximately 68.8% of identified-customer sales value. Segment labels are relative descriptive classifications, not predictions.

### Known reconciliation note

The Python-generated merchandise aggregate and final MySQL/Power BI product ranking differ for `WHITE HANGING HEART T-LIGHT HOLDER`. Python records 262,931.16, 5,356 invoices and 96,086 units; the MySQL/Power BI result supplied during final review records 266,923.55, 5,455 invoices and 96,683 units. Overall primary sales totals reconcile, but this product-level difference remains unresolved. Both outputs are preserved and documented rather than silently overwritten.

The Python RFM extract and SQL RFM snapshot also use different segment taxonomies. The final Power BI customer page uses the SQL snapshot.

## Repository structure

```text
Retail_Analysis_Delivery/
├── README.md
├── .gitignore
├── CHANGELOG.md
├── requirements.txt
├── retail_analytics.pbix
├── data/
│   ├── mysql_load/       # Generated locally; CSV excluded from Git
│   ├── powerbi/          # Compact extracts, DAX and model relationship reference
│   └── processed/        # Python-generated aggregate outputs
├── docs/                 # Architecture, specifications, runbooks and interview guide
├── reports/              # Audit, profiling, validation and findings
├── scripts/              # Load-file builders and validation utilities
├── sql/                  # MySQL schema, load, model, views and analysis
├── src/                  # Python analysis pipeline
└── tests/                # Automated tests
```

## Validation

The package review executed the Python test suite:

```text
18 passed
```

The release-level report check also passed:

```text
Release checks passed
```

The package includes a full-load preflight validation report and an independent SQLite relational-model cross-check. The SQLite cross-check reproduced the primary/deduplicated metrics, matched all 25 monthly aggregates and found zero orphan dimension keys. It is not a substitute for MySQL execution.

The project owner reports successful local execution of the MySQL build/validation workflow and completion of the six-page Power BI report. The PBIX package was inspected and contains the six expected pages. The review environment did not independently connect to the owner's MySQL instance or refresh the PBIX in Power BI Desktop. See `docs/validation_status.md`.

## Limitations

- No product costs: profit and margin cannot be calculated.
- No inventory or fulfilment data: stock availability and delivery performance cannot be evaluated.
- No marketing spend or campaign exposure: marketing ROI cannot be measured.
- No customer demographics: demographic segmentation is unsupported.
- Cancellation signals do not establish confirmed refunds.
- Duplicate flags do not prove source errors.
- RFM and cohort outputs describe observed history, not future behaviour or lifetime value.
- December observation windows are partial.
- Product categories are analyst-defined rules.
- One product-level aggregate discrepancy remains documented.

## Skills demonstrated

Business problem framing; data profiling and cleaning; quality-flag design; duplicate sensitivity analysis; pandas/NumPy transformation; reproducible pipeline design; MySQL staging and star-schema modelling; SQL CTEs, window functions, views and validation; RFM and cohort analysis; Power BI semantic modelling and DAX; slicers and visual interactions; conditional formatting and heatmaps; testing, reconciliation, data lineage and analytical communication.

## Dataset attribution
