USE retail_analytics;

-- 01. Executive KPI baseline: duplicates are retained and flagged in the primary population.
SELECT
    COUNT(*) AS sales_lines,
    ROUND(SUM(line_value), 2) AS sales_value_gbp,
    SUM(quantity) AS units_sold,
    COUNT(DISTINCT invoice_no) AS invoices,
    COUNT(DISTINCT NULLIF(customer_id, 0)) AS identified_customers
FROM v_sales_primary;

-- 02. Duplicate-inclusive primary versus deduplicated sensitivity.
SELECT
    'Primary (duplicates retained)' AS scenario,
    COUNT(*) AS sales_lines,
    ROUND(SUM(line_value), 2) AS sales_value_gbp,
    SUM(quantity) AS units,
    COUNT(DISTINCT invoice_no) AS invoices
FROM v_sales_primary
UNION ALL
SELECT
    'Deduplicated sensitivity',
    COUNT(*),
    ROUND(SUM(line_value), 2),
    SUM(quantity),
    COUNT(DISTINCT invoice_no)
FROM v_sales_deduplicated;

-- 03. Monthly sales and month-over-month movement.
WITH monthly AS (
    SELECT DATE_FORMAT(date_value, '%Y-%m') AS year_month,
           SUM(line_value) AS sales_value
    FROM v_sales_primary
    GROUP BY DATE_FORMAT(date_value, '%Y-%m')
),
lagged AS (
    SELECT year_month, sales_value,
           LAG(sales_value) OVER (ORDER BY year_month) AS prior_month_sales
    FROM monthly
)
SELECT year_month,
       ROUND(sales_value, 2) AS sales_value_gbp,
       ROUND(prior_month_sales, 2) AS prior_month_sales_gbp,
       ROUND(sales_value - prior_month_sales, 2) AS sales_change_gbp,
       ROUND((sales_value - prior_month_sales) / NULLIF(prior_month_sales, 0) * 100, 2) AS mom_change_pct
FROM lagged
ORDER BY year_month;

-- 04. Country contribution and cumulative sales share.
WITH country_sales AS (
    SELECT country_name, SUM(line_value) AS sales_value
    FROM v_sales_primary
    GROUP BY country_name
),
ranked AS (
    SELECT country_name, sales_value,
           sales_value / SUM(sales_value) OVER () AS sales_share,
           SUM(sales_value) OVER (
               ORDER BY sales_value DESC
               ROWS UNBOUNDED PRECEDING
           ) / SUM(sales_value) OVER () AS cumulative_sales_share,
           DENSE_RANK() OVER (ORDER BY sales_value DESC) AS sales_rank
    FROM country_sales
)
SELECT country_name,
       ROUND(sales_value, 2) AS sales_value_gbp,
       ROUND(sales_share * 100, 2) AS sales_share_pct,
       ROUND(cumulative_sales_share * 100, 2) AS cumulative_sales_share_pct,
       sales_rank
FROM ranked
ORDER BY sales_rank;

-- 05. Top ten merchandise products. Stock codes are normalized to uppercase during ingestion.
SELECT stock_code, description,
       ROUND(SUM(line_value), 2) AS sales_value_gbp,
       SUM(quantity) AS units,
       COUNT(DISTINCT invoice_no) AS invoices
FROM v_sales_primary
WHERE product_category = 'merchandise'
GROUP BY stock_code, description
ORDER BY sales_value_gbp DESC
LIMIT 10;

-- 06. Product-category contribution. Categories are analyst-defined rules.
SELECT product_category,
       ROUND(SUM(line_value), 2) AS sales_value_gbp,
       ROUND(SUM(line_value) / (SELECT SUM(line_value) FROM v_sales_primary) * 100, 2) AS total_sales_share_pct
FROM v_sales_primary
GROUP BY product_category
ORDER BY sales_value_gbp DESC;

-- 07. Customer purchase-frequency distribution.
WITH customer_orders AS (
    SELECT customer_id,
           COUNT(DISTINCT invoice_no) AS invoice_count,
           SUM(line_value) AS sales_value
    FROM v_sales_primary
    WHERE customer_id <> 0
    GROUP BY customer_id
)
SELECT CASE
           WHEN invoice_count = 1 THEN '1 invoice'
           WHEN invoice_count BETWEEN 2 AND 5 THEN '2-5 invoices'
           WHEN invoice_count BETWEEN 6 AND 10 THEN '6-10 invoices'
           ELSE '11+ invoices'
       END AS purchase_frequency_band,
       COUNT(*) AS customers,
       ROUND(SUM(sales_value), 2) AS sales_value_gbp
FROM customer_orders
GROUP BY purchase_frequency_band
ORDER BY MIN(invoice_count);

