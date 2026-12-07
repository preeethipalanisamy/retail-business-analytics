USE retail_analytics;

-- 1. Executive KPI summary: primary scenario retains exact duplicates.
SELECT COUNT(*) AS sales_lines,
       SUM(line_value) AS sales_value_not_profit,
       SUM(quantity) AS units_sold,
       COUNT(DISTINCT invoice_no) AS invoices,
       COUNT(DISTINCT NULLIF(customer_id, 0)) AS identified_customers
FROM v_sales_primary;

-- 2. Duplicate-inclusive versus deduplicated sensitivity.
SELECT 'duplicate_inclusive_primary' AS scenario, COUNT(*) AS row_count,
       SUM(line_value) AS revenue, SUM(quantity) AS units,
       COUNT(DISTINCT invoice_no) AS invoices
FROM v_sales_primary
UNION ALL
SELECT 'deduplicated_sensitivity', COUNT(*), SUM(line_value), SUM(quantity),
       COUNT(DISTINCT invoice_no)
FROM v_sales_deduplicated;

-- 3. Monthly revenue and month-over-month movement.
WITH monthly AS (
    SELECT DATE_FORMAT(date_value, '%Y-%m') AS `year_month`,
           SUM(line_value) AS revenue
    FROM v_sales_primary
    GROUP BY DATE_FORMAT(date_value, '%Y-%m')
), lagged AS (
    SELECT `year_month`, revenue,
           LAG(revenue) OVER (ORDER BY `year_month`) AS prior_month_revenue
    FROM monthly
)
SELECT `year_month`, revenue, prior_month_revenue,
       revenue - prior_month_revenue AS revenue_change,
       (revenue - prior_month_revenue) / NULLIF(prior_month_revenue, 0) AS mom_growth_rate
FROM lagged ORDER BY `year_month`;

-- 4. Country contribution and cumulative revenue share.
WITH country AS (
    SELECT country_name, SUM(line_value) AS revenue
    FROM v_sales_primary GROUP BY country_name
), ranked AS (
    SELECT country_name, revenue,
           revenue / SUM(revenue) OVER () AS revenue_share,
           SUM(revenue) OVER (ORDER BY revenue DESC rows UNBOUNDED PRECEDING)
             / SUM(revenue) OVER () AS cumulative_revenue_share,
           DENSE_RANK() OVER (ORDER BY revenue DESC) AS revenue_rank
    FROM country
)
SELECT * FROM ranked ORDER BY revenue_rank;

-- 5. Top ten physical merchandise items; excludes operational categories.
SELECT stock_code, description, SUM(line_value) AS revenue,
       SUM(quantity) AS units, COUNT(DISTINCT invoice_no) AS invoices
FROM v_sales_primary
WHERE product_category = 'merchandise'
GROUP BY stock_code, description
ORDER BY revenue DESC LIMIT 10;

-- 6. Revenue by reporting category; all primary sales still reconcile to total.
SELECT product_category, SUM(line_value) AS revenue,
       SUM(line_value) / (SELECT SUM(line_value) FROM v_sales_primary) AS total_sales_share
FROM v_sales_primary GROUP BY product_category ORDER BY revenue DESC;

-- 7. Customer repeat-purchase distribution.
WITH customer_orders AS (
    SELECT customer_id, COUNT(DISTINCT invoice_no) AS invoice_count,
           SUM(line_value) AS revenue
    FROM v_sales_primary WHERE customer_id <> 0 GROUP BY customer_id
)
SELECT CASE WHEN invoice_count = 1 THEN '1 invoice'
            WHEN invoice_count BETWEEN 2 AND 5 THEN '2-5 invoices'
            WHEN invoice_count BETWEEN 6 AND 10 THEN '6-10 invoices'
            ELSE '11+ invoices' END AS purchase_frequency_band,
       COUNT(*) AS customers, SUM(revenue) AS revenue
FROM customer_orders
GROUP BY purchase_frequency_band
ORDER BY FIELD(purchase_frequency_band, '1 invoice', '2-5 invoices', '6-10 invoices', '11+ invoices');

-- 8. Customer revenue concentration (deciles).
WITH customer_revenue AS (
    SELECT customer_id, SUM(line_value) AS revenue
    FROM v_sales_primary WHERE customer_id <> 0 GROUP BY customer_id
), deciles AS (
    SELECT customer_id, revenue, NTILE(10) OVER (ORDER BY revenue DESC) AS revenue_decile
    FROM customer_revenue
)
SELECT revenue_decile, COUNT(*) AS customers, SUM(revenue) AS revenue,
       SUM(revenue) / (SELECT SUM(revenue) FROM customer_revenue) AS revenue_share
