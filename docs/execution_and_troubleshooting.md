# Execution and Troubleshooting Guide

## Environment

- Python 3.10+ (tested with Python 3.13)
- MySQL Server 8.0+
- MySQL Workbench or compatible client
- Power BI Desktop
- Python dependencies in `requirements.txt`

## Python setup

Create and activate a virtual environment, then install dependencies:

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate
pip install -r requirements.txt
```

Run the aggregate pipeline:

```bash
python src/retail_analysis.py
```

Optional row-level compressed exports:

```bash
python src/retail_analysis.py --export-detail
```

## Power BI

Open `retail_analytics.pbix` in Power BI Desktop. The report uses the MySQL star schema. On a new machine, configure the MySQL connector, update the server/schema connection and supply valid credentials before refreshing.

The report contains six pages: Overview, Trends, Geography, Products, Customers and Data Quality. The customer RFM/cohort visuals are snapshot analyses and should not be interpreted as dynamically recalculated by every report slicer.

## Troubleshooting

### `LOAD DATA LOCAL INFILE` is disabled
Enable `local_infile` on the MySQL server and enable local-infile support in the Workbench connection/client. Reconnect before retrying.

### MySQL Workbench loses connection during a large load
Check whether the load completed before rerunning it. Inspect the staging row count first; avoid blindly reloading a full million-row file. Increase Workbench query timeout if needed.

### Safe update mode blocks a maintenance statement
Use a deliberate session-level safe-update setting for the controlled operation, then restore it. Do not disable safeguards globally without a reason.

### Power BI cannot connect to MySQL
Install the supported MySQL Connector/NET version required by Power BI, verify host/port/schema, and re-enter credentials. The PBIX refresh requires the local database to exist.

### Results differ from the baseline
Check the primary-sales filter, duplicate treatment, customer ID unknown-member handling, date relationships and product category filters. Use `docs/validation_status.md` and `sql/07_acceptance_assertions.sql` as the baseline references.

## Verification status

The project owner reports successful local execution of the MySQL workflow and completion of the Power BI report. Python tests and release checks were executed during final package review. See `docs/validation_status.md` for verification boundaries and known reconciliation items.
