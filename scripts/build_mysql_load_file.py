"""Build a MySQL LOAD DATA CSV from Online Retail II.

Input can be the original workbook or a previously generated full transaction-line CSV.
The CSV is deliberately excluded from Git because it contains ~1.07M source rows.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from retail_analysis import load_source, prepare_transactions

OUTPUT_COLUMNS = [
    "Invoice", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice",
    "CustomerID", "Country", "SourceSheet", "IsExactDuplicate",
    "IsCancellationInvoice", "IsNegativeQuantity", "IsZeroQuantity", "IsNegativePrice",
    "IsZeroPrice", "HasValidDate", "HasValidProductCode", "IsUnidentifiedCustomer",
    "IsPositiveSalesLine", "IsPositiveSalesLineDeduplicated", "ProductCategory"
]
FLAG_COLUMNS = [c for c in OUTPUT_COLUMNS if c.startswith("Is") or c.startswith("Has")]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=ROOT / "data/raw/online_retail_II.csv")
    parser.add_argument("--source-csv", type=Path, help="Optional full transaction-line CSV export")
    parser.add_argument("--output", type=Path, default=ROOT / "data/mysql_load/retail_transactions.csv")
    args = parser.parse_args()

    if args.source_csv:
        raw = load_source(args.source_csv)
    else:
        raw = load_source(args.input)
    tx = prepare_transactions(raw)
    export = tx[OUTPUT_COLUMNS].copy()
    for col in FLAG_COLUMNS:
        export[col] = export[col].astype("int8")
    export["InvoiceDate"] = pd.to_datetime(export["InvoiceDate"], errors="coerce").dt.strftime("%Y-%m-%d %H:%M:%S")
    export["CustomerID"] = export["CustomerID"].astype("Int64")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    export.to_csv(args.output, index=False, encoding="utf-8", na_rep="", lineterminator="\n")
    print(f"Wrote {len(export):,} source rows to {args.output}")

if __name__ == "__main__":
    main()
