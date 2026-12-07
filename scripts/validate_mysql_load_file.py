"""Stream-validate the MySQL load CSV against the Release 3.0 baseline."""
from __future__ import annotations
import argparse, csv, json
from collections import Counter
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_COLUMNS = [
    "Invoice", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice",
    "CustomerID", "Country", "SourceSheet", "IsExactDuplicate", "IsCancellationInvoice",
    "IsNegativeQuantity", "IsZeroQuantity", "IsNegativePrice", "IsZeroPrice",
    "HasValidDate", "HasValidProductCode", "IsUnidentifiedCustomer",
    "IsPositiveSalesLine", "IsPositiveSalesLineDeduplicated", "ProductCategory"
]
FLAG_COLUMNS = EXPECTED_COLUMNS[9:20]
EXPECTED = {
    "rows": 1_067_371,
    "primary_rows": 1_041_670,
    "deduplicated_rows": 1_007_913,
    "duplicate_rows": 34_335,
    "positive_duplicate_rows": 33_757,
    "unidentified_customer_rows": 243_007,
    "cancellation_invoice_rows": 19_494,
    "negative_quantity_rows": 22_950,
    "zero_price_rows": 6_202,
    "negative_price_rows": 5,
}


def validate(path: Path) -> dict:
    counts = Counter()
    rows = 0
    null_cells = Counter()
    max_lengths = Counter()
    min_qty = Decimal("Infinity")
    max_qty = Decimal("-Infinity")
    min_price = Decimal("Infinity")
    max_price = Decimal("-Infinity")
    categories = Counter()
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != EXPECTED_COLUMNS:
            raise AssertionError(f"Unexpected CSV columns: {reader.fieldnames}")
        for row in reader:
            rows += 1
            if None in row:
                raise AssertionError(f"Column count mismatch at data row {rows}")
            for col, value in row.items():
                max_lengths[col] = max(max_lengths[col], len(value or ""))
                if value == "": null_cells[col] += 1
            for col in FLAG_COLUMNS:
                if row[col] not in {"0", "1"}:
                    raise AssertionError(f"Invalid binary flag {col}={row[col]!r} at row {rows}")
                if row[col] == "1": counts[col] += 1
            if row["Quantity"]:
                q = Decimal(row["Quantity"]); min_qty = min(min_qty, q); max_qty = max(max_qty, q)
            if row["UnitPrice"]:
                p = Decimal(row["UnitPrice"]); min_price = min(min_price, p); max_price = max(max_price, p)
            if row["IsPositiveSalesLine"] == "1": counts["primary_rows"] += 1
            if row["IsPositiveSalesLineDeduplicated"] == "1": counts["deduplicated_rows"] += 1
            if row["IsExactDuplicate"] == "1": counts["duplicate_rows"] += 1
            if row["IsExactDuplicate"] == "1" and row["IsPositiveSalesLine"] == "1": counts["positive_duplicate_rows"] += 1
            if row["IsUnidentifiedCustomer"] == "1": counts["unidentified_customer_rows"] += 1
            if row["IsCancellationInvoice"] == "1": counts["cancellation_invoice_rows"] += 1
            if row["IsNegativeQuantity"] == "1": counts["negative_quantity_rows"] += 1
            if row["IsZeroPrice"] == "1": counts["zero_price_rows"] += 1
            if row["IsNegativePrice"] == "1": counts["negative_price_rows"] += 1
            categories[row["ProductCategory"]] += 1
    if rows != EXPECTED["rows"]:
        raise AssertionError(f"Expected {EXPECTED['rows']:,} rows, got {rows:,}")
    for key, expected in EXPECTED.items():
        if key == "rows": continue
        actual = counts[key]
        if actual != expected:
            raise AssertionError(f"{key}: expected {expected:,}, got {actual:,}")
    if max_lengths["Description"] > 500 or max_lengths["StockCode"] > 64 or max_lengths["Country"] > 100:
        raise AssertionError("Text value exceeds declared MySQL column length")
    if max_lengths["SourceSheet"] > 40 or max_lengths["ProductCategory"] > 64:
        raise AssertionError("Source/category value exceeds declared MySQL column length")
    if max_qty > Decimal("99999999999999.9999") or min_qty < Decimal("-99999999999999.9999"):
        raise AssertionError("Quantity exceeds DECIMAL(18,4) capacity")
    if max_price > Decimal("99999999999999.9999") or min_price < Decimal("-99999999999999.9999"):
        raise AssertionError("Unit price exceeds DECIMAL(18,4) capacity")
    return {
        "status": "PASS", "rows": rows, "flag_counts": dict(counts),
        "empty_fields_by_column": dict(null_cells), "max_field_lengths": dict(max_lengths),
        "quantity_range": [str(min_qty), str(max_qty)],
        "unit_price_range": [str(min_price), str(max_price)],
        "product_categories": dict(categories),
        "null_encoding": "empty CSV fields; SQL NULLIF converts empty fields to NULL"
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=ROOT / "data/mysql_load/retail_transactions.csv")
    parser.add_argument("--output", type=Path, help="Optional JSON validation report path")
    args = parser.parse_args()
    result = validate(args.input)
    payload = json.dumps(result, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding="utf-8")
    print(payload)

if __name__ == "__main__": main()
