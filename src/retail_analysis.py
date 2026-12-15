"""Online Retail II analysis pipeline.

Primary sales definition: non-cancellation invoice, positive quantity and price,
valid invoice date and non-empty stock code. Exact duplicates are flagged, not
silently removed. A separate deduplicated sensitivity scenario is generated.
Revenue is quantity * unit price, not profit.
"""
from __future__ import annotations
import argparse, json, logging
from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd

EXPECTED = ["Invoice", "StockCode", "Description", "Quantity", "InvoiceDate", "Price", "Customer ID", "Country"]
LOG = logging.getLogger("retail_analysis")


def json_safe(value: Any) -> Any:
    if isinstance(value, (np.integer,)): return int(value)
    if isinstance(value, (np.floating,)): return None if not np.isfinite(value) else float(value)
    if isinstance(value, pd.Timestamp): return value.isoformat()
    if pd.isna(value): return None
    return value


def load_source(path: Path) -> pd.DataFrame:
    """Load either the original Excel workbook or the Kaggle CSV export."""
    if not path.exists():
        raise FileNotFoundError(f"Input dataset not found: {path}")
    if path.suffix.lower() == ".csv":
        frame = pd.read_csv(path, encoding="utf-8-sig", low_memory=False)
        frame.columns = [str(c).strip() for c in frame.columns]
        missing = sorted(set(EXPECTED) - set(frame.columns))
        if missing:
            raise ValueError(f"CSV is missing required columns: {missing}")
        frame = frame[EXPECTED].copy()
        frame["SourceSheet"] = path.stem
        if frame.empty:
            raise ValueError("CSV contains no transaction rows")
        return frame
    return load_workbook(path)


def load_workbook(path: Path) -> pd.DataFrame:
    if not path.exists(): raise FileNotFoundError(f"Input workbook not found: {path}")
    frames=[]
    with pd.ExcelFile(path, engine="openpyxl") as book:
        for sheet in book.sheet_names:
            LOG.info("Reading worksheet: %s", sheet)
            frame=pd.read_excel(book, sheet_name=sheet)
            frame.columns=[str(c).strip() for c in frame.columns]
            missing=sorted(set(EXPECTED)-set(frame.columns))
            if missing: raise ValueError(f"{sheet} is missing required columns: {missing}")
            frame=frame[EXPECTED].copy(); frame["SourceSheet"]=sheet; frames.append(frame)
    data=pd.concat(frames, ignore_index=True)
    if data.empty: raise ValueError("Workbook contains no transaction rows")
    return data


def profile_data(df: pd.DataFrame) -> dict:
    numeric={}
    for col in ["Quantity","Price"]:
        s=pd.to_numeric(df[col],errors="coerce")
        numeric[col]={"min":json_safe(s.min()),"max":json_safe(s.max()),"zero_rows":int(s.eq(0).sum()),"negative_rows":int(s.lt(0).sum()),"null_rows":int(s.isna().sum())}
    dates=pd.to_datetime(df["InvoiceDate"],errors="coerce")
    return {"row_count":int(len(df)),"column_count":int(len(df.columns)),"columns":list(df.columns),
            "dtypes":{c:str(t) for c,t in df.dtypes.items()},"missing_values":{c:int(n) for c,n in df.isna().sum().items()},
            "exact_duplicate_rows":int(df.duplicated(subset=EXPECTED).sum()),"unique_invoice_ids":int(df.Invoice.nunique(dropna=True)),
            "unique_stock_codes":int(df.StockCode.nunique(dropna=True)),"unique_customers":int(df["Customer ID"].nunique(dropna=True)),
            "unique_countries":int(df.Country.nunique(dropna=True)),"numeric_quality":numeric,"date_min":json_safe(dates.min()),
            "date_max":json_safe(dates.max()),"invalid_date_rows":int(dates.isna().sum()),
            "invoice_ids_starting_C":int(df.Invoice.astype("string").str.upper().str.startswith("C",na=False).sum()),
            "source_sheet_rows":{str(k):int(v) for k,v in df.SourceSheet.value_counts(dropna=False).items()}}


