import sys
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from retail_analysis import prepare_transactions, classify_product

def sample():
    return pd.DataFrame([
      ['100','ABC','ITEM A',2,'2011-01-01',5,12345,'United Kingdom','Sheet1'],
      ['100','ABC','ITEM A',2,'2011-01-01',5,12345,'United Kingdom','Sheet1'],
      ['C101','ABC','ITEM A',-2,'2011-01-02',5,12345,'United Kingdom','Sheet1'],
      ['102','DOT','DOTCOM POSTAGE',1,'2011-01-03',2,12345,'United Kingdom','Sheet1'],
    ],columns=['Invoice','StockCode','Description','Quantity','InvoiceDate','Price','Customer ID','Country','SourceSheet'])

def test_duplicates_are_flagged_but_retained_in_primary_sales():
    x=prepare_transactions(sample())
    assert int(x.IsExactDuplicate.sum())==1
    assert int(x.IsPositiveSalesLine.sum())==3
    assert int(x.IsPositiveSalesLineDeduplicated.sum())==2

def test_cancellation_excluded_from_positive_sales():
    x=prepare_transactions(sample())
    assert not bool(x.loc[x.Invoice.eq('C101'),'IsPositiveSalesLine'].iloc[0])

def test_product_classification_rules():
    assert classify_product('M','Manual')=='administrative_or_adjustment'
    assert classify_product('DOT','DOTCOM POSTAGE')=='shipping_or_service'
    assert classify_product('TEST001','TEST PRODUCT')=='test_or_sample'
    assert classify_product('22423','REGENCY CAKESTAND 3 TIER')=='merchandise'


def test_stock_codes_are_normalized_before_duplicate_and_product_analysis():
    rows = pd.DataFrame([
        ['200', '85123A', 'ITEM', 2, '2011-01-01', 5, 12345, 'United Kingdom', 'source'],
        ['201', '85123a', 'ITEM', 2, '2011-01-02', 5, 12345, 'United Kingdom', 'source'],
    ], columns=['Invoice','StockCode','Description','Quantity','InvoiceDate','Price','Customer ID','Country','SourceSheet'])
    result = prepare_transactions(rows)
    assert result.StockCode.tolist() == ['85123A', '85123A']


def test_csv_source_loader_accepts_eight_column_kaggle_export(tmp_path):
    from retail_analysis import load_source
    rows = pd.DataFrame([
        ['200', 'ABC', 'ITEM A', 2, '2011-01-01', 5, 12345, 'United Kingdom'],
    ], columns=['Invoice','StockCode','Description','Quantity','InvoiceDate','Price','Customer ID','Country'])
    path = tmp_path / 'online_retail_II.csv'
    rows.to_csv(path, index=False)
    loaded = load_source(path)
    assert len(loaded) == 1
    assert loaded.loc[0, 'SourceSheet'] == 'online_retail_II'
