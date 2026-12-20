"""Rebuild the Olist warehouse and compare SQL results with separate source files."""
import csv, sqlite3, os
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
Path('results').mkdir(exist_ok=True)
def rows(name):
    with open('input/'+name+'.csv',encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f)
def cents(s):
    x=D(s)*100
    if x!=int(x): raise ValueError(s)
    return int(x)
def staged():
    for r in rows('integrated_items'):
        yield tuple(r[k] for k in 'order_id order_item_id purchase_date customer_id customer_unique_id customer_city customer_state product_id category seller_id order_status'.split())+(cents(r['price']),cents(r['freight_value']))
def sql(n):
    return next(Path('sql').glob(n+'*.sql')).read_text()
def export(name,c):
    data=c.fetchall()
    with open('results/'+name+'.csv','w',newline='',encoding='utf8') as f:
        w=csv.writer(f)
        w.writerow([x[0] for x in c.description])
        w.writerows(data)
    return data
def check(ok,msg):
    if not ok: raise ValueError(msg)
tmp=Path('building.sqlite')
if tmp.exists(): tmp.unlink()
db=sqlite3.connect(tmp)
db.executescript(sql('01'))
db.executemany('INSERT INTO stage VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',staged())
db.executescript(sql('02'))
for i,q in enumerate(sql('03').strip().strip(';').split(';'),1):
    result=export('check'+str(i),db.execute(q))
    if i in (1,2,4,5): check(result=={1:[('ok',)],2:[],4:[(0,)],5:[(0,)]}[i],q)
for i,q in enumerate(sql('04').strip().strip(';').split(';'),1):
    export('Q'+str(i),db.execute(q))
actual=export('kpis',db.execute(sql('05')))[0]
# Reconcile every fact against separate cleaned order headers and item records.
headers={r['order_id']:(r['order_status'],r['customer_id'],r['order_purchase_timestamp'][:10]) for r in rows('orders')}
facts={(a,b):tuple(rest) for a,b,*rest in db.execute("""SELECT order_id,line_no,status,customer_id,day,product_id,seller_id,price_ct,freight_ct
FROM fact_item JOIN dim_date USING(date_key) JOIN dim_customer USING(customer_key)
JOIN dim_product USING(product_key) JOIN dim_seller USING(seller_key) JOIN dim_status USING(status_key)""")}
s=f=D(0)
n=0
seen=set()
for r in rows('order_items'):
    a=r['order_id']
    seen.add(a)
    check(facts.pop((a,int(r['order_item_id'])))==headers[a]+(r['product_id'],r['seller_id'],cents(r['price']),cents(r['freight_value'])),a)
    if headers[a][0]=='delivered':
        s+=D(r['price'])
        f+=D(r['freight_value'])
        n+=1
check(not facts,'unmatched facts')
o=sum(h[0]=='delivered' for h in headers.values())
with open('results/validation.csv','w',newline='') as out:
    w=csv.writer(out)
    w.writerow(['metric','SQL','source','match'])
    for key,v,t in zip('sales orders items freight aov freight_pct'.split(),actual,[s,o,n,f,s/o,100*f/s]):
        expected=D(t).quantize(D('.01'),rounding=ROUND_HALF_UP)
        check(D(str(v))==expected,key)
        w.writerow([key,v,expected,'PASS'])
db.close()
tmp.replace('Olist.sqlite')
print('All checks passed. Headers without lines:',len(headers)-len(seen), 'SQLite',sqlite3.sqlite_version)
