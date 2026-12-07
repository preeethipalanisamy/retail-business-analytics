# Technical Demonstration Runbook

## Suggested 8–10 minute walkthrough

### 1. Business context
Introduce UCI Online Retail II, the invoice-line grain and observation period. Explain why raw transaction exports need profiling and explicit inclusion rules.

### 2. Python pipeline
Open `src/retail_analysis.py`. Explain workbook ingestion, source-sheet lineage, normalisation, quality flags, duplicate handling, product taxonomy and aggregate generation.

### 3. Data quality and duplicate sensitivity
Show `reports/data_profile.json`, `reports/pipeline_audit.json` and `reports/duplicate_sensitivity.csv`. Explain the 1,067,371 source rows, 1,041,670 primary sales lines, 20,972,594.568 primary sales value and 496,334.120 duplicate sensitivity impact.

### 4. MySQL model
Show the SQL execution sequence. Explain staging, invoice-line fact grain, four dimensions, views, CTE/window-function analysis, RFM/cohort queries and acceptance assertions. The project owner reports successful local MySQL execution. The SQLite cross-check is supplementary, not a substitute for MySQL execution.

### 5. Power BI
Open `retail_analytics.pbix` and walk through Overview, Trends, Geography, Products, Customers and Data Quality. Explain DAX measures, slicers, visual interactions, bubble comparison, weekday/hour heatmap, RFM segmentation, cohort retention and duplicate-sensitivity reporting.

### 6. Findings and limitations
Highlight UK concentration, merchandise share, November 2011 peak, Champions customer concentration and the Paper Craft one-invoice review candidate. Explain the documented product-level reconciliation difference.

## Evidence
- Python tests under `tests/`.
- `scripts/check_release.py`.
- Pipeline audit and duplicate sensitivity reports.
- MySQL load preflight report.
- SQLite relational-model cross-check.
- MySQL schema/load/model/views/analysis/validation scripts.
- Six-page Power BI PBIX.

## Claims to avoid
Do not claim profit, margin, causal impact, confirmed refunds, inventory optimisation, delivery performance, marketing ROI or customer lifetime value. Duplicate flags are not proof of error. Do not claim the product-level aggregate discrepancy is resolved.
