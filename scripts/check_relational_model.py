"""Independent SQLite cross-check of the MySQL star-schema mapping.

This does not execute or certify MySQL 8 syntax or LOAD DATA behavior. It
recreates the intended relational mapping from the exact MySQL load CSV,
including the Release 3.2 continuous date dimension.
"""
from __future__ import annotations
import argparse
import csv
import json
import sqlite3
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def chunks(reader, size=20000):
    batch=[]
    for row in reader:
        batch.append(row)
        if len(batch)>=size:
            yield batch; batch=[]
    if batch: yield batch


def run(load_file: Path, monthly_file: Path) -> dict:
    db=sqlite3.connect(':memory:')
    db.execute('PRAGMA foreign_keys=ON')
    db.executescript('''
    CREATE TABLE stg (
      row_id INTEGER PRIMARY KEY,
      invoice_no TEXT NOT NULL, stock_code TEXT NOT NULL, description TEXT,
      quantity REAL NOT NULL, invoice_datetime TEXT NOT NULL,
      unit_price REAL NOT NULL, customer_id INTEGER, country_name TEXT,
      is_exact_duplicate INTEGER NOT NULL, is_positive_sales_line INTEGER NOT NULL,
      is_positive_sales_line_deduplicated INTEGER NOT NULL, product_category TEXT NOT NULL
    );
    ''')
    insert_sql='''INSERT INTO stg(invoice_no,stock_code,description,quantity,invoice_datetime,unit_price,customer_id,country_name,is_exact_duplicate,is_positive_sales_line,is_positive_sales_line_deduplicated,product_category) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)'''
    with load_file.open('r',encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        for batch in chunks(reader):
            vals=[]
            for r in batch:
                vals.append((r['Invoice'],r['StockCode'],r['Description'] or None,float(r['Quantity']),r['InvoiceDate'],float(r['UnitPrice']),int(r['CustomerID']) if r['CustomerID'] else None,r['Country'] or None,int(r['IsExactDuplicate']),int(r['IsPositiveSalesLine']),int(r['IsPositiveSalesLineDeduplicated']),r['ProductCategory']))
            db.executemany(insert_sql,vals)
    db.executescript('''
    CREATE TABLE dim_customer(customer_key INTEGER PRIMARY KEY, customer_id INTEGER UNIQUE);
    INSERT INTO dim_customer VALUES(0,0);
    INSERT INTO dim_customer(customer_id) SELECT DISTINCT customer_id FROM stg WHERE customer_id IS NOT NULL ORDER BY customer_id;
    CREATE TABLE dim_country(country_key INTEGER PRIMARY KEY, country_name TEXT UNIQUE);
    INSERT INTO dim_country VALUES(0,'Unknown / missing');
    INSERT INTO dim_country(country_name) SELECT DISTINCT country_name FROM stg WHERE country_name IS NOT NULL ORDER BY country_name;
    CREATE TABLE dim_product(product_key INTEGER PRIMARY KEY, stock_code TEXT NOT NULL, description TEXT NOT NULL, product_category TEXT NOT NULL, UNIQUE(stock_code,description));
    INSERT INTO dim_product(stock_code,description,product_category) SELECT DISTINCT stock_code,COALESCE(description,''),product_category FROM stg ORDER BY stock_code,COALESCE(description,'');
    ''')
    bounds=db.execute("SELECT MIN(substr(invoice_datetime,1,10)),MAX(substr(invoice_datetime,1,10)) FROM stg").fetchone()
    first,last=map(date.fromisoformat,bounds)
    spans={r[0]:(r[1],r[2]) for r in db.execute("SELECT substr(invoice_datetime,1,7),MIN(substr(invoice_datetime,1,10)),MAX(substr(invoice_datetime,1,10)) FROM stg WHERE is_positive_sales_line=1 GROUP BY substr(invoice_datetime,1,7)")}
    db.execute('''CREATE TABLE dim_date(date_key INTEGER PRIMARY KEY,date_value TEXT UNIQUE,year_month TEXT,month_start_date TEXT,month_end_date TEXT,first_observed_sales_date TEXT,last_observed_sales_date TEXT,is_full_calendar_boundary_month INTEGER)''')
    db.execute('INSERT INTO dim_date VALUES(0,NULL,NULL,NULL,NULL,NULL,NULL,NULL)')
    d=first; date_rows=[]
    while d<=last:
        ym=d.strftime('%Y-%m'); mstart=d.replace(day=1)
        if d.month==12: mend=d.replace(year=d.year+1,month=1,day=1)-timedelta(days=1)
        else: mend=d.replace(month=d.month+1,day=1)-timedelta(days=1)
        fobs,lobs=spans.get(ym,(None,None))
        full=int(fobs==mstart.isoformat() and lobs==mend.isoformat())
        date_rows.append((int(d.strftime('%Y%m%d')),d.isoformat(),ym,mstart.isoformat(),mend.isoformat(),fobs,lobs,full))
        d+=timedelta(days=1)
    db.executemany('INSERT INTO dim_date VALUES(?,?,?,?,?,?,?,?)',date_rows)
    db.executescript('''
    CREATE TABLE fact(
      source_row_id INTEGER PRIMARY KEY, invoice_no TEXT NOT NULL,
      product_key INTEGER NOT NULL REFERENCES dim_product(product_key),
      customer_key INTEGER NOT NULL REFERENCES dim_customer(customer_key),
      country_key INTEGER NOT NULL REFERENCES dim_country(country_key),
      date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
      quantity REAL NOT NULL, unit_price REAL NOT NULL, line_value REAL NOT NULL,
      is_exact_duplicate INTEGER NOT NULL, is_positive_sales_line INTEGER NOT NULL,
      is_positive_sales_line_deduplicated INTEGER NOT NULL
    );
    INSERT INTO fact
    SELECT s.row_id,s.invoice_no,p.product_key,COALESCE(c.customer_key,0),COALESCE(co.country_key,0),COALESCE(d.date_key,0),
           s.quantity,s.unit_price,s.quantity*s.unit_price,s.is_exact_duplicate,s.is_positive_sales_line,s.is_positive_sales_line_deduplicated
    FROM stg s
    JOIN dim_product p ON p.stock_code=s.stock_code AND p.description=COALESCE(s.description,'')
    LEFT JOIN dim_customer c ON c.customer_id=s.customer_id
    LEFT JOIN dim_country co ON co.country_name=s.country_name
    LEFT JOIN dim_date d ON d.date_value=substr(s.invoice_datetime,1,10);
    ''')
    def metrics(flag):
        return db.execute(f'''SELECT COUNT(*),ROUND(SUM(line_value),3),SUM(quantity),COUNT(DISTINCT invoice_no),COUNT(DISTINCT CASE WHEN customer_key<>0 THEN customer_key END) FROM fact WHERE {flag}=1''').fetchone()
    primary=metrics('is_positive_sales_line'); dedup=metrics('is_positive_sales_line_deduplicated')
    dup=db.execute('SELECT SUM(is_exact_duplicate),SUM(is_exact_duplicate=1 AND is_positive_sales_line=1) FROM fact').fetchone()
    orphan_queries={
      'product': 'SELECT COUNT(*) FROM fact f LEFT JOIN dim_product d USING(product_key) WHERE d.product_key IS NULL',
      'customer': 'SELECT COUNT(*) FROM fact f LEFT JOIN dim_customer d USING(customer_key) WHERE d.customer_key IS NULL',
      'country': 'SELECT COUNT(*) FROM fact f LEFT JOIN dim_country d USING(country_key) WHERE d.country_key IS NULL',
      'date': 'SELECT COUNT(*) FROM fact f LEFT JOIN dim_date d USING(date_key) WHERE d.date_key IS NULL',
    }
    orphans={k:db.execute(q).fetchone()[0] for k,q in orphan_queries.items()}
    month_rows=db.execute('''SELECT year_month,MAX(first_observed_sales_date),MAX(last_observed_sales_date),MAX(is_full_calendar_boundary_month),SUM(line_value),SUM(quantity),COUNT(DISTINCT invoice_no),COUNT(*) FROM fact f JOIN dim_date d USING(date_key) WHERE is_positive_sales_line=1 GROUP BY year_month ORDER BY year_month''').fetchall()
    with monthly_file.open('r',encoding='utf-8-sig',newline='') as f:
        expected={r['YearMonth']:r for r in csv.DictReader(f)}
    monthly_checks=[]
    for ym,first_obs,last_obs,full,revenue,units,invoices,lines in month_rows:
        exp=expected[ym]
        ok=(round(revenue,2)==round(float(exp['Revenue']),2) and int(units)==int(exp['Units']) and int(invoices)==int(exp['InvoiceCount']) and int(lines)==int(exp['TransactionLines']) and first_obs==exp['FirstObservedDate'] and last_obs==exp['LastObservedDate'])
        monthly_checks.append(ok)
    full_months=sum(r[3] for r in month_rows)
    result={
      'status':'PASS' if sum(orphans.values())==0 and len(month_rows)==len(expected) and all(monthly_checks) and primary[0]==1041670 and round(primary[1],3)==20972594.568 and dedup[0]==1007913 and round(dedup[1],3)==20476260.448 else 'FAIL',
      'purpose':'Independent SQLite cross-check of Release 3.2 relational mapping; not MySQL execution',
      'source_rows':db.execute('SELECT COUNT(*) FROM stg').fetchone()[0],
      'fact_rows':db.execute('SELECT COUNT(*) FROM fact').fetchone()[0],
      'dimension_rows':{
        'dim_customer_including_unknown':db.execute('SELECT COUNT(*) FROM dim_customer').fetchone()[0],
        'dim_country_including_unknown':db.execute('SELECT COUNT(*) FROM dim_country').fetchone()[0],
        'dim_product':db.execute('SELECT COUNT(*) FROM dim_product').fetchone()[0],
        'dim_date_including_unknown':db.execute('SELECT COUNT(*) FROM dim_date').fetchone()[0],
        'continuous_calendar_dates':len(date_rows),
      },
      'primary_sales':{'rows':primary[0],'sales_value':primary[1],'units':primary[2],'invoices':primary[3],'identified_customers':primary[4]},
      'deduplicated_sensitivity':{'rows':dedup[0],'sales_value':dedup[1],'units':dedup[2],'invoices':dedup[3],'identified_customers':dedup[4]},
      'duplicate_flags':{'all':dup[0],'positive_sales':dup[1]},
      'monthly_reconciliation':{'months':len(month_rows),'months_matching_python_extract':sum(monthly_checks),'full_calendar_boundary_months':full_months,'not_full_calendar_boundary_months':len(month_rows)-full_months},
      'orphan_dimension_keys':orphans,
      'limitation':'SQLite cross-check validates row mapping, dimension coverage, and aggregate reconciliation only. It does not validate MySQL 8 SQL syntax, LOAD DATA LOCAL INFILE behavior, server settings, optimizer behavior, or Power BI connectivity.'
    }
    db.close()
    return result


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--input',type=Path,default=ROOT/'data/mysql_load/retail_transactions.csv')
    p.add_argument('--monthly',type=Path,default=ROOT/'data/processed/monthly_sales.csv')
    p.add_argument('--output',type=Path,default=ROOT/'reports/relational_model_crosscheck.json')
    a=p.parse_args(); result=run(a.input,a.monthly)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
    if result['status']!='PASS': raise SystemExit(1)

if __name__=='__main__': main()
