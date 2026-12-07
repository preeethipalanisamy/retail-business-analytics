# Technical and Business Interview Handbook

## Project overview and positioning

**Project:** Retail Business Exploratory Data Analysis & Intelligence.

**Business objective:** Explore a real transaction-line dataset to understand sales performance, customer purchasing, product contribution, geographic concentration and transaction quality. The project uses Python for ingestion and analysis, MySQL 8 for a relational analytical model and SQL analysis, and Power BI for one management dashboard.

**Recommended 60-second explanation:**

“I analysed the UCI Online Retail II dataset, which contains more than one million invoice-line records. I first established the grain as one product line per invoice, profiled quality issues, and created explicit flags for duplicates, cancellations, missing customer IDs and unusual quantities. I retained exact duplicates in the primary sales population and built a deduplicated sensitivity scenario because the duplicate treatment changes recorded sales value by about 496 thousand while invoice count remains the same. I then analysed monthly sales, country and merchandise performance, customer RFM and cohorts, and cancellation signals. I designed a MySQL star schema to preserve all source rows and expose both sales scenarios, then specified a Power BI management view with reconciled measures. I am careful to describe sales value as sales value—not profit—and cancellation records as signals rather than confirmed refunds.”

## A. Dataset and analytical reasoning

### 1. What is the grain of the dataset, and why does it matter?

The grain is one product line within an invoice. A single invoice may have multiple products and therefore multiple rows. Counting rows as orders would overstate order volume. Invoice volume must use `COUNT(DISTINCT Invoice)`, while line volume uses `COUNT(*)`.

### 2. How did you define sales value?

At line level, `Quantity × UnitPrice`. The primary sales population includes positive quantity and price, non-cancellation invoice IDs, valid dates and non-empty product codes. The resulting figure is recorded sales value, not profit, margin, cash collected or net revenue after verified refunds.

### 3. Why retain exact duplicates?

An exact duplicate is a repeated row across the source business fields, but the dataset alone does not prove it is an accidental duplicate. It may represent a repeated source line or a legitimate repeated purchase. I flag duplicates, preserve them in the primary scenario, and compare a deduplicated sensitivity scenario. This avoids an irreversible cleaning assumption.

### 4. What is the impact of duplicate handling?

The primary scenario contains 1,041,670 lines and sales value of 20,972,594.568. The deduplicated scenario contains 1,007,913 lines and sales value of 20,476,260.448. The difference is 496,334.120. Both scenarios have 40,077 distinct invoices and 5,878 identified customers.

### 5. Why are cancellation invoices not automatically refunds?

The `C` invoice prefix and negative quantities are transaction signals. The source does not provide a confirmed refund/return event model or settlement link. They are analysed separately and labelled cancellation-related signals, not confirmed refunds.

### 6. Why exclude missing Customer IDs from customer segmentation?

A missing identifier cannot be reliably assigned to a customer. Treating all missing IDs as one customer would create a false customer with aggregated behavior. Those rows remain in sales analysis but are excluded from customer-level RFM, cohorts and identified-customer counts.

### 7. Why not calculate profit?

There is no cost-of-goods-sold or unit cost field. Revenue minus no cost data cannot produce profit or margin. The analysis uses sales value and explicitly avoids profit claims.

### 8. Why separate merchandise from administrative/service codes?

Product performance should reflect physical merchandise separately from manual adjustments, postage, services, test records and vouchers. A transparent rule-based classification supports this, while total sales reconciliation retains all primary positive-sales rows. The mapping is provisional and reviewable.

### 9. What does the large Paper Craft line mean?

The current merchandise output shows `23843 — PAPER CRAFT , LITTLE BIRDIE` at 168,469.60 across one invoice and 80,995 units. It is a high-quantity review candidate. It could be a genuine bulk purchase or a source anomaly; without business confirmation it should not be deleted or described as invalid.

### 10. How do you handle December comparisons?

The observed transaction windows end before month-end in all three December periods: December 23, 2009; December 23, 2010; and December 9, 2011. I therefore expose first and last observed dates in the monthly output and avoid presenting those December totals as directly comparable full-month values. A fair comparison uses matched observation windows or excludes those months.

