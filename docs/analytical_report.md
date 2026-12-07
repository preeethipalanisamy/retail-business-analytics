# Retail Business Analytical Report — Release 3.2

## Executive summary

The UCI Online Retail II source contains 1,067,371 invoice-line records spanning 1 December 2009 through 9 December 2011. Under the primary inclusion rule—non-cancellation invoice, positive quantity, positive unit price, valid invoice date and non-empty stock code—1,041,670 rows represent 20,972,594.568 in recorded sales value and 11,420,305 units across 40,077 invoices. The primary population contains 5,878 identified customers.

Retaining exact repeated rows adds 33,757 positive-sales lines and 496,334.120 in recorded sales value compared with the deduplicated sensitivity scenario. Invoice and identified-customer counts remain unchanged. Duplicate-inclusive sales remains the primary reporting baseline; deduplicated results are sensitivity, not an automatically corrected truth.

## 1. Overall sales and time pattern

The highest-revenue month is November 2011 at 1,509,496.33. All three December observation windows end before calendar month-end: 23 December 2009, 23 December 2010 and 9 December 2011. Treat these as shortened observed spans, not complete calendar months.

Weekday/hour analysis uses recorded invoice timestamps. These are not browsing behaviour, customer presence or proof of store opening hours.

## 2. Geographic performance

The United Kingdom contributes approximately 85.21% of primary sales value (17,870,977.78). EIRE contributes approximately 3.17%, the Netherlands 2.64%, Germany 2.06% and France 1.70%. The observed country mix is highly concentrated in the United Kingdom.

Identified-customer counts exclude transactions with missing Customer IDs. A low identified-customer count is not necessarily a low total customer count.

## 3. Product performance

The rule-based taxonomy classifies approximately 95.93% of primary sales value as merchandise. Shipping/service and administrative/adjustment categories contribute approximately 2.23% and 1.84%.

The top merchandise item by recorded sales value is `22423 — REGENCY CAKESTAND 3 TIER`. `23843 — PAPER CRAFT, LITTLE BIRDIE` records 168,469.60 across one invoice and 80,995 units. This is a high-concentration review candidate, not a proven error.

A product-level reconciliation difference remains for `WHITE HANGING HEART T-LIGHT HOLDER`: the Python aggregate records 262,931.16, 5,356 invoices and 96,086 units, while the final MySQL/Power BI result supplied during review records 266,923.55, 5,455 invoices and 96,683 units. Overall primary totals reconcile, but this product-level difference remains unresolved. Both outputs are preserved.

## 4. Customer behaviour

The final Power BI Customers page uses the SQL-generated RFM snapshot:

| Segment | Customers | Sales value |
|---|---:|---:|
| Champions | 1,345 | 12,202,536.55 |
| Hibernating | 1,644 | 739,636.71 |
| Loyal Customers | 721 | 1,922,243.20 |
| At Risk | 708 | 1,563,985.75 |
| Potential Loyalists | 556 | 640,660.80 |
| Others | 904 | 674,366.17 |
| **Total** | **5,878** | **17,743,429.18** |

Champions represent approximately 22.9% of identified customers and 68.8% of identified-customer sales value. These are relative descriptive classifications, not predictions.

The Python pipeline also produces an RFM extract with a different segment taxonomy. It is not interchangeable with the SQL snapshot used by the final Power BI page.

Cohort retention is based on first observed purchase month. It describes repeat purchasing within the available data window; later cohorts have fewer months available for follow-up.

## 5. Data quality and limitations

The source contains 34,335 exact duplicate rows, of which 33,757 are in the primary positive-sales population. Other source-level signals include 243,007 missing Customer IDs, 19,494 cancellation-prefix invoice rows, 22,950 negative-quantity rows, 6,202 zero-price rows and five negative-price rows. These flags may overlap and should not be summed as unique errors.

The high-quantity review output contains 333 candidates at a 1,000-unit threshold. This is a screening rule only; no transaction is automatically deleted.

The dataset has no product costs, margin, inventory, delivery, marketing, demographics or payment settlement fields. Sales value is not profit. Cancellation signals are not confirmed refunds. Product categories are analyst-defined. No causal claims are made.

## 6. Questions for further investigation

1. What process generated repeated identical invoice lines?
2. Why is recorded sales value so concentrated in the United Kingdom?
3. Is the Paper Craft transaction a genuine bulk purchase, special order or source anomaly?
4. Which cohorts show the strongest observed repeat purchasing?
5. What explains the product-level difference between the Python aggregate and MySQL/Power BI ranking?
