USE retail_analytics;

CREATE TABLE IF NOT EXISTS stg_retail_transaction (
    staging_row_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    invoice_no VARCHAR(20) NULL,
    stock_code VARCHAR(64) NULL,
    description VARCHAR(500) NULL,
    quantity DECIMAL(18,4) NULL,
    invoice_datetime DATETIME NULL,
    unit_price DECIMAL(18,4) NULL,
    customer_id BIGINT NULL,
    country_name VARCHAR(100) NULL,
    source_sheet VARCHAR(40) NULL,
    is_exact_duplicate TINYINT(1) NOT NULL DEFAULT 0,
    is_cancellation_invoice TINYINT(1) NOT NULL DEFAULT 0,
    is_negative_quantity TINYINT(1) NOT NULL DEFAULT 0,
    is_zero_quantity TINYINT(1) NOT NULL DEFAULT 0,
    is_negative_price TINYINT(1) NOT NULL DEFAULT 0,
    is_zero_price TINYINT(1) NOT NULL DEFAULT 0,
    has_valid_date TINYINT(1) NOT NULL DEFAULT 0,
    has_valid_product_code TINYINT(1) NOT NULL DEFAULT 0,
    is_unidentified_customer TINYINT(1) NOT NULL DEFAULT 0,
    is_positive_sales_line TINYINT(1) NOT NULL DEFAULT 0,
    is_positive_sales_line_deduplicated TINYINT(1) NOT NULL DEFAULT 0,
    product_category VARCHAR(64) NOT NULL,
    loaded_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (staging_row_id),
    KEY ix_stg_invoice (invoice_no),
    KEY ix_stg_customer (customer_id),
    KEY ix_stg_date (invoice_datetime),
    KEY ix_stg_stock (stock_code)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS dim_date (
    date_key INT NOT NULL,
    date_value DATE NULL,
    calendar_year SMALLINT NULL,
    calendar_quarter TINYINT NULL,
    calendar_month TINYINT NULL,
    month_name VARCHAR(12) NULL,
    day_of_month TINYINT NULL,
    weekday_name VARCHAR(12) NULL,
    `year_month` CHAR(7) NULL,
    month_start_date DATE NULL,
    month_end_date DATE NULL,
    first_observed_sales_date DATE NULL,
    last_observed_sales_date DATE NULL,
    is_full_calendar_boundary_month TINYINT(1) NULL,
    PRIMARY KEY (date_key),
    UNIQUE KEY uq_dim_date_value (date_value)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS dim_customer (
    customer_key BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    customer_id BIGINT NOT NULL,
    customer_type VARCHAR(30) NOT NULL DEFAULT 'identified',
    PRIMARY KEY (customer_key),
    UNIQUE KEY uq_dim_customer_id (customer_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS dim_country (
    country_key INT UNSIGNED NOT NULL AUTO_INCREMENT,
    country_name VARCHAR(100) NOT NULL,
    PRIMARY KEY (country_key),
    UNIQUE KEY uq_dim_country_name (country_name)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS dim_product (
    product_key BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    product_natural_key CHAR(64) NOT NULL,
    stock_code VARCHAR(64) NOT NULL,
    description VARCHAR(500) NOT NULL,
    product_category VARCHAR(64) NOT NULL,
    PRIMARY KEY (product_key),
    UNIQUE KEY uq_dim_product_natural_key (product_natural_key),
    KEY ix_dim_product_stock_code (stock_code),
    KEY ix_dim_product_category (product_category)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS fact_transaction_line (
    fact_line_key BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    source_staging_row_id BIGINT UNSIGNED NOT NULL,
    invoice_no VARCHAR(20) NOT NULL,
    product_key BIGINT UNSIGNED NOT NULL,
    customer_key BIGINT UNSIGNED NOT NULL DEFAULT 0,
    country_key INT UNSIGNED NOT NULL DEFAULT 0,
    date_key INT NOT NULL DEFAULT 0,
    invoice_datetime DATETIME NULL,
    quantity DECIMAL(18,4) NOT NULL,
    unit_price DECIMAL(18,4) NOT NULL,
    line_value DECIMAL(20,4) NOT NULL,
    is_exact_duplicate TINYINT(1) NOT NULL,
    is_cancellation_invoice TINYINT(1) NOT NULL,
    is_negative_quantity TINYINT(1) NOT NULL,
    is_zero_quantity TINYINT(1) NOT NULL,
    is_negative_price TINYINT(1) NOT NULL,
    is_zero_price TINYINT(1) NOT NULL,
    is_positive_sales_line TINYINT(1) NOT NULL,
    is_positive_sales_line_deduplicated TINYINT(1) NOT NULL,
    source_sheet VARCHAR(40) NULL,
    PRIMARY KEY (fact_line_key),
    UNIQUE KEY uq_fact_source_row (source_staging_row_id),
    KEY ix_fact_invoice (invoice_no),
    KEY ix_fact_date (date_key),
    KEY ix_fact_customer (customer_key),
    KEY ix_fact_product (product_key),
    KEY ix_fact_country (country_key),
    KEY ix_fact_primary_sales (is_positive_sales_line),
    CONSTRAINT fk_fact_staging FOREIGN KEY (source_staging_row_id) REFERENCES stg_retail_transaction(staging_row_id),
    CONSTRAINT fk_fact_product FOREIGN KEY (product_key) REFERENCES dim_product(product_key),
    CONSTRAINT fk_fact_customer FOREIGN KEY (customer_key) REFERENCES dim_customer(customer_key),
    CONSTRAINT fk_fact_country FOREIGN KEY (country_key) REFERENCES dim_country(country_key),
    CONSTRAINT fk_fact_date FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
) ENGINE=InnoDB;

-- Unknown members use stable surrogate keys and avoid NULL foreign keys.
SET SESSION sql_mode = CONCAT_WS(',', @@sql_mode, 'NO_AUTO_VALUE_ON_ZERO');
INSERT IGNORE INTO dim_date(date_key, date_value) VALUES (0, NULL);
INSERT IGNORE INTO dim_customer(customer_key, customer_id, customer_type) VALUES (0, 0, 'unknown_or_missing');
INSERT IGNORE INTO dim_country(country_key, country_name) VALUES (0, 'Unknown / missing');
