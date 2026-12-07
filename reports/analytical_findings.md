# Online Retail II — Release 3.2 Analytical Findings

- Source rows: **1,067,371**
- Primary positive-sales rows: **1,041,670**
- Primary sales value: **20,972,594.568**
- Deduplicated sensitivity rows: **1,007,913**
- Deduplicated sales value: **20,476,260.448**
- Sales-value difference: **496,334.120**
- Positive-sales duplicate rows retained in primary: **33,757**
- Identified customers: **5,878**
- Highest-revenue month: **November 2011**
- Highest-revenue country: **United Kingdom**
- Highest-revenue merchandise item: **22423 — REGENCY CAKESTAND 3 TIER**
- December last-observed dates: **23 Dec 2009; 23 Dec 2010; 9 Dec 2011**

## Final SQL RFM snapshot used by Power BI

| Segment | Customers | Sales value |
|---|---:|---:|
| Champions | 1,345 | 12,202,536.55 |
| Hibernating | 1,644 | 739,636.71 |
| Loyal Customers | 721 | 1,922,243.20 |
| At Risk | 708 | 1,563,985.75 |
| Potential Loyalists | 556 | 640,660.80 |
| Others | 904 | 674,366.17 |
| **Total** | **5,878** | **17,743,429.18** |

Champions contribute approximately 68.8% of identified-customer sales value. The Python RFM extract uses a separate segmentation taxonomy and is not interchangeable with this SQL snapshot.

## Interpretation limits

- Sales value is not profit or margin.
- Duplicate flags indicate repeated source rows, not proven errors.
- Cancellation signals are not confirmed refunds.
- Missing customer IDs are excluded from customer-level analysis.
- Product categories are transparent rule-based labels and require review.
- High-quantity candidates are review flags, not automatic deletions.
- All three December observation windows end before calendar month-end.

## Open reconciliation item

The Python merchandise aggregate and final MySQL/Power BI ranking differ for `WHITE HANGING HEART T-LIGHT HOLDER`. Python records 262,931.16, 5,356 invoices and 96,086 units; the MySQL/Power BI result supplied during review records 266,923.55, 5,455 invoices and 96,683 units. Overall primary sales totals reconcile, but this product-level difference remains unresolved. See `docs/validation_status.md`.