def classify_product(stock_code: Any, description: Any) -> str:
    """Rule-based reporting category; classifications are reviewable, not ground truth."""
    code="" if pd.isna(stock_code) else str(stock_code).strip().upper()
    desc="" if pd.isna(description) else str(description).strip().upper()
    if code.startswith("TEST") or "TEST PRODUCT" in desc: return "test_or_sample"
    if code in {"M","D","BANK CHARGES","AMAZONFEE","ADJUST","ADJUST2","CRUK","PADS"} or "MANUAL" == desc:
        return "administrative_or_adjustment"
    if code in {"DOT","POST","C2"} or any(t in desc for t in ["POSTAGE","CARRIAGE","COURIER","DELIVERY CHARGE"]):
        return "shipping_or_service"
    if "GIFT VOUCHER" in desc or "GIFT VOUCHER" in code: return "gift_voucher"
    return "merchandise"


def prepare_transactions(raw: pd.DataFrame) -> pd.DataFrame:
    x=raw.copy()
    for col in ["Invoice","StockCode","Description","Country"]: x[col]=x[col].astype("string").str.strip()
    # Product identifiers are case-insensitive business keys in this analysis.
    # Normalize before duplicate detection, grouping and dimension-key creation.
    x["StockCode"] = x["StockCode"].str.upper()
    x["CustomerID"]=pd.to_numeric(x["Customer ID"],errors="coerce").astype("Int64")
    x["InvoiceDate"]=pd.to_datetime(x.InvoiceDate,errors="coerce")
    x["Quantity"]=pd.to_numeric(x.Quantity,errors="coerce"); x["UnitPrice"]=pd.to_numeric(x.Price,errors="coerce")
    x["LineValue"]=x.Quantity*x.UnitPrice
    x["IsCancellationInvoice"]=x.Invoice.str.upper().str.startswith("C",na=False)
    x["IsNegativeQuantity"]=x.Quantity.lt(0); x["IsZeroQuantity"]=x.Quantity.eq(0)
    x["IsNegativePrice"]=x.UnitPrice.lt(0); x["IsZeroPrice"]=x.UnitPrice.eq(0)
    x["HasValidDate"]=x.InvoiceDate.notna(); x["HasValidProductCode"]=x.StockCode.notna() & x.StockCode.ne("")
    x["IsUnidentifiedCustomer"]=x.CustomerID.isna()
    x["IsExactDuplicate"]=x.duplicated(subset=["Invoice","StockCode","Description","Quantity","InvoiceDate","UnitPrice","CustomerID","Country"],keep="first")
    base=(~x.IsCancellationInvoice & x.Quantity.gt(0) & x.UnitPrice.gt(0) & x.HasValidDate & x.HasValidProductCode)
    x["IsPositiveSalesLine"]=base
    x["IsPositiveSalesLineDeduplicated"]=base & ~x.IsExactDuplicate
    x["ProductCategory"]=[classify_product(c,d) for c,d in zip(x.StockCode,x.Description)]
    x["InvoiceDateDate"]=x.InvoiceDate.dt.strftime("%Y-%m-%d")
    x["YearMonth"]=x.InvoiceDate.dt.to_period("M").astype("string"); x["Quarter"]=x.InvoiceDate.dt.to_period("Q").astype("string")
    x["Year"]=x.InvoiceDate.dt.year.astype("Int64"); x["Month"]=x.InvoiceDate.dt.month.astype("Int64")
    x["DayOfWeek"]=x.InvoiceDate.dt.day_name(); x["Hour"]=x.InvoiceDate.dt.hour.astype("Int64")
    return x


def save_csv(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True,exist_ok=True)
    df.to_csv(path,index=False,encoding="utf-8-sig",compression={"method":"gzip","compresslevel":1} if path.suffix==".gz" else None)


def summarize_sales(sales: pd.DataFrame) -> dict:
    return {"rows":int(len(sales)),"revenue":json_safe(sales.LineValue.sum()),"units":json_safe(sales.Quantity.sum()),
            "invoices":int(sales.Invoice.nunique()),"identified_customers":int(sales.CustomerID.nunique())}


