"""Fast static and report-level checks for the project package."""
from __future__ import annotations
import json
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]

def main():
    audit = json.loads((ROOT / "reports/pipeline_audit.json").read_text(encoding="utf-8"))
    assert audit["raw_rows"] == 1_067_371
    assert audit["primary_sales"]["rows"] == 1_041_670
    assert audit["deduplicated_sensitivity"]["rows"] == 1_007_913
    assert audit["primary_sales"]["invoices"] == audit["deduplicated_sensitivity"]["invoices"] == 40_077
    assert audit["positive_sales_duplicate_rows_retained"] == 33_757
    sens = pd.read_csv(ROOT / "reports/duplicate_sensitivity.csv")
    assert len(sens) == 2
    assert round(float(sens.iloc[0]["revenue_difference_vs_deduplicated"]), 3) == 496_334.120
    assert (ROOT / "data/processed/merchandise_performance.csv").exists()
    monthly = pd.read_csv(ROOT / "data/processed/monthly_sales.csv")
    dec = monthly[monthly["YearMonth"].astype(str).str.endswith("-12")]
    assert len(dec) == 3
    assert set(dec["LastObservedDate"].astype(str)) == {"2009-12-23", "2010-12-23", "2011-12-09"}
    assert (ROOT / "reports/mysql_load_validation.json").exists()
    crosscheck = json.loads((ROOT / "reports/relational_model_crosscheck.json").read_text(encoding="utf-8"))
    assert crosscheck["status"] == "PASS" and sum(crosscheck["orphan_dimension_keys"].values()) == 0
    assert crosscheck["dimension_rows"]["dim_date_including_unknown"] == 740
    assert crosscheck["monthly_reconciliation"]["months_matching_python_extract"] == 25
    assert (ROOT / "sql/07_acceptance_assertions.sql").exists()
    assert (ROOT / "data/powerbi/pbi_monthly_sales.csv").exists()
    print("Release checks passed")

if __name__ == "__main__": main()
