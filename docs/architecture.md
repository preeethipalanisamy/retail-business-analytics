# System Architecture

## Logical flow

```mermaid
flowchart TD
    A[UCI Online Retail II workbook] --> B[Python ingestion and profiling]
    B --> C[Normalised transaction-line records]
    C --> D[Quality flags and product classification]
    D --> E[Primary sales and deduplicated sensitivity]
    E --> F[Aggregate analysis outputs]
    C --> G[MySQL staging table]
    G --> H[Dimensions and transaction fact]
    H --> I[Analytical SQL views and queries]
    I --> J[Power BI semantic model]
    H --> J
    F --> K[Analytical reports and supporting extracts]
    J --> L[Six-page Power BI report]
```

## Components

| Component | Responsibility | Main implementation |
|---|---|---|
| Source ingestion | Read both workbook sheets and retain sheet lineage | `src/retail_analysis.py` |
| Transformation | Standardise types, calculate line value, derive flags | `prepare_transactions()` |
| Data-quality layer | Duplicate, cancellation, missing ID, quantity and price flags | Python columns + staging fields |
| Analytical layer | Monthly, country, product, customer, RFM, cohort, cancellation and time analysis | Python aggregate outputs and SQL queries |
| Database staging | Preserve every imported source line | `stg_retail_transaction` |
| Analytical model | One row per source invoice line, plus dimensions | `fact_transaction_line`, `dim_*` |
| SQL consumption | Reusable business-facing views and analysis queries | `sql/04_create_views.sql`, `sql/05_analytical_queries.sql` |
| BI consumption | Six report pages and DAX measures | `retail_analytics.pbix`, `data/powerbi/` |

## Data model

- `stg_retail_transaction`: one imported row per source transaction line, preserving source-level fields and calculated flags.
- `fact_transaction_line`: one row per staging row. Duplicates are not physically removed.
- `dim_product`: unique product code/description pair with rule-based category.
- `dim_customer`: identified customer IDs plus an explicit unknown member.
- `dim_country`: country values plus an unknown member.
- `dim_date`: continuous daily calendar from the minimum through maximum valid source date, plus an unknown member. It carries month boundaries and first/last observed positive-sales dates.

The model is a star schema. Dimension-to-fact relationships are one-to-many and single-direction in Power BI. Invoice number is a degenerate dimension stored in the fact table.

## Design decisions

1. Preserve source grain. Invoice-level metrics use distinct invoice numbers; row counts are not labelled invoice counts.
2. Keep duplicates as flags and expose two analytical scenarios.
3. Keep cancellation signals separate from positive sales and do not call them refunds.
4. Use an explicit unknown customer member to preserve transactions without Customer IDs.
5. Use a SHA-256 product natural key generated consistently in SQL to avoid a wide text composite index.
