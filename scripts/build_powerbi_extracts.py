"""Copy compact aggregate outputs into the Power BI import folder."""
from pathlib import Path
import shutil
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data' / 'processed'
TARGET = ROOT / 'data' / 'powerbi'
FILES = {
    'monthly_sales.csv': 'pbi_monthly_sales.csv',
    'country_performance.csv': 'pbi_country_performance.csv',
    'product_performance.csv': 'pbi_product_performance.csv',
    'merchandise_performance.csv': 'pbi_merchandise_performance.csv',
    'customer_performance.csv': 'pbi_customer_performance.csv',
    'rfm_segments.csv': 'pbi_rfm_segments.csv',
    'cohort_retention.csv': 'pbi_cohort_retention.csv',
    'time_patterns.csv': 'pbi_time_patterns.csv',
}

def main():
    TARGET.mkdir(parents=True, exist_ok=True)
    for src, dst in FILES.items():
        shutil.copy2(SOURCE / src, TARGET / dst)
    print(f'Prepared {len(FILES)} Power BI aggregate extracts in {TARGET}')

if __name__ == '__main__': main()