FROM deciles GROUP BY revenue_decile ORDER BY revenue_decile;

-- 9. RFM scores (quintile-based; descriptive, not predictive).
WITH customer_rfm AS (
    SELECT customer_id,
           TIMESTAMPDIFF(DAY, MAX(invoice_datetime),
               (SELECT DATE_ADD(MAX(invoice_datetime), INTERVAL 1 DAY) FROM v_sales_primary WHERE customer_id <> 0)) AS recency_days,
           COUNT(DISTINCT invoice_no) AS frequency,
           SUM(line_value) AS monetary
    FROM v_sales_primary WHERE customer_id <> 0 GROUP BY customer_id
), scored AS (
    SELECT customer_id, recency_days, frequency, monetary,
           NTILE(5) OVER (ORDER BY recency_days DESC, customer_id DESC) AS r_score,
           NTILE(5) OVER (ORDER BY frequency ASC, customer_id ASC) AS f_score,
           NTILE(5) OVER (ORDER BY monetary ASC, customer_id ASC) AS m_score
    FROM customer_rfm
)
SELECT *, CONCAT(r_score, f_score, m_score) AS rfm_score,
       CASE WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
            WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal/Active'
            WHEN r_score <= 2 AND f_score >= 3 THEN 'At Risk'
            WHEN f_score = 1 THEN 'Low Frequency'
            ELSE 'Others' END AS rfm_segment
FROM scored ORDER BY monetary DESC;

-- 10. Monthly cohort retention by first observed purchase month.
WITH customer_months AS (
    SELECT DISTINCT customer_id, DATE_FORMAT(date_value, '%Y-%m-01') AS order_month
    FROM v_sales_primary WHERE customer_id <> 0
), cohort_assign AS (
    SELECT customer_id, order_month,
           MIN(order_month) OVER (PARTITION BY customer_id) AS cohort_month
    FROM customer_months
), cohort_counts AS (
    SELECT cohort_month, order_month,
           TIMESTAMPDIFF(MONTH, cohort_month, order_month) + 1 AS cohort_index,
           COUNT(DISTINCT customer_id) AS customers
    FROM cohort_assign GROUP BY cohort_month, order_month
), cohort_size AS (
    SELECT cohort_month, customers AS cohort_size
    FROM cohort_counts WHERE cohort_index = 1
)
SELECT cc.cohort_month, cc.order_month, cc.cohort_index, cc.customers,
       cs.cohort_size, cc.customers / NULLIF(cs.cohort_size, 0) AS retention_rate
FROM cohort_counts cc JOIN cohort_size cs USING (cohort_month)
ORDER BY cc.cohort_month, cc.cohort_index;

SELECT
    'duplicate_inclusive_primary' AS scenario,
    COUNT(*) AS row_count,
    SUM(line_value) AS revenue,
    SUM(quantity) AS units,
    COUNT(DISTINCT invoice_no) AS invoices
FROM v_sales_primary

UNION ALL

SELECT
    'deduplicated_primary' AS scenario,
    COUNT(*) AS row_count,
    SUM(line_value) AS revenue,
    SUM(quantity) AS units,
    COUNT(DISTINCT invoice_no) AS invoices
FROM v_sales_deduplicated;

USE retail_analytics;

-- 12. Day-of-week and hour patterns.
SELECT
    DAYNAME(invoice_datetime) AS weekday_name,
    HOUR(invoice_datetime) AS invoice_hour,
    SUM(line_value) AS revenue,
    COUNT(DISTINCT invoice_no) AS invoices,
    COUNT(*) AS transaction_lines
FROM v_sales_primary
GROUP BY
    DAYOFWEEK(invoice_datetime),
    DAYNAME(invoice_datetime),
    HOUR(invoice_datetime)
ORDER BY
    DAYOFWEEK(invoice_datetime),
    invoice_hour;

-- 13. High-quantity screening candidates; review only, do not auto-delete.
SELECT f.invoice_no, f.invoice_datetime, p.stock_code, p.description,
       c.customer_id, co.country_name, f.quantity, f.unit_price, f.line_value
FROM fact_transaction_line f
JOIN dim_product p ON p.product_key=f.product_key
JOIN dim_customer c ON c.customer_key=f.customer_key
JOIN dim_country co ON co.country_key=f.country_key
WHERE f.is_positive_sales_line=1 AND f.quantity >= 1000
ORDER BY f.quantity DESC;