def build_outputs(x: pd.DataFrame, processed: Path, reports: Path, source: Path, export_detail: bool = False) -> dict:
    processed.mkdir(parents=True,exist_ok=True); reports.mkdir(parents=True,exist_ok=True)
    sales=x.loc[x.IsPositiveSalesLine].copy(); dedup=x.loc[x.IsPositiveSalesLineDeduplicated].copy()
    # Large row-level exports are opt-in; aggregate outputs are the default.
    if export_detail:
        save_csv(x,processed/"retail_transaction_lines.csv.gz"); save_csv(sales,processed/"fact_sales.csv.gz")
    for col in ["YearMonth", "StockCode", "Description", "ProductCategory", "Country", "DayOfWeek", "Invoice"]:
        sales[col] = sales[col].astype("category")
    inclusive=summarize_sales(sales); deduplicated=summarize_sales(dedup)
    dup_impact=pd.DataFrame([
        {"scenario":"duplicate_inclusive_primary","duplicate_rows_included":int(sales.IsExactDuplicate.sum()),**inclusive},
        {"scenario":"deduplicated_sensitivity","duplicate_rows_included":0,**deduplicated},
    ])
    dup_impact["revenue_difference_vs_deduplicated"]=float(inclusive["revenue"])-float(deduplicated["revenue"])
    dup_impact["row_difference_vs_deduplicated"]=inclusive["rows"]-deduplicated["rows"]
    save_csv(dup_impact,reports/"duplicate_sensitivity.csv")

    monthly=sales.groupby("YearMonth",dropna=False,observed=True).agg(Revenue=("LineValue","sum"),Units=("Quantity","sum"),InvoiceCount=("Invoice","nunique"),CustomerCount=("CustomerID","nunique"),TransactionLines=("Invoice","size"),FirstObservedDate=("InvoiceDate","min"),LastObservedDate=("InvoiceDate","max")).reset_index()
    month_start=pd.to_datetime(monthly.YearMonth.astype("string")+"-01")
    month_end=month_start+pd.offsets.MonthEnd(0)
    first_day=pd.to_datetime(monthly.FirstObservedDate).dt.normalize()
    last_day=pd.to_datetime(monthly.LastObservedDate).dt.normalize()
    monthly["FirstObservedDate"]=first_day.dt.strftime("%Y-%m-%d")
    monthly["LastObservedDate"]=last_day.dt.strftime("%Y-%m-%d")
    monthly["ObservationSpanStatus"]=np.where((first_day.eq(month_start)) & (last_day.eq(month_end)),"full_calendar_boundaries","not_full_calendar_boundaries")
    save_csv(monthly,processed/"monthly_sales.csv")
    product=sales.groupby(["StockCode","Description","ProductCategory"],dropna=False,observed=True).agg(Revenue=("LineValue","sum"),Units=("Quantity","sum"),InvoiceCount=("Invoice","nunique"),TransactionLines=("Invoice","size")).reset_index().sort_values("Revenue",ascending=False)
    product["RevenueShare"]=product.Revenue/sales.LineValue.sum(); save_csv(product,processed/"product_performance.csv")
    merchandise=product.loc[product.ProductCategory.eq("merchandise")].copy().sort_values("Revenue",ascending=False)
    merchandise["MerchandiseRevenueShare"]=merchandise.Revenue/merchandise.Revenue.sum(); save_csv(merchandise,processed/"merchandise_performance.csv")
    category=sales.groupby("ProductCategory",observed=True).agg(Revenue=("LineValue","sum"),Units=("Quantity","sum"),TransactionLines=("Invoice","size"),InvoiceCount=("Invoice","nunique")).reset_index().sort_values("Revenue",ascending=False)
    category["RevenueShare"]=category.Revenue/sales.LineValue.sum(); save_csv(category,processed/"product_category_performance.csv")
    country=sales.groupby("Country",dropna=False,observed=True).agg(Revenue=("LineValue","sum"),Units=("Quantity","sum"),InvoiceCount=("Invoice","nunique"),CustomerCount=("CustomerID","nunique"),TransactionLines=("Invoice","size")).reset_index().sort_values("Revenue",ascending=False)
    country["RevenueShare"]=country.Revenue/sales.LineValue.sum(); country["AverageInvoiceValue"]=country.Revenue/country.InvoiceCount.replace(0,np.nan); save_csv(country,processed/"country_performance.csv")
    identified=sales.dropna(subset=["CustomerID"]).copy()
    customer=identified.groupby("CustomerID",observed=True).agg(Revenue=("LineValue","sum"),InvoiceCount=("Invoice","nunique"),Units=("Quantity","sum"),FirstPurchase=("InvoiceDate","min"),LastPurchase=("InvoiceDate","max")).reset_index()
    customer["AverageInvoiceValue"]=customer.Revenue/customer.InvoiceCount.replace(0,np.nan); save_csv(customer.sort_values("Revenue",ascending=False),processed/"customer_performance.csv")
    if not identified.empty:
        snapshot=identified.InvoiceDate.max()+pd.Timedelta(days=1)
        rfm=identified.groupby("CustomerID",observed=True).agg(Recency=("InvoiceDate",lambda s:(snapshot-s.max()).days),Frequency=("Invoice","nunique"),Monetary=("LineValue","sum")).reset_index()
        rfm["R"]=pd.qcut(rfm.Recency.rank(method="first"),5,labels=[5,4,3,2,1]).astype(int)
        rfm["F"]=pd.qcut(rfm.Frequency.rank(method="first"),5,labels=[1,2,3,4,5]).astype(int)
        rfm["M"]=pd.qcut(rfm.Monetary.rank(method="first"),5,labels=[1,2,3,4,5]).astype(int)
        rfm["RFMScore"]=rfm[["R","F","M"]].astype(str).agg("".join,axis=1)
        rfm["Segment"]=np.select([rfm.R.ge(4)&rfm.F.ge(4)&rfm.M.ge(4),rfm.R.ge(3)&rfm.F.ge(3),rfm.R.le(2)&rfm.F.ge(3),rfm.F.eq(1)], ["Champions","Loyal/Active","At Risk","Low Frequency"],default="Others")
        save_csv(rfm,processed/"rfm_segments.csv")
        identified["OrderMonth"]=identified.InvoiceDate.dt.to_period("M")
        first=identified.groupby("CustomerID",observed=True).OrderMonth.min().rename("CohortMonth"); coh=identified.join(first,on="CustomerID")
        cc=coh.groupby(["CohortMonth","OrderMonth"]).CustomerID.nunique().reset_index(name="Customers")
        cc["CohortIndex"]=(cc.OrderMonth.dt.year-cc.CohortMonth.dt.year)*12+cc.OrderMonth.dt.month-cc.CohortMonth.dt.month+1
        base=cc.loc[cc.CohortIndex.eq(1),["CohortMonth","Customers"]].rename(columns={"Customers":"CohortSize"})
        cc=cc.merge(base,on="CohortMonth",how="left"); cc["RetentionRate"]=cc.Customers/cc.CohortSize
        cc["CohortMonth"]=cc.CohortMonth.astype(str); cc["OrderMonth"]=cc.OrderMonth.astype(str); save_csv(cc,processed/"cohort_retention.csv")
    cancel=x.loc[x.IsCancellationInvoice|x.IsNegativeQuantity].copy()
    cs=cancel.groupby("YearMonth",dropna=False,observed=True).agg(CancellationRelatedLines=("Invoice","size"),DistinctInvoices=("Invoice","nunique"),SignedLineValue=("LineValue","sum"),NegativeQuantityLines=("IsNegativeQuantity","sum"),CancellationInvoiceLines=("IsCancellationInvoice","sum")).reset_index(); save_csv(cs,processed/"cancellation_analysis.csv")
    tp=sales.groupby(["DayOfWeek","Hour"],dropna=False,observed=True).agg(Revenue=("LineValue","sum"),Units=("Quantity","sum"),InvoiceCount=("Invoice","nunique"),TransactionLines=("Invoice","size")).reset_index(); save_csv(tp,processed/"time_patterns.csv")
    # Review candidates are surfaced, never auto-deleted. Threshold is explicitly a screening rule.
    q99=float(sales.Quantity.quantile(.999)) if len(sales) else 0
    outlier=sales.loc[sales.Quantity.ge(max(1000,q99))].copy(); save_csv(outlier,processed/"high_quantity_review.csv.gz")
    audit={"release":"3.0","source_file":source.name,"raw_rows":int(len(x)),"primary_sales_definition":"positive quantity and unit price, non-cancellation invoice, valid date and stock code; exact duplicates retained and flagged","primary_sales":inclusive,"deduplicated_sensitivity":deduplicated,"duplicate_rows_flagged":int(x.IsExactDuplicate.sum()),"positive_sales_duplicate_rows_retained":int(sales.IsExactDuplicate.sum()),"unidentified_customer_rows":int(x.IsUnidentifiedCustomer.sum()),"cancellation_invoice_rows":int(x.IsCancellationInvoice.sum()),"negative_quantity_rows":int(x.IsNegativeQuantity.sum()),"zero_quantity_rows":int(x.IsZeroQuantity.sum()),"negative_price_rows":int(x.IsNegativePrice.sum()),"zero_price_rows":int(x.IsZeroPrice.sum()),"invalid_date_rows":int((~x.HasValidDate).sum()),"invalid_product_code_rows":int((~x.HasValidProductCode).sum()),"high_quantity_review_threshold":max(1000,q99),"high_quantity_review_rows":int(len(outlier)),"revenue_definition":"Quantity * UnitPrice; not profit","cancellation_interpretation":"Cancellation-related signals; not confirmed refunds","product_classification":"Rule-based reporting labels; inspect mapping before business use"}
    (reports/"pipeline_audit.json").write_text(json.dumps(audit,indent=2,default=json_safe),encoding="utf-8")
    (reports/"data_profile.json").write_text(json.dumps(profile_data(x[EXPECTED+["SourceSheet"]]),indent=2,default=json_safe),encoding="utf-8")
    december_windows=monthly.loc[monthly.YearMonth.astype("string").str.endswith("-12"),["YearMonth","LastObservedDate"]]
    december_note="; ".join(f"{r.YearMonth}: {r.LastObservedDate}" for r in december_windows.itertuples(index=False))
    findings=["# Online Retail II — Release 3.0 analytical findings","",f"- Source rows: **{len(x):,}**",f"- Primary positive-sales rows (duplicates retained): **{inclusive['rows']:,}**",f"- Primary positive-sales value: **{float(inclusive['revenue']):,.2f}**",f"- Deduplicated sensitivity value: **{float(deduplicated['revenue']):,.2f}**",f"- Revenue difference between scenarios: **{float(inclusive['revenue'])-float(deduplicated['revenue']):,.2f}**",f"- Positive-sales duplicate rows retained: **{int(sales.IsExactDuplicate.sum()):,}**",f"- Identified customers: **{inclusive['identified_customers']:,}**",f"- Highest-revenue month: **{monthly.loc[monthly.Revenue.idxmax(),'YearMonth']}**",f"- Highest-revenue country: **{country.iloc[0].Country}**",f"- Highest-revenue merchandise item: **{merchandise.iloc[0].StockCode} — {merchandise.iloc[0].Description}**",f"- December last-observed dates: **{december_note}**", "", "## Interpretation limits", "- Revenue is sales value, not profit or margin.","- Duplicate flags indicate repeated source rows, not proven errors; both scenarios are retained.","- Product categories are transparent rule-based labels and require review.","- Cancellation signals are not confirmed refunds.","- Missing customer IDs are excluded from customer-level analysis.","- All three December observation windows end before calendar month-end; use matched observation windows or qualify comparisons.","- RFM/cohort outputs describe observed transactions, not customer intent or lifetime value.",""]
    (reports/"analytical_findings.md").write_text("\n".join(findings),encoding="utf-8")
    return audit


def main():
    p=argparse.ArgumentParser(description="Run the Online Retail II analysis pipeline")
    p.add_argument("--input",type=Path,default=Path("data/raw/online_retail_II.csv")); p.add_argument("--processed",type=Path,default=Path("data/processed")); p.add_argument("--reports",type=Path,default=Path("reports")); p.add_argument("--log-level",default="INFO"); p.add_argument("--export-detail",action="store_true",help="Also export full row-level gzip CSVs (large; not required for aggregate analysis)")
    a=p.parse_args(); logging.basicConfig(level=getattr(logging,a.log_level.upper(),logging.INFO),format="%(asctime)s | %(levelname)s | %(message)s")
    raw=load_source(a.input); LOG.info("Combined source rows: %s",f"{len(raw):,}")
    transformed=prepare_transactions(raw); result=build_outputs(transformed,a.processed,a.reports,a.input,export_detail=a.export_detail)
    LOG.info("Pipeline completed successfully"); print(json.dumps(result,indent=2,default=json_safe))
if __name__=="__main__": main()
