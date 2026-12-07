# Data Source and Provenance

## Dataset

- Name: Online Retail II
- Provider: UCI Machine Learning Repository
- Dataset page: https://archive.ics.uci.edu/dataset/502/online+retail+ii
- Observation period: 1 December 2009 through 9 December 2011
- Source transaction lines: 1,067,371

## Execution provenance

Release 3.2 outputs reconcile to the established source audit and primary/deduplicated baseline. The package includes the full-load preflight validation report and an independent SQLite relational-model cross-check. A fresh full workbook read was not completed within the original analysis execution window; the rebuild used the complete transaction-line export generated during earlier workbook processing.

The project owner reports successful local execution of the MySQL build/validation workflow and completion of the six-page Power BI report. The supplied PBIX was structurally inspected during final packaging; local MySQL and Power BI sessions were not independently reproduced in this review environment.

## Data handling principles

- Preserve source rows and source worksheet lineage.
- Do not silently delete exact duplicates.
- Do not treat cancellation signals as confirmed refunds.
- Do not merge missing customer IDs into a fabricated customer.
- Keep analyst-defined product categories visible and reviewable.
- Do not claim profit, margin, inventory, marketing or delivery outcomes absent from the source.