-- 08. Customer sales concentration by decile (highest-spending customers first).
WITH customer_sales AS (
    SELECT customer_id, SUM(line_value) AS sales_value
    FROM v_sales_primary
    WHERE customer_id <> 0
    GROUP BY customer_id
),
deciles AS (
    SELECT customer_id, sales_value,
           NTILE(10) OVER (ORDER BY sales_value DESC, customer_id ASC) AS revenue_decile
    FROM customer_sales
)
SELECT revenue_decile,
       COUNT(*) AS customers,
       ROUND(SUM(sales_value), 2) AS sales_value_gbp,
       ROUND(SUM(sales_value) / (SELECT SUM(sales_value) FROM customer_sales) * 100, 2) AS sales_share_pct
FROM deciles
GROUP BY revenue_decile
ORDER BY revenue_decile;

-- 09. RFM scoring and canonical five-segment taxonomy.
-- Snapshot date is one day after the last observed primary-sales timestamp.
WITH customer_rfm AS (
    SELECT customer_id,
           TIMESTAMPDIFF(
               DAY,
               MAX(invoice_datetime),
               (SELECT DATE_ADD(MAX(invoice_datetime), INTERVAL 1 DAY)
                FROM v_sales_primary WHERE customer_id <> 0)
           ) AS recency_days,
           COUNT(DISTINCT invoice_no) AS frequency,
           SUM(line_value) AS monetary
    FROM v_sales_primary
    WHERE customer_id <> 0
    GROUP BY customer_id
),
scored AS (
    SELECT customer_id, recency_days, frequency, monetary,
           NTILE(5) OVER (ORDER BY recency_days DESC, customer_id ASC) AS r_score,
           NTILE(5) OVER (ORDER BY frequency ASC, customer_id ASC) AS f_score,
           NTILE(5) OVER (ORDER BY monetary ASC, customer_id ASC) AS m_score
    FROM customer_rfm
)
SELECT customer_id, recency_days, frequency,
       ROUND(monetary, 2) AS monetary_gbp,
       r_score, f_score, m_score,
       CONCAT(r_score, f_score, m_score) AS rfm_score,
       CASE
           WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
           WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal/Active'
           WHEN r_score <= 2 AND f_score >= 3 THEN 'At Risk'
           WHEN f_score = 1 THEN 'Low Frequency'
           ELSE 'Others'
       END AS rfm_segment
FROM scored
ORDER BY monetary DESC;

-- 10. Monthly cohort retention by first observed purchase month.
WITH customer_months AS (
    SELECT DISTINCT customer_id, DATE_FORMAT(date_value, '%Y-%m-01') AS order_month
    FROM v_sales_primary
    WHERE customer_id <> 0
),
cohort_assign AS (
    SELECT customer_id, order_month,
           MIN(order_month) OVER (PARTITION BY customer_id) AS cohort_month
    FROM customer_months
),
cohort_counts AS (
    SELECT cohort_month, order_month,
           TIMESTAMPDIFF(MONTH, cohort_month, order_month) + 1 AS cohort_index,
           COUNT(DISTINCT customer_id) AS customers
    FROM cohort_assign
    GROUP BY cohort_month, order_month
),
cohort_sizes AS (
    SELECT cohort_month, customers AS cohort_size
    FROM cohort_counts
    WHERE cohort_index = 1
)
SELECT cc.cohort_month, cc.order_month, cc.cohort_index,
       cc.customers, cs.cohort_size,
       ROUND(cc.customers / NULLIF(cs.cohort_size, 0) * 100, 2) AS retention_pct
FROM cohort_counts cc
JOIN cohort_sizes cs USING (cohort_month)
ORDER BY cc.cohort_month, cc.cohort_index;

-- 11. Weekday and invoice-hour patterns.
SELECT DAYNAME(invoice_datetime) AS weekday_name,
       HOUR(invoice_datetime) AS invoice_hour,
       ROUND(SUM(line_value), 2) AS sales_value_gbp,
       COUNT(DISTINCT invoice_no) AS invoices,
       COUNT(*) AS transaction_lines
FROM v_sales_primary
GROUP BY DAYOFWEEK(invoice_datetime), DAYNAME(invoice_datetime), HOUR(invoice_datetime)
ORDER BY DAYOFWEEK(invoice_datetime), invoice_hour;

-- 12. High-quantity review candidates. Screening only; these rows are not automatically removed.
SELECT f.invoice_no, f.invoice_datetime, p.stock_code, p.description,
       c.customer_id, co.country_name, f.quantity, f.unit_price, f.line_value
FROM fact_transaction_line f
JOIN dim_product p ON p.product_key = f.product_key
JOIN dim_customer c ON c.customer_key = f.customer_key
JOIN dim_country co ON co.country_key = f.country_key
WHERE f.is_positive_sales_line = 1
  AND f.quantity >= 1000
ORDER BY f.quantity DESC;
