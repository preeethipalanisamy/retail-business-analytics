# Methodology and Analytical Findings

## 1. Business context

This project analyses historical invoice-line records from a UK-based online retailer. The aim is to create a defensible reporting population, quantify data-quality sensitivity, understand sales and customer patterns, and translate descriptive findings into practical questions and actions for a retail management team.

The source describes a non-store retailer selling giftware, with many customers being wholesalers. The dataset does not identify customer type, so individual customers must not be labelled wholesalers without further evidence.

## 2. Source and scope

- Dataset: UCI Online Retail II.
- Original creator: Daqing Chen.
- UCI DOI: https://doi.org/10.24432/C5CG6D.
- License: CC BY 4.0.
- Currency: GBP (£).
- Period: 1 December 2009 – 9 December 2011.
- Grain: invoice product line.
- Raw rows: 1,067,371.
- Raw source fields: eight.
- Countries: 43.
- Distinct invoice IDs: 53,628.
- Distinct non-null customer IDs in raw source: 5,942.

## 3. Data-quality profile

| Signal | Rows |
|---|---:|
| Exact duplicate rows across source business fields | 34,335 |
| Missing Customer ID | 243,007 |
| Missing Description | 4,382 |
| Cancellation-prefix invoice records | 19,494 |
| Negative quantity | 22,950 |
| Zero quantity | 0 |
| Zero price | 6,202 |
| Negative price | 5 |

These counts overlap. They are diagnostic indicators and must not be summed as if they represented unique affected rows.

### Standardization and cleaning decisions

- Text fields are trimmed.
- `StockCode` is normalized to uppercase before duplicate detection, aggregation and SQL loading. This treats casing variants as the same product identifier for this project.
- Dates and numeric values are parsed explicitly.
- Missing Customer IDs are retained in sales reporting but excluded from identified-customer segmentation.
- Missing descriptions remain missing; no guessed descriptions are imputed.
- Cancellation-prefix invoices and negative quantities are flagged rather than automatically treated as confirmed refunds.
- High-quantity records are surfaced for review, not automatically removed.
- Product categories are assigned by transparent code/description rules and remain analyst-defined.

## 4. Sales population definitions

### Primary positive-sales population

A source line is included when:
- Invoice is not cancellation-prefixed.
- Quantity is greater than zero.
- Unit price is greater than zero.
- Invoice date is valid.
- Stock code is present and non-empty.

Exact duplicates are retained in this primary population and flagged.

### Deduplicated sensitivity population

The sensitivity population applies the same positive-sales rules but excludes subsequent exact copies across the eight source business fields after standardization.

This is a comparison scenario, not a claim that every repeated row is erroneous.

### Sales value

`Sales Value = Quantity × Unit Price`

All values are GBP. This is sales value, not profit, gross margin or cash collected.

## 5. Reconciled baseline

| Metric | Primary | Deduplicated sensitivity |
|---|---:|---:|
| Transaction lines | 1,041,670 | 1,007,913 |
| Sales value | £20,972,594.57 | £20,476,260.45 |
| Units | 11,420,305 | 11,205,148 |
| Invoices | 40,077 | 40,077 |
| Identified customers | 5,878 | 5,878 |

The primary scenario retains 33,757 exact duplicate rows within positive sales. The difference in recorded sales value between the two scenarios is £496,334.12. Invoice and identified-customer counts are unchanged.

### Product-code casing reconciliation

The source contains `85123A` and `85123a` variants. Before normalization, separate Python groups produced different values from the MySQL/Power BI product aggregate. The pipeline now uppercases stock codes before grouping and duplicate detection.

Normalized `85123A — WHITE HANGING HEART T-LIGHT HOLDER`:
- Sales value: £266,923.55.
- Units: 96,683.
- Distinct invoices: 5,455.

This matches the combined prior case-variant total. It is a confirmed standardization issue in the source representation, not evidence that the transactions themselves are duplicates.

## 6. Customer analysis

Customer analysis uses only primary positive-sales records with an identified Customer ID. The resulting customer population is 5,878.

### Revenue concentration

Customers are sorted by primary sales value. The top 10% of identified customers account for approximately 63.9% of identified-customer sales value.

This indicates concentration risk and suggests that customer retention and account-level monitoring may be important. It does not prove that these customers are wholesalers or that a particular account-management action will increase retention.

### Purchase frequency

Approximately 27.6% of identified customers have one invoice in the observed dataset window. A single observed invoice does not prove that a customer never purchased before or after the dataset period.

### RFM methodology

The pipeline calculates:
- Recency: days between the last observed primary-sales date plus one day and each customer's most recent invoice date.
- Frequency: distinct invoice count.
- Monetary: sum of primary sales value.

