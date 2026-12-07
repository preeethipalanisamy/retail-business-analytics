import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def test_verified_release3_audit_baseline():
    audit_path = ROOT / "reports" / "pipeline_audit.json"
    assert audit_path.exists(), "Run/build the analytical outputs before this report-level test"
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    assert audit["release"] == "3.0"
    assert audit["raw_rows"] == 1_067_371
    assert audit["primary_sales"]["rows"] == 1_041_670
    assert round(audit["primary_sales"]["revenue"], 3) == 20_972_594.568
    assert audit["primary_sales"]["units"] == 11_420_305
    assert audit["primary_sales"]["invoices"] == 40_077
    assert audit["primary_sales"]["identified_customers"] == 5_878
    assert audit["deduplicated_sensitivity"]["rows"] == 1_007_913
    assert round(audit["deduplicated_sensitivity"]["revenue"], 3) == 20_476_260.448
    assert audit["positive_sales_duplicate_rows_retained"] == 33_757


def test_duplicate_sensitivity_report_reconciles():
    path = ROOT / "reports" / "duplicate_sensitivity.csv"
    assert path.exists()
    report = pd.read_csv(path)
    assert report.shape[0] == 2
    assert round(report.iloc[0]["revenue_difference_vs_deduplicated"], 3) == 496_334.120
    assert report.iloc[0]["invoices"] == report.iloc[1]["invoices"] == 40_077


def test_powerbi_aggregate_extracts_exist():
    required = [
        "pbi_monthly_sales.csv", "pbi_country_performance.csv",
        "pbi_merchandise_performance.csv", "pbi_customer_performance.csv",
        "pbi_rfm_segments.csv", "pbi_cohort_retention.csv",
    ]
    for name in required:
        assert (ROOT / "data" / "powerbi" / name).exists()


def test_monthly_observation_windows_flag_all_shortened_decembers():
    monthly = pd.read_csv(ROOT / "data" / "processed" / "monthly_sales.csv")
    dec = monthly[monthly["YearMonth"].astype(str).str.endswith("-12")]
    assert dec.shape[0] == 3
    actual = dict(zip(dec["YearMonth"].astype(str), dec["LastObservedDate"].astype(str)))
    assert actual == {"2009-12": "2009-12-23", "2010-12": "2010-12-23", "2011-12": "2011-12-09"}
    assert dec["ObservationSpanStatus"].eq("not_full_calendar_boundaries").all()


def test_powerbi_monthly_extract_has_observation_span_fields():
    monthly = pd.read_csv(ROOT / "data" / "powerbi" / "pbi_monthly_sales.csv")
    assert {"FirstObservedDate", "LastObservedDate", "ObservationSpanStatus"}.issubset(monthly.columns)
    assert len(monthly) == 25


def test_relational_model_crosscheck_report_is_explicit_and_reconciled():
    import json
    report = json.loads((ROOT / "reports" / "relational_model_crosscheck.json").read_text(encoding="utf-8"))
    assert report["status"] == "PASS"
    assert report["fact_rows"] == 1_067_371
    assert report["primary_sales"]["rows"] == 1_041_670
    assert report["primary_sales"]["identified_customers"] == 5_878
    assert sum(report["orphan_dimension_keys"].values()) == 0
    assert report["dimension_rows"]["dim_date_including_unknown"] == 740
    assert report["monthly_reconciliation"]["months_matching_python_extract"] == 25
    assert "not MySQL execution" in report["purpose"]