## B. Python and data engineering

### 11. How would you explain your ETL pipeline?

It reads both workbook sheets, validates the required schema, appends source-sheet lineage, normalises types, calculates line value, derives quality flags, flags exact duplicates, applies the primary and deduplicated inclusion rules, assigns product categories, and writes aggregate analytical outputs plus audit/profile reports. The same transformation logic is used for database export.

### 12. Why preserve the raw data?

Raw data is the audit baseline. Cleaning decisions should be reproducible and reversible. I derive flags and curated outputs rather than overwriting the source workbook.

### 13. How do you make data-quality rules testable?

Each rule is represented as a named Boolean column and tested on synthetic examples. The report records counts for duplicates, cancellations, negative/zero quantities, negative/zero prices, invalid dates and missing IDs. A separate acceptance check compares actual aggregate counts with the verified audit baseline.

### 14. How would you handle a schema change?

Validate required columns at ingestion, compare incoming schema and types with the expected contract, fail early with a clear missing-column message, and update the data dictionary and tests before changing downstream models.

### 15. Why are aggregate outputs separated from full detail exports?

Aggregates are small, useful for review and suitable for Git. Million-row detail exports are large and reproducible from source, so they are generated only when needed and excluded from source control.

## C. MySQL and SQL

### 16. Why use a staging table?

Staging preserves the imported source-level values and calculated flags before dimensional modelling. It gives the pipeline a reconciliation checkpoint and separates ingestion from analytics.

### 17. Why a star schema?

A transaction fact at invoice-line grain with product, customer, country and date dimensions makes analytical queries understandable, supports Power BI relationships, and avoids repeatedly embedding descriptive attributes in every query.

### 18. Why store invoice number in the fact table?

Invoice number is a degenerate dimension. It is useful for distinct invoice counts and invoice-level drill-through but does not need a separate descriptive dimension for this scope.

### 19. How do you handle missing customer IDs in the fact table?

Map them to an explicit unknown customer dimension member with surrogate key 0. Customer measures exclude the unknown natural ID (0), while transaction and sales measures still include valid sales lines.

### 20. How do you avoid double counting revenue in SQL?

Use the fact table at line grain and sum line value once per qualifying line. Join only one-to-many dimensions on surrogate keys. Avoid joining multiple fact-like tables before aggregation. Count invoices with `COUNT(DISTINCT invoice_no)`.

### 21. Explain the duplicate sensitivity query.

The fact table stores both `is_positive_sales_line` and `is_positive_sales_line_deduplicated`. The primary view filters the first; the sensitivity view filters the second. Comparing their counts, sums and distinct invoices makes the effect of duplicate handling explicit.

### 22. Give a practical use of a window function in this project.

`LAG()` compares monthly revenue with the prior month to calculate month-over-month change. `NTILE()` groups customers into revenue deciles. `DENSE_RANK()` ranks countries or products while preserving ties.

### 23. Why use `NULLIF` in average invoice value?

`Revenue / NULLIF(InvoiceCount, 0)` prevents division by zero and returns NULL when the denominator is zero rather than causing a runtime error.

### 24. How would you tune a slow query?

Check the execution plan with `EXPLAIN ANALYZE`, confirm join keys and filters, index selective fact columns such as date, invoice, product/customer/country keys and primary-sales flag, aggregate before joining where appropriate, and avoid applying functions to indexed columns in predicates when a range condition can be used.

## D. Customer and product analytics

### 25. What does RFM measure?

Recency is days since the last observed purchase relative to a fixed snapshot date; frequency is distinct invoice count; monetary is recorded sales value. Scores are quintile-based and relative to this dataset. They are descriptive segments, not a propensity or lifetime-value model.

### 26. What is cohort retention?

Customers are assigned to the month of their first observed purchase. For each subsequent month, the analysis counts how many cohort members purchased again and divides by the original cohort size. Later cohorts have shorter observation windows.

### 27. How do you measure product concentration?

Rank merchandise by recorded sales value, calculate each product's share of merchandise value and cumulative share. Keep operational categories separate. Check both revenue and invoice frequency so a single unusual bulk line does not dominate interpretation without context.

