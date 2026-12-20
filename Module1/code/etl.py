"""Build the five-table Olist sales model from unchanged CSVs."""
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parents[1]
for folder in ['clean','evidence','bi']:
    (root/folder).mkdir(exist_ok=True)
keys = dict(customers=['customer_id'], orders=['order_id'], order_items=['order_id','order_item_id'],
            products=['product_id'], translation=['product_category_name'])
tables, audit, fields = {}, [], []
for name,key in keys.items():
    file = 'product_category_name_translation.csv' if name=='translation' else f'olist_{name}_dataset.csv'
    raw = pd.read_csv(root/'raw'/file, dtype={'customer_zip_code_prefix':str})
    df = raw.copy()
    for col in df.select_dtypes('object'):
        df[col] = df[col].str.strip().replace('',pd.NA)
        if col.endswith(('_timestamp','_date','_at')):
            df[col] = pd.to_datetime(df[col],errors='raise')
    df = df.drop_duplicates().copy()
    assert not df.duplicated(key).any() and not df[key].isna().any().any()
    if name=='customers':
        df.customer_zip_code_prefix=df.customer_zip_code_prefix.str.zfill(5)
        df.customer_city=df.customer_city.str.title()
        df.customer_state=df.customer_state.str.upper()
    if name=='products':
        df.columns=df.columns.str.replace('lenght','length')
    if name=='orders':
        df.order_status=df.order_status.str.lower()
    if name=='order_items':
        assert (df[['price','freight_value']]>=0).all().all()
    tables[name]=df
    audit.append([name,len(raw),len(df),len(raw)-len(df),raw.isna().sum().sum(),df.isna().sum().sum()])
    for old,new in zip(raw.columns,df.columns):
        fields.append([name,old,new,str(df[new].dtype),raw[old].isna().sum(),df[new].isna().sum(),df[new].nunique()])
    df.to_csv(root/'clean'/f'{name}.csv',index=False)
pd.DataFrame(fields,columns=['table','source','field','type','nulls_before','nulls_after','distinct']).to_csv(root/'evidence/fields.csv',index=False)
pd.DataFrame(audit,columns=['table','raw','clean','duplicates_removed','missing_before','missing_after']).to_csv(root/'evidence/audit.csv',index=False)

customers, orders, items, products, translation = tables.values()
def attach(left,right,key):
    assert left[key].isin(right[key]).all(), key
    return left.merge(right,on=key,how='left',validate='many_to_one')

# Preserve untranslated products. Separate unknown categories from missing translations.
products=products.merge(translation,on='product_category_name',how='left',validate='many_to_one')
products['category']=products.product_category_name_english.fillna(products.product_category_name).fillna('Unknown').str.replace('_',' ').str.title()
products.loc[products.product_category_name_english.isna()].to_csv(root/'evidence/category_exceptions.csv',index=False)
orders=attach(orders,customers,'customer_id')
orders.loc[~orders.order_id.isin(items.order_id)].to_csv(root/'evidence/orders_without_items.csv',index=False)
fact=attach(attach(items,orders,'order_id'),products[['product_id','category']],'product_id')
assert len(fact)==len(items) and round(fact.price.sum(),2)==round(items.price.sum(),2)
fact['purchase_date']=fact.order_purchase_timestamp.dt.date
fact['month']=fact.order_purchase_timestamp.dt.strftime('%Y-%m')
fact.to_csv(root/'clean/integrated_items.csv',index=False)
sales=fact.loc[fact.order_status.eq('delivered')].copy()
sales=sales.rename(columns={'price':'sales_brl','freight_value':'freight_brl','customer_state':'state'})
sales[['purchase_date','month','order_id','order_item_id','customer_unique_id','state','category','sales_brl','freight_brl']].to_csv(root/'bi/delivered.csv',index=False,float_format='%.2f')
assert set(sales.order_id)==set(orders.loc[orders.order_status.eq('delivered'),'order_id'])
for col in ['month','state','category']:
    summary=sales.groupby(col).agg(sales_brl=('sales_brl','sum'),freight_brl=('freight_brl','sum'),orders=('order_id','nunique'),items=('order_id','size'))
    assert round(summary.sales_brl.sum(),2)==round(sales.sales_brl.sum(),2)
    summary.to_csv(root/'bi'/f'{col}.csv',float_format='%.2f')
    print(summary.nlargest(3,'sales_brl'))
print('All checks passed. Delivered lines, orders, buyers, BRL sales, BRL freight:')
print(len(sales),sales.order_id.nunique(),sales.customer_unique_id.nunique(),round(sales.sales_brl.sum(),2),round(sales.freight_brl.sum(),2))
print(sales.purchase_date.min(),sales.purchase_date.max(),sales.sales_brl.sum()/sales.order_id.nunique())
print('Products with missing category / missing translation', products.product_category_name.isna().sum(),products.product_category_name_english.isna().sum())
print('ZIP prefixes padded:', (pd.read_csv(root/'clean/customers.csv',dtype=str).customer_zip_code_prefix.str.startswith('0')).sum())
