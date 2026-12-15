# Setup and Execution

## 1. Prerequisites

- Python 3.10 or later.
- MySQL Server 8.0 or later.
- Power BI Desktop to open the supplied `.pbix`.
- The Online Retail II CSV source file.

## 2. Obtain the source data

Download the Online Retail II dataset from the [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii) or the Kaggle distribution used for this project.

Place the CSV at:

```text
data/raw/online_retail_II.csv
```

The raw dataset is intentionally excluded from Git. The UCI dataset is licensed CC BY 4.0; retain attribution to Daqing Chen and UCI when sharing or adapting it.

## 3. Create a Python environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 4. Run the Python analysis

```bash
python src/retail_analysis.py --input data/raw/online_retail_II.csv
```

The pipeline creates:
- `data/processed/` — aggregate analytical outputs.
- `reports/pipeline_audit.json` — population counts and quality flags.
- `reports/data_profile.json` — source profile.
- `reports/duplicate_sensitivity.csv` — primary versus deduplicated comparison.
- `reports/analytical_findings.md` — refreshed headline findings.

Optional row-level compressed exports:

```bash
python src/retail_analysis.py --input data/raw/online_retail_II.csv --export-detail
```

These outputs can be large and are not required for the normal aggregate workflow.

## 5. Prepare the MySQL load file

```bash
python scripts/build_mysql_load_file.py --input data/raw/online_retail_II.csv
```

This writes `data/mysql_load/retail_transactions.csv`. The generated full-row file is excluded from Git.

Enable `local_infile` on the MySQL server and client connection before using `LOAD DATA LOCAL INFILE`.

## 6. Build the MySQL database

Execute from the project root in this order:

1. `sql/00_create_database.sql`
2. `sql/01_create_tables.sql`
3. `sql/02_load_staging.sql`
4. `sql/03_build_star_schema.sql`
5. `sql/04_create_views.sql`
6. `sql/05_analytical_queries.sql`
7. `sql/06_validation.sql`
8. `sql/07_acceptance_assertions.sql`

Use a clean project schema for a complete rebuild. The SQL load script expects `data/mysql_load/retail_transactions.csv`; adjust the path if your MySQL client resolves relative paths differently.

## 7. Refresh Power BI extracts

```bash
python scripts/build_powerbi_extracts.py
```

The compact extracts are written to `data/powerbi/`. The supplied `retail_analytics.pbix` is retained unchanged to preserve the report's visual design. Its embedded model was not refreshed during packaging. To update its data, open it in Power BI Desktop, connect to the rebuilt MySQL schema, verify table/column mappings and refresh. Keep the report layout and visual formatting unchanged if preserving the supplied design.

## 8. Run automated checks

```bash
pytest -q
python scripts/check_release.py
```

The test suite validates Python transformations and repository assets. It does not replace execution of the MySQL scripts or a Power BI refresh in their respective applications.

## 9. Troubleshooting

### CSV not found
Confirm the file is named exactly `online_retail_II.csv` and placed under `data/raw/`.

### MySQL `LOCAL INFILE` disabled
Enable `local_infile` on the server and allow local infile in the client/connection settings. Reconnect before executing the load script.

### MySQL load path error
Use an absolute path in `sql/02_load_staging.sql` if your SQL client does not resolve paths from the project root.

### Duplicate or product totals differ
Run the Python pipeline first. Product codes are normalized to uppercase before duplicate detection and aggregation. Then rebuild the MySQL staging/fact data from the newly generated load file.

### Power BI refresh errors
Confirm the MySQL server is running, credentials are valid, the database schema has been rebuilt, and the connector points to the expected database. The PBIX is preserved unchanged; local refresh is environment-dependent.