Each measure is assigned a quintile score. The same five labels are used in Python and the SQL query library:
- Champions
- Loyal/Active
- At Risk
- Low Frequency
- Others

The labels are descriptive groupings under this project's rule set, not predictions of future behaviour. RFM scores are relative to this dataset and observation window.

### Cohort retention

Customers are assigned to the month of their first observed positive-sales invoice. Retention is the proportion of each cohort with a purchase in a subsequent calendar month.

- Average month-2 retention across cohorts, with each cohort weighted equally: approximately 21.2%.
- Customer-weighted month-2 retention: approximately 23.1%.

These are different aggregations and should not be interchanged. The first answers the average cohort experience; the second weights larger cohorts more heavily.

## 7. Product and category analysis

Stock codes are standardized to uppercase. Product performance is reported by stock code and description. A product code can still have multiple descriptions in the source; this should be reviewed where it affects reporting interpretation.

Top merchandise products by primary sales value include:
1. REGENCY CAKESTAND 3 TIER — £344,563.25.
2. WHITE HANGING HEART T-LIGHT HOLDER — £266,923.55.
3. PAPER CRAFT, LITTLE BIRDIE — £168,469.60.
4. JUMBO BAG RED RETROSPOT — £150,935.56.
5. PARTY BUNTING — £149,187.05.

`PAPER CRAFT, LITTLE BIRDIE` has 80,995 units recorded on one invoice. It is a high-concentration review candidate. The available data does not prove it is an error.

Product categories (merchandise, shipping/service, administrative/adjustment, gift voucher and test/sample) are analyst-defined rules. They are useful for reporting but are not an official category taxonomy.

## 8. Geography and time patterns

- The United Kingdom contributes approximately 85.21% of primary sales value.
- EIRE contributes £664,431.78 across 626 invoices and five identified customers; average invoice value is approximately £1,061.39.
- September–November accounts for approximately 34.6% of 2010 primary sales.
- January–November 2011 sales are approximately 1.8% higher than January–November 2010.
- Saturday accounts for approximately 0.05% of primary sales value in this dataset.

The EIRE result and low Saturday volume are descriptive patterns. The small identified-customer base in EIRE makes the average sensitive to a few accounts. Invoice timestamps represent recorded invoice activity, not website browsing behaviour or customer working hours.

December coverage is partial:
- December 2009: last observed date 23 December.
- December 2010: last observed date 23 December.
- December 2011: last observed date 9 December.

December monthly totals should not be compared as complete calendar-month totals without qualification.

## 9. Business recommendations and monitoring

| Evidence | Recommendation to investigate | Monitoring metric |
|---|---|---|
| 85.21% of sales are from the UK | Protect core-market performance while evaluating international markets by repeat purchasing and order economics | Country sales share, repeat invoice rate |
| Top 10% of identified customers contribute 63.9% of identified-customer sales | Introduce a high-value account review and monitor concentration risk | Top-decile sales share, customer retention |
| 27.6% of identified customers have one observed invoice | Test a second-purchase engagement journey; use a holdout where feasible | Second-purchase rate, 90-day repeat rate |
| Month-2 cohort retention averages 21.2% across cohorts | Compare cohort-level retention and test follow-up timing | Month-2 and month-3 retention |
| 34.6% of 2010 sales occurred Sep–Nov | Review seasonal stock and campaign readiness before the observed peak period | Monthly sales, units, stock availability |
| 15.4% of primary sales value has no Customer ID | Improve customer identification capture in the transaction process | Identified-customer sales share |
| EIRE sales are concentrated across five identified customers | Review account concentration before making country-level growth decisions | Country customer concentration, invoice value distribution |

Recommendations are hypotheses for operational testing. This observational dataset cannot establish causal impact.

## 10. Validation and reproducibility

The Python pipeline was executed against the uploaded Kaggle CSV during the final package build. It reproduced the primary and deduplicated baseline totals.

The test suite is run separately and covers pipeline transformations, data baselines, SQL assets and report-level invariants. A successful Python test run does not prove that the user's local MySQL server or Power BI Desktop has refreshed successfully.

The supplied PBIX is retained byte-for-byte to preserve its visual design. Its embedded model was not refreshed during packaging. The refreshed aggregate CSVs and SQL outputs are available in the repository; the PBIX should be understood as the original supplied report snapshot until refreshed against the rebuilt MySQL model.

## 11. Limitations

- The dataset does not contain product costs, so profit and margin cannot be calculated.
- It does not contain inventory balances, marketing spend, campaign exposure or fulfilment events.
- Cancellation signals do not confirm refunds.
- Duplicate flags do not prove source errors.
- Customer analysis excludes records with missing Customer IDs.
- Product categories are analyst-defined.
- The dataset is historical and represents one retailer.
- RFM/cohort results are descriptive and do not predict future behaviour.
- December observation windows are incomplete.
