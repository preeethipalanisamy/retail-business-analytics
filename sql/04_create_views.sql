USE retail_analytics;

CREATE OR REPLACE VIEW v_sales_primary AS
SELECT f.*, p.stock_code, p.description, p.product_category,
       c.customer_id, co.country_name, d.date_value, d.calendar_year,
       d.calendar_quarter, d.calendar_month, d.month_name, d.weekday_name
FROM fact_transaction_line f
JOIN dim_product p ON p.product_key = f.product_key
JOIN dim_customer c ON c.customer_key = f.customer_key
JOIN dim_country co ON co.country_key = f.country_key
JOIN dim_date d ON d.date_key = f.date_key
WHERE f.is_positive_sales_line = 1;

CREATE OR REPLACE VIEW v_sales_deduplicated AS
SELECT * FROM v_sales_primary
WHERE is_positive_sales_line_deduplicated = 1;

CREATE OR REPLACE VIEW v_monthly_sales AS
SELECT DATE_FORMAT(s.date_value, '%Y-%m') AS year_month,
       SUM(s.line_value) AS revenue,
       SUM(s.quantity) AS units,
       COUNT(DISTINCT s.invoice_no) AS invoice_count,
       COUNT(DISTINCT NULLIF(s.customer_id, 0)) AS identified_customer_count,
       COUNT(*) AS transaction_lines,
       MAX(d.first_observed_sales_date) AS first_observed_date,
       MAX(d.last_observed_sales_date) AS last_observed_date,
       CASE WHEN MAX(d.is_full_calendar_boundary_month) = 1
            THEN 'full_calendar_boundaries'
            ELSE 'not_full_calendar_boundaries'
       END AS observation_span_status
FROM v_sales_primary s
JOIN dim_date d ON d.date_key = s.date_key
GROUP BY DATE_FORMAT(s.date_value, '%Y-%m');

CREATE OR REPLACE VIEW v_country_performance AS
SELECT country_name,
       SUM(line_value) AS revenue,
       SUM(quantity) AS units,
       COUNT(DISTINCT invoice_no) AS invoice_count,
       COUNT(DISTINCT NULLIF(customer_id, 0)) AS identified_customer_count,
       COUNT(*) AS transaction_lines,
       SUM(line_value) / NULLIF(COUNT(DISTINCT invoice_no), 0) AS average_invoice_value
FROM v_sales_primary
GROUP BY country_name;

CREATE OR REPLACE VIEW v_product_performance AS
SELECT stock_code, description, product_category,
       SUM(line_value) AS revenue,
       SUM(quantity) AS units,
       COUNT(DISTINCT invoice_no) AS invoice_count,
       COUNT(*) AS transaction_lines
FROM v_sales_primary
GROUP BY stock_code, description, product_category;

CREATE OR REPLACE VIEW v_customer_performance AS
SELECT customer_id,
       SUM(line_value) AS revenue,
       SUM(quantity) AS units,
       COUNT(DISTINCT invoice_no) AS invoice_count,
       SUM(line_value) / NULLIF(COUNT(DISTINCT invoice_no), 0) AS average_invoice_value,
       MIN(invoice_datetime) AS first_purchase,
       MAX(invoice_datetime) AS last_purchase
FROM v_sales_primary
WHERE customer_id <> 0
GROUP BY customer_id;

CREATE OR REPLACE VIEW v_cancellation_signals AS
SELECT f.invoice_no, f.invoice_datetime, p.stock_code, p.description,
       co.country_name, c.customer_id, f.quantity, f.unit_price, f.line_value,
       f.is_cancellation_invoice, f.is_negative_quantity
FROM fact_transaction_line f
JOIN dim_product p ON p.product_key = f.product_key
JOIN dim_customer c ON c.customer_key = f.customer_key
JOIN dim_country co ON co.country_key = f.country_key
WHERE f.is_cancellation_invoice = 1 OR f.is_negative_quantity = 1;
