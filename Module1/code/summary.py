"""Produce a compact Google dashboard source without individual identifiers."""
from pathlib import Path
import pandas as pd
bi=Path(__file__).resolve().parents[1]/'bi'
f=pd.read_csv(bi/'delivered.csv')
a=f.groupby(['month','state']).agg(Sales_BRL=('sales_brl','sum'),Orders=('order_id','nunique'),Items=('order_id','size'),Freight_BRL=('freight_brl','sum')).reset_index()
a.columns=['Month','State','Sales_BRL','Orders','Items','Freight_BRL']
a.Month=a.Month+'-01'
assert a.Orders.sum()==f.order_id.nunique() and a.Items.sum()==len(f)
assert round(a.Sales_BRL.sum(),2)==round(f.sales_brl.sum(),2)
a.to_csv(bi/'Olist_Sales.csv',index=False,float_format='%.2f')
print(len(a),a.sum(numeric_only=True))
