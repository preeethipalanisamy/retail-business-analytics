USE retail_analytics;

-- Fail-fast acceptance checks for the Release 3.2 analytical and date-dimension baseline.
-- Run only after scripts 01 through 04 have completed successfully.
DELIMITER $$
DROP PROCEDURE IF EXISTS assert_retail_release3_baseline$$
CREATE PROCEDURE assert_retail_release3_baseline()
BEGIN
    DECLARE v_staging BIGINT DEFAULT 0;
    DECLARE v_fact BIGINT DEFAULT 0;
    DECLARE v_primary_rows BIGINT DEFAULT 0;
    DECLARE v_primary_revenue DECIMAL(24,3) DEFAULT 0;
    DECLARE v_primary_units DECIMAL(24,0) DEFAULT 0;
    DECLARE v_primary_invoices BIGINT DEFAULT 0;
    DECLARE v_primary_customers BIGINT DEFAULT 0;
    DECLARE v_dedup_rows BIGINT DEFAULT 0;
    DECLARE v_dedup_revenue DECIMAL(24,3) DEFAULT 0;
    DECLARE v_duplicate_rows BIGINT DEFAULT 0;
    DECLARE v_positive_duplicate_rows BIGINT DEFAULT 0;
    DECLARE v_orphans BIGINT DEFAULT 0;
    DECLARE v_date_dimension_rows BIGINT DEFAULT 0;
    DECLARE v_month_rows BIGINT DEFAULT 0;
    DECLARE v_full_boundary_months BIGINT DEFAULT 0;
    DECLARE v_partial_boundary_months BIGINT DEFAULT 0;
    DECLARE v_min_calendar_date DATE DEFAULT NULL;
    DECLARE v_max_calendar_date DATE DEFAULT NULL;

    SELECT COUNT(*) INTO v_staging FROM stg_retail_transaction;
    SELECT COUNT(*) INTO v_fact FROM fact_transaction_line;
    SELECT COUNT(*), ROUND(SUM(line_value),3), SUM(quantity),
           COUNT(DISTINCT invoice_no), COUNT(DISTINCT NULLIF(customer_id,0))
      INTO v_primary_rows, v_primary_revenue, v_primary_units,
           v_primary_invoices, v_primary_customers
      FROM v_sales_primary;
    SELECT COUNT(*), ROUND(SUM(line_value),3)
      INTO v_dedup_rows, v_dedup_revenue
      FROM v_sales_deduplicated;
    SELECT SUM(is_exact_duplicate),
           SUM(is_exact_duplicate = 1 AND is_positive_sales_line = 1)
      INTO v_duplicate_rows, v_positive_duplicate_rows
      FROM fact_transaction_line;
    SELECT COUNT(*), MIN(date_value), MAX(date_value)
      INTO v_date_dimension_rows, v_min_calendar_date, v_max_calendar_date
      FROM dim_date WHERE date_key <> 0;
    SELECT COUNT(*),
           SUM(observation_span_status = 'full_calendar_boundaries'),
           SUM(observation_span_status = 'not_full_calendar_boundaries')
      INTO v_month_rows, v_full_boundary_months, v_partial_boundary_months
      FROM v_monthly_sales;

    SELECT
        (SELECT COUNT(*) FROM fact_transaction_line f LEFT JOIN dim_product d ON d.product_key=f.product_key WHERE d.product_key IS NULL)
      + (SELECT COUNT(*) FROM fact_transaction_line f LEFT JOIN dim_customer d ON d.customer_key=f.customer_key WHERE d.customer_key IS NULL)
      + (SELECT COUNT(*) FROM fact_transaction_line f LEFT JOIN dim_country d ON d.country_key=f.country_key WHERE d.country_key IS NULL)
      + (SELECT COUNT(*) FROM fact_transaction_line f LEFT JOIN dim_date d ON d.date_key=f.date_key WHERE d.date_key IS NULL)
      INTO v_orphans;

    IF v_staging <> 1067371 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Release 3.2 acceptance failed: staging row count';
    END IF;
    IF v_fact <> 1067371 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Release 3.2 acceptance failed: fact row count';
    END IF;
    IF v_primary_rows <> 1041670 OR v_primary_revenue <> 20972594.568 OR v_primary_units <> 11420305
       OR v_primary_invoices <> 40077 OR v_primary_customers <> 5878 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Release 3.2 acceptance failed: primary sales reconciliation';
    END IF;
    IF v_dedup_rows <> 1007913 OR v_dedup_revenue <> 20476260.448 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Release 3.2 acceptance failed: deduplicated sensitivity';
    END IF;
    IF v_duplicate_rows <> 34335 OR v_positive_duplicate_rows <> 33757 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Release 3.2 acceptance failed: duplicate flag counts';
    END IF;
    IF v_orphans <> 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Release 3.2 acceptance failed: orphan dimension keys';
    END IF;
    IF v_date_dimension_rows <> 739 OR v_min_calendar_date <> '2009-12-01' OR v_max_calendar_date <> '2011-12-09' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Release 3.2 acceptance failed: continuous date dimension';
    END IF;
    IF v_month_rows <> 25 OR v_full_boundary_months <> 16 OR v_partial_boundary_months <> 9 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Release 3.2 acceptance failed: monthly observation-boundary metadata';
    END IF;

    SELECT 'PASS' AS acceptance_status,
           v_staging AS staging_rows, v_fact AS fact_rows,
           v_primary_rows AS primary_sales_rows, v_primary_revenue AS primary_sales_value,
           v_primary_units AS primary_units, v_primary_invoices AS primary_invoices,
           v_primary_customers AS identified_customers,
           v_dedup_rows AS deduplicated_rows, v_dedup_revenue AS deduplicated_sales_value,
           v_duplicate_rows AS duplicate_rows, v_positive_duplicate_rows AS positive_duplicate_rows,
           v_orphans AS orphan_dimension_keys,
           v_date_dimension_rows AS calendar_date_rows,
           v_min_calendar_date AS first_calendar_date,
           v_max_calendar_date AS last_calendar_date,
           v_month_rows AS observed_months,
           v_full_boundary_months AS full_calendar_boundary_months,
           v_partial_boundary_months AS partial_calendar_boundary_months;
END$$
CALL assert_retail_release3_baseline()$$
DROP PROCEDURE assert_retail_release3_baseline$$
DELIMITER ;
