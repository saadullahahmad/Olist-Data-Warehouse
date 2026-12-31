"""Run the OLAP queries and create the dashboard inputs from Module2/Olist.sqlite.

Run restore.py (or rebuild.py) in the top folder first. Standard library only.
"""
import csv, sqlite3
from pathlib import Path
import tableau
root=Path(__file__).resolve().parent
warehouse=root.parent/'Module2/Olist.sqlite'
if not warehouse.exists():
    raise SystemExit('Module2/Olist.sqlite is missing. Run python restore.py in the top folder first.')
db=sqlite3.connect(warehouse.as_uri()+'?mode=ro',uri=True)
for folder in ('results','dashboard'):
    (root/folder).mkdir(exist_ok=True)
def statements(name):
    return [q for q in (root/'sql'/name).read_text(encoding='utf8').split(';') if q.strip()]
def save(path,header,data):
    with open(path,'w',newline='',encoding='utf8') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header)
        w.writerows(data)
def export(name,query):
    cur=db.execute(query)
    data=cur.fetchall()
    save(root/'results'/(name+'.csv'),[x[0] for x in cur.description],data)
    return data
def check(ok,message):
    if not ok: raise ValueError(message)
olap=[export(f'O{i}',q) for i,q in enumerate(statements('01_olap.sql'),1)]
checks=export('dashboard_checks',statements('02_dashboard_checks.sql')[0])

# Each operation must agree with the delivered totals.
sales,orders,items=db.execute('SELECT sum(price_ct),count(DISTINCT order_id),count(*) FROM delivered').fetchone()
cents=lambda x:round(100*x)
rollup=olap[0]
for level in ('Quarter','Year','All'):
    part=[r for r in rollup if r[0]==level]
    check((sum(cents(r[2]) for r in part),sum(r[3] for r in part),sum(r[4] for r in part))==(sales,orders,items),'roll-up '+level)
q4=next(r for r in rollup if r[1]=='2017-Q4')
check((sum(cents(r[2]) for r in olap[1]),sum(r[4] for r in olap[1]),sum(r[5] for r in olap[1]))==(cents(q4[2]),q4[3],q4[4]),'drill-down')
check(sum(cents(r[-1]) for r in olap[5])==sales and all(sum(map(cents,r[1:-1]))==cents(r[-1]) for r in olap[5]),'pivot')

# One row per delivered item, so both tools can count distinct orders under any filter.
header=['purchase_date','year','quarter','month','state','category','basket','order_id','sales_brl','freight_brl']
extract=db.execute("""SELECT day,year,quarter,month,state,category,
CASE WHEN count(*) OVER(PARTITION BY order_id)=1 THEN 'Single item' ELSE 'Multiple items' END,
order_id,printf('%.2f',price_ct/100.0),printf('%.2f',freight_ct/100.0) FROM delivered ORDER BY day,order_id,line_no""").fetchall()
save(root/'dashboard/olist_dashboard.csv',header,extract)

# Recompute the filtered KPIs from the written file, the way the dashboards will.
filters=[lambda r:True,lambda r:r['year']=='2017',lambda r:r['state']=='SP',lambda r:r['category']=='Bed Bath Table',
         lambda r:(r['year'],r['state'],r['category'])==('2018','SP','Health Beauty')]
with open(root/'dashboard/olist_dashboard.csv',encoding='utf8',newline='') as f:
    rows=list(csv.DictReader(f))
for keep,expected in zip(filters,checks,strict=True):
    part=[r for r in rows if keep(r)]
    s,g=(sum(cents(float(r[c])) for r in part) for c in ('sales_brl','freight_brl'))
    n=len({r['order_id'] for r in part})
    check((s,n,len(part),g)==(cents(expected[1]),expected[2],expected[3],cents(expected[4])),expected[0])
tableau.build(root/'dashboard')
print('All checks passed.',len(rows),'dashboard rows,',len(olap),'OLAP results,',len(checks),'filter checks')