## E. Power BI and communication

### 28. Why one management dashboard?

The project objective is to communicate the most important findings clearly, not create many pages. One page can combine sales KPIs, monthly trends, country concentration, merchandise ranking, customer segments, cancellation signals and duplicate sensitivity.

### 29. How do you ensure Power BI measures match SQL?

Define the population consistently, use explicit inclusion flags in DAX, reconcile primary revenue/units/invoices/customers against `v_sales_primary`, and validate deduplicated values against `v_sales_deduplicated`. Use the same unknown-customer rule in SQL and DAX.

### 30. What would you tell a manager from this analysis?

The recorded sales mix is highly UK-concentrated; merchandise dominates the classified sales value; duplicate handling materially changes value but not invoice count; and there are high-volume transactions worth review. These are evidence-based observations and follow-up questions, not proof of causal drivers or guaranteed opportunities.

## F. Limitations and defensibility

### 31. What is not in the data?

Product costs, inventory, fulfilment/delivery outcomes, marketing exposure, customer demographics and payment settlement. Therefore the project cannot establish margin, stockouts, delivery performance, campaign ROI, customer demographics or cash collection.

### 32. Why should a date dimension be continuous?

A continuous date dimension includes calendar days even when no transaction occurred. This supports reliable date slicing, time-intelligence calculations and visuals that do not silently omit zero-activity days. In this project the MySQL date dimension spans 739 calendar dates, plus an unknown member. The fact table still contains only observed transaction lines.

### 33. What does the calendar-boundary month flag mean?

A month is flagged when positive-sales records are observed on both its first and last calendar days. This is a useful guardrail for month-over-month comparisons, but it does not prove that every intervening day has transactions or that the business operated continuously. The dashboard labels the rule precisely rather than claiming complete daily coverage.

### 34. How did you align RFM recency between Python and SQL?

Both use the latest identified-customer transaction timestamp plus one day as the snapshot and calculate whole elapsed days since each customer's last transaction. SQL uses `TIMESTAMPDIFF(DAY, ...)`; deterministic customer-ID tie-breakers are applied to `NTILE()` so tied values are assigned consistently. The SQL has not yet been executed on a MySQL 8 server in this environment.

### 35. What does the SQLite relational cross-check prove—and what does it not prove?

It independently maps the complete 1,067,371-row load CSV into staging, dimensions and a fact equivalent; it reconciles primary and deduplicated metrics, matches all 25 monthly aggregates, and finds zero orphan dimension keys. It does not prove MySQL 8 syntax, `LOAD DATA LOCAL INFILE` behavior, server configuration, query plans or Power BI refresh. Those remain environment-level acceptance tests.

### 36. What has been verified, and what remains limited?

The Python test suite passes 18 tests and the release-level check passes. The project owner executed the MySQL 8 build and acceptance workflow locally and built the six-page Power BI report. The PBIX package contains the six expected pages. The package review did not independently reconnect to the owner's local MySQL server or refresh the PBIX in Power BI Desktop. A product-level aggregate discrepancy and different Python/SQL RFM segment taxonomies are documented in `docs/validation_status.md`.

### 37. If you had more time, what would you improve?

Investigate and reconcile the product-level difference between the Python merchandise aggregate and MySQL/Power BI ranking; align or clearly separate the Python and SQL RFM segment definitions; review product taxonomy with business context; and investigate duplicate clusters and high-quantity candidates. Further enhancements should be driven by a clear business question rather than added for tool coverage.

## Questions to practise live

1. Write SQL to return the top five merchandise products by sales value.
2. Calculate monthly revenue and month-over-month growth using a CTE and `LAG()`.
3. Return the top 10% of customers by revenue and their contribution share.
4. Explain why `COUNT(*)` is not the invoice count in this dataset.
5. Show how you would reconcile Python revenue with SQL revenue.
6. Explain what happens to the sales number if duplicates are removed.
7. Defend the decision not to label negative quantities as confirmed refunds.
8. Explain how missing customer IDs affect RFM and cohort analysis.
9. Describe the fact-table grain and its dimension relationships.
10. Explain how you would communicate a single very large product transaction to a stakeholder.
