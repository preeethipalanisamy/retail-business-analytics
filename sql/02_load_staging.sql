USE retail_analytics;

-- Generate this file with scripts/build_mysql_load_file.py.
-- Run from the project root, or replace this with the absolute path to retail_transactions.csv.
-- The builder writes missing values as empty CSV fields; NULLIF converts them to SQL NULL.
-- Run the MySQL client with --local-infile=1 and enable local_infile on the server.
DELETE FROM fact_transaction_line;
DELETE FROM stg_retail_transaction;

LOAD DATA LOCAL INFILE 'data/mysql_load/retail_transactions.csv'
INTO TABLE stg_retail_transaction
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' ENCLOSED BY '"' ESCAPED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@invoice_no, @stock_code, @description, @quantity, @invoice_datetime,
 @unit_price, @customer_id, @country_name, @source_sheet,
 @is_exact_duplicate, @is_cancellation_invoice, @is_negative_quantity,
 @is_zero_quantity, @is_negative_price, @is_zero_price, @has_valid_date,
 @has_valid_product_code, @is_unidentified_customer, @is_positive_sales_line,
 @is_positive_sales_line_deduplicated, @product_category)
SET invoice_no = NULLIF(@invoice_no, ''),
    stock_code = UPPER(NULLIF(TRIM(@stock_code), '')),
    description = NULLIF(@description, ''),
    quantity = NULLIF(@quantity, ''),
    invoice_datetime = NULLIF(@invoice_datetime, ''),
    unit_price = NULLIF(@unit_price, ''),
    customer_id = NULLIF(@customer_id, ''),
    country_name = NULLIF(@country_name, ''),
    source_sheet = NULLIF(@source_sheet, ''),
    is_exact_duplicate = IF(@is_exact_duplicate IN ('1','true','True'), 1, 0),
    is_cancellation_invoice = IF(@is_cancellation_invoice IN ('1','true','True'), 1, 0),
    is_negative_quantity = IF(@is_negative_quantity IN ('1','true','True'), 1, 0),
    is_zero_quantity = IF(@is_zero_quantity IN ('1','true','True'), 1, 0),
    is_negative_price = IF(@is_negative_price IN ('1','true','True'), 1, 0),
    is_zero_price = IF(@is_zero_price IN ('1','true','True'), 1, 0),
    has_valid_date = IF(@has_valid_date IN ('1','true','True'), 1, 0),
    has_valid_product_code = IF(@has_valid_product_code IN ('1','true','True'), 1, 0),
    is_unidentified_customer = IF(@is_unidentified_customer IN ('1','true','True'), 1, 0),
    is_positive_sales_line = IF(@is_positive_sales_line IN ('1','true','True'), 1, 0),
    is_positive_sales_line_deduplicated = IF(@is_positive_sales_line_deduplicated IN ('1','true','True'), 1, 0),
    product_category = @product_category;

SELECT COUNT(*) AS staging_rows_loaded FROM stg_retail_transaction;
