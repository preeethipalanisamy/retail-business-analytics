USE retail_analytics;

-- The fact table is rebuilt from staging on each run. Dimensions use INSERT IGNORE
-- so stable surrogate keys remain valid. Use a fresh schema for a clean full reload.
DELETE FROM fact_transaction_line;

INSERT IGNORE INTO dim_customer(customer_id, customer_type)
SELECT DISTINCT customer_id, 'identified'
FROM stg_retail_transaction
WHERE customer_id IS NOT NULL;

INSERT IGNORE INTO dim_country(country_name)
SELECT DISTINCT country_name
FROM stg_retail_transaction
WHERE country_name IS NOT NULL AND country_name <> '';

INSERT IGNORE INTO dim_product(product_natural_key, stock_code, description, product_category)
SELECT DISTINCT
       SHA2(CONCAT(COALESCE(stock_code,''), CHAR(31), COALESCE(description,'')), 256),
       COALESCE(stock_code, ''), COALESCE(description, ''), product_category
FROM stg_retail_transaction;

-- Build a continuous calendar, not only dates that happen to contain transactions.
-- The source spans fewer than 1,000 days; the session recursion limit is raised
-- defensively so the calendar can be generated in one deterministic statement.
SET SESSION cte_max_recursion_depth = 2000;

INSERT IGNORE INTO dim_date(
    date_key, date_value, calendar_year, calendar_quarter, calendar_month,
    month_name, day_of_month, weekday_name, `year_month`, month_start_date,
    month_end_date, first_observed_sales_date, last_observed_sales_date,
    is_full_calendar_boundary_month
)
WITH RECURSIVE date_bounds AS (
    SELECT MIN(DATE(invoice_datetime)) AS start_date,
           MAX(DATE(invoice_datetime)) AS end_date
    FROM stg_retail_transaction
    WHERE has_valid_date = 1
), date_calendar(date_value, end_date) AS (
    SELECT start_date, end_date FROM date_bounds
    UNION ALL
    SELECT DATE_ADD(date_value, INTERVAL 1 DAY), end_date
    FROM date_calendar
    WHERE date_value < end_date
), monthly_sales_span AS (
    SELECT DATE_FORMAT(invoice_datetime, '%Y-%m') AS year_month,
           MIN(DATE(invoice_datetime)) AS first_observed_sales_date,
           MAX(DATE(invoice_datetime)) AS last_observed_sales_date
    FROM stg_retail_transaction
    WHERE is_positive_sales_line = 1
    GROUP BY DATE_FORMAT(invoice_datetime, '%Y-%m')
)
SELECT
    CAST(DATE_FORMAT(cal.date_value, '%Y%m%d') AS UNSIGNED),
    cal.date_value,
    YEAR(cal.date_value),
    QUARTER(cal.date_value),
    MONTH(cal.date_value),
    MONTHNAME(cal.date_value),
    DAY(cal.date_value),
    DAYNAME(cal.date_value),
    DATE_FORMAT(cal.date_value, '%Y-%m'),
    STR_TO_DATE(CONCAT(DATE_FORMAT(cal.date_value, '%Y-%m'), '-01'), '%Y-%m-%d'),
    LAST_DAY(cal.date_value),
    span.first_observed_sales_date,
    span.last_observed_sales_date,
    CASE
      WHEN span.first_observed_sales_date = STR_TO_DATE(CONCAT(DATE_FORMAT(cal.date_value, '%Y-%m'), '-01'), '%Y-%m-%d')
       AND span.last_observed_sales_date = LAST_DAY(cal.date_value)
      THEN 1 ELSE 0
    END
FROM date_calendar cal
LEFT JOIN monthly_sales_span span
  ON span.year_month = DATE_FORMAT(cal.date_value, '%Y-%m');

INSERT INTO fact_transaction_line (
    source_staging_row_id, invoice_no, product_key, customer_key, country_key,
    date_key, invoice_datetime, quantity, unit_price, line_value,
    is_exact_duplicate, is_cancellation_invoice, is_negative_quantity,
    is_zero_quantity, is_negative_price, is_zero_price,
    is_positive_sales_line, is_positive_sales_line_deduplicated, source_sheet
)
SELECT
    s.staging_row_id,
    s.invoice_no,
    p.product_key,
    COALESCE(c.customer_key, 0),
    COALESCE(co.country_key, 0),
    COALESCE(d.date_key, 0),
    s.invoice_datetime,
    s.quantity,
    s.unit_price,
    s.quantity * s.unit_price,
    s.is_exact_duplicate,
    s.is_cancellation_invoice,
    s.is_negative_quantity,
    s.is_zero_quantity,
    s.is_negative_price,
    s.is_zero_price,
    s.is_positive_sales_line,
    s.is_positive_sales_line_deduplicated,
    s.source_sheet
FROM stg_retail_transaction s
JOIN dim_product p
  ON p.product_natural_key = SHA2(CONCAT(COALESCE(s.stock_code,''), CHAR(31), COALESCE(s.description,'')), 256)
LEFT JOIN dim_customer c ON c.customer_id = s.customer_id
LEFT JOIN dim_country co ON co.country_name = s.country_name
LEFT JOIN dim_date d ON d.date_value = DATE(s.invoice_datetime);

SELECT COUNT(*) AS fact_rows_loaded FROM fact_transaction_line;
