from pathlib import Path
import re
from scripts.build_mysql_load_file import OUTPUT_COLUMNS

ROOT = Path(__file__).resolve().parents[1]


def test_mysql_load_field_order_matches_exporter():
    sql = (ROOT / 'sql/02_load_staging.sql').read_text(encoding='utf-8')
    match = re.search(r'IGNORE 1 LINES\s*\((.*?)\)\s*SET', sql, flags=re.S)
    assert match, 'LOAD DATA field list not found'
    fields = [x.strip().lstrip('@') for x in match.group(1).replace('\n', ' ').split(',')]
    expected = [
        'invoice_no', 'stock_code', 'description', 'quantity', 'invoice_datetime',
        'unit_price', 'customer_id', 'country_name', 'source_sheet',
        'is_exact_duplicate', 'is_cancellation_invoice', 'is_negative_quantity',
        'is_zero_quantity', 'is_negative_price', 'is_zero_price', 'has_valid_date',
        'has_valid_product_code', 'is_unidentified_customer', 'is_positive_sales_line',
        'is_positive_sales_line_deduplicated', 'product_category'
    ]
    assert len(fields) == len(OUTPUT_COLUMNS) == len(expected)
    assert fields == expected
    assert "NULLIF(@customer_id, '')" in sql


def test_mysql_schema_and_validation_assets_exist():
    required = [
        'sql/00_create_database.sql', 'sql/01_create_tables.sql',
        'sql/02_load_staging.sql', 'sql/03_build_star_schema.sql',
        'sql/04_create_views.sql', 'sql/05_analytical_queries.sql',
        'sql/06_validation.sql', 'sql/07_acceptance_assertions.sql',
    ]
    for path in required:
        assert (ROOT / path).is_file()
    schema = (ROOT / 'sql/01_create_tables.sql').read_text(encoding='utf-8')
    for table in ['stg_retail_transaction', 'fact_transaction_line', 'dim_date', 'dim_customer', 'dim_country', 'dim_product']:
        assert f'CREATE TABLE IF NOT EXISTS {table}' in schema


def test_powerbi_identified_customer_measure_uses_filtered_fact_grain():
    dax = (ROOT / 'data/powerbi/measures.dax').read_text(encoding='utf-8')
    measure = dax.split('Identified Customers =', 1)[1].split('Average Invoice Value =', 1)[0]
    assert "DISTINCTCOUNT('Fact Transaction Line'[customer_key])" in measure
    assert "'Fact Transaction Line'[customer_key] <> 0" in measure
    assert "DISTINCTCOUNT('Dim Customer'[customer_id])" not in measure


def test_load_file_uses_empty_null_fields_and_preflight_validator():
    builder = (ROOT / 'scripts/build_mysql_load_file.py').read_text(encoding='utf-8')
    assert 'na_rep=""' in builder
    assert (ROOT / 'scripts/validate_mysql_load_file.py').is_file()
    assert (ROOT / 'reports/mysql_load_validation.json').is_file()



def test_mysql_date_dimension_is_continuous_and_has_month_coverage_metadata():
    schema = (ROOT / 'sql/01_create_tables.sql').read_text(encoding='utf-8')
    build = (ROOT / 'sql/03_build_star_schema.sql').read_text(encoding='utf-8')
    view = (ROOT / 'sql/04_create_views.sql').read_text(encoding='utf-8')
    for field in ['year_month', 'month_start_date', 'month_end_date', 'first_observed_sales_date', 'last_observed_sales_date', 'is_full_calendar_boundary_month']:
        assert field in schema
        assert field in build
    assert 'WITH RECURSIVE date_bounds AS' in build
    assert 'date_calendar(date_value, end_date) AS' in build
    assert 'DATE_ADD(date_value, INTERVAL 1 DAY)' in build
    assert 'MAX(d.is_full_calendar_boundary_month)' in view


def test_sql_rfm_uses_timestamp_recency_and_deterministic_ties():
    sql = (ROOT / 'sql/05_analytical_queries.sql').read_text(encoding='utf-8')
    assert 'TIMESTAMPDIFF(' in sql
    assert 'MAX(invoice_datetime)' in sql
    assert 'ORDER BY recency_days DESC, customer_id ASC' in sql
    assert 'ORDER BY frequency ASC, customer_id ASC' in sql
    assert 'ORDER BY monetary ASC, customer_id ASC' in sql
    assert "'Loyal/Active'" in sql
    assert "'Low Frequency'" in sql



def test_powerbi_has_boundary_aware_month_comparison_measures():
    dax = (ROOT / 'data/powerbi/measures.dax').read_text(encoding='utf-8')
    assert 'Sales Value - Full Calendar Boundary Months =' in dax
    assert 'Prior Month Sales Value - Full Calendar Boundary Months =' in dax
    assert 'MoM Growth - Full Calendar Boundary Months =' in dax
    assert "'Dim Date'[is_full_calendar_boundary_month]" in dax



def test_release32_relational_crosscheck_script_is_included():
    script = (ROOT / 'scripts/check_relational_model.py').read_text(encoding='utf-8')
    assert 'continuous_calendar_dates' in script
    assert 'sum(orphans.values())==0' in script
    assert (ROOT / 'reports/relational_model_crosscheck.json').is_file()



def test_mysql_acceptance_assertions_cover_continuous_date_dimension():
    sql = (ROOT / 'sql/07_acceptance_assertions.sql').read_text(encoding='utf-8')
    assert 'v_date_dimension_rows <> 739' in sql
    assert 'v_month_rows <> 25' in sql
    assert 'v_full_boundary_months <> 16' in sql
    assert 'v_partial_boundary_months <> 9' in sql
