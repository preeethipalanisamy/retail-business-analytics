USE retail_analytics;

-- Compare these outputs with reports/pipeline_audit.json.
SELECT COUNT(*) AS raw_staging_rows FROM stg_retail_transaction;
SELECT COUNT(*) AS fact_rows FROM fact_transaction_line;
SELECT COUNT(*) AS primary_sales_rows, ROUND(SUM(line_value), 3) AS primary_sales_value,
       SUM(quantity) AS primary_units,
       COUNT(DISTINCT invoice_no) AS primary_invoices,
       COUNT(DISTINCT NULLIF(customer_id,0)) AS identified_customers
FROM v_sales_primary;
SELECT COUNT(*) AS deduplicated_rows, ROUND(SUM(line_value), 3) AS deduplicated_value,
       SUM(quantity) AS deduplicated_units,
       COUNT(DISTINCT invoice_no) AS deduplicated_invoices
FROM v_sales_deduplicated;
SELECT SUM(is_exact_duplicate) AS all_duplicate_rows,
       SUM(is_exact_duplicate AND is_positive_sales_line=1) AS positive_duplicate_rows
FROM fact_transaction_line;
SELECT SUM(is_cancellation_invoice) AS cancellation_invoice_rows,
       SUM(is_negative_quantity) AS negative_quantity_rows,
       SUM(is_zero_quantity) AS zero_quantity_rows,
       SUM(is_negative_price) AS negative_price_rows,
       SUM(is_zero_price) AS zero_price_rows
FROM stg_retail_transaction;

-- Structural checks: should return zero for each orphan count.
SELECT COUNT(*) AS missing_product_dimension_rows
FROM fact_transaction_line f LEFT JOIN dim_product d ON d.product_key=f.product_key
WHERE d.product_key IS NULL;
SELECT COUNT(*) AS missing_customer_dimension_rows
FROM fact_transaction_line f LEFT JOIN dim_customer d ON d.customer_key=f.customer_key
WHERE d.customer_key IS NULL;
SELECT COUNT(*) AS missing_country_dimension_rows
FROM fact_transaction_line f LEFT JOIN dim_country d ON d.country_key=f.country_key
WHERE d.country_key IS NULL;
SELECT COUNT(*) AS missing_date_dimension_rows
FROM fact_transaction_line f LEFT JOIN dim_date d ON d.date_key=f.date_key
WHERE d.date_key IS NULL;
