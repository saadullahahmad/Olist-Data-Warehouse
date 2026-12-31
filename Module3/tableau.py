"""Write a packaged Tableau workbook with two filtered dashboards over olist_dashboard.csv."""
from uuid import uuid5, NAMESPACE_URL
from xml.etree import ElementTree as ET
from xml.sax.saxutils import quoteattr
from zipfile import ZipFile, ZIP_DEFLATED

DS='federated.olist'
FIELDS=[('purchase_date','Purchase date','date','dimension','ordinal'),('year','Year','integer','dimension','ordinal'),
        ('quarter','Quarter','string','dimension','nominal'),('month','Month','string','dimension','nominal'),
        ('state','Customer state','string','dimension','nominal'),('category','Category','string','dimension','nominal'),
        ('basket','Basket size','string','dimension','nominal'),('order_id','Order ID','string','dimension','nominal'),
        ('sales_brl','Item sales (R$)','real','measure','quantitative'),('freight_brl','Freight (R$)','real','measure','quantitative')]
CALCS=[('orders','Delivered orders','integer','COUNTD([order_id])','n#,##0'),
       ('items','Items sold','integer','COUNT([order_id])','n#,##0'),
       ('aov','Average order value (R$)','real','SUM([sales_brl])/COUNTD([order_id])','n#,##0.00'),
       ('freight_share','Freight share of sales','real','SUM([freight_brl])/SUM([sales_brl])','p0.00%')]
FILTERS=['[none:year:ok]','[none:state:nk]','[none:category:nk]']

def ref(name): return f'[{DS}].{name}'
def columns():
    out=''
    for name,caption,kind,role,scale in FIELDS:
        fmt=" default-format='n#,##0.00'" if role=='measure' else ''
        out+=f"<column caption={quoteattr(caption)} datatype='{kind}'{fmt} name='[{name}]' role='{role}' type='{scale}'/>"
    for name,caption,kind,formula,fmt in CALCS:
        out+=(f"<column caption={quoteattr(caption)} datatype='{kind}' default-format='{fmt}' name='[{name}]' role='measure' type='quantitative'>"
              f"<calculation class='tableau' formula={quoteattr(formula)}/></column>")
    return out
def instances():
    out=''
    for name,*_,role,scale in FIELDS:
        if role=='measure': out+=f"<column-instance column='[{name}]' derivation='Sum' name='[sum:{name}:qk]' pivot='key' type='quantitative'/>"
        elif name!='order_id': out+=f"<column-instance column='[{name}]' derivation='None' name='[none:{name}:{scale[0]}k]' pivot='key' type='{scale}'/>"
    out+="<column-instance column='[purchase_date]' derivation='Month-Trunc' name='[tmn:purchase_date:qk]' pivot='key' type='quantitative'/>"
    for name,*_ in CALCS: out+=f"<column-instance column='[{name}]' derivation='User' name='[usr:{name}:qk]' pivot='key' type='quantitative'/>"
    return out
SOURCES=f"<datasources><datasource caption='Olist delivered items' name='{DS}'/></datasources>"
DEPENDENCIES=f"<datasource-dependencies datasource='{DS}'>{columns()}{instances()}</datasource-dependencies>"
def shared_filters():
    return ''.join(f"<filter class='categorical' column='{ref(f)}' filter-group='{i}'><groupfilter function='level-members' level='{f}' "
                   "user:ui-enumeration='all' user:ui-marker='enumerate'/></filter>" for i,f in enumerate(FILTERS,2))
def ident(name): return f"<simple-id uuid='{{{str(uuid5(NAMESPACE_URL,'olist/'+name)).upper()}}}'/>"
def sheet(name,rows,cols,mark,encodings='',extra='',sort='',labels=True):
    label="<style><style-rule element='mark'><format attr='mark-labels-show' value='true'/></style-rule></style>" if labels else ''
    slices=''.join(f'<column>{ref(f)}</column>' for f in FILTERS)+("<column>"+ref('[:Measure Names]')+"</column>" if extra else '')
    return (f"<worksheet name={quoteattr(name)}><table><view>{SOURCES}{DEPENDENCIES}{extra}{shared_filters()}{sort}<slices>{slices}</slices>"
            f"<aggregation value='true'/></view><style/><panes><pane selection-relaxation-option='selection-relaxation-allow'>"
            f"<view><breakdown value='auto'/></view><mark class='{mark}'/>{f'<encodings>{encodings}</encodings>' if encodings else ''}{label}</pane></panes>"
            f"<rows>{rows}</rows><cols>{cols}</cols></table>{ident(name)}</worksheet>")
def bars(name,dimension,measure):
    d,m=ref(f'[none:{dimension}:nk]'),ref(measure)
    return sheet(name,d,m,'Bar',f"<text column='{m}'/>",sort=f"<computed-sort column='{d}' direction='DESC' using='{m}'/>")
def workbook():
    kpis=['[sum:sales_brl:qk]','[usr:orders:qk]','[usr:items:qk]','[usr:aov:qk]','[sum:freight_brl:qk]','[usr:freight_share:qk]']
    members=''.join(f"<groupfilter function='member' level='[:Measure Names]' member='&quot;{ref(k)}&quot;'/>" for k in kpis)
    order=''.join(f"<bucket>&quot;{ref(k)}&quot;</bucket>" for k in kpis)
    names=ref('[:Measure Names]')
    sales=ref('[sum:sales_brl:qk]')
    sheets=[
        sheet('KPIs','',names,'Text',f"<text column='{ref('[Multiple Values]')}'/>",
              extra=f"<filter class='categorical' column='{names}'><groupfilter function='union' user:op='manual'>{members}</groupfilter></filter>",
              sort=f"<manual-sort column='{names}' direction='ASC'><dictionary>{order}</dictionary></manual-sort>"),
        sheet('Monthly sales',sales,ref('[tmn:purchase_date:qk]'),'Line',labels=False),
        bars('Sales by state','state','[sum:sales_brl:qk]'),
        bars('Sales by category','category','[sum:sales_brl:qk]'),
        bars('Items by category','category','[usr:items:qk]'),
        sheet('Category by state',ref('[none:category:nk]'),ref('[none:state:nk]'),'Square',f"<color column='{sales}'/><text column='{sales}'/>",
              sort=''.join(f"<computed-sort column='{ref(d)}' direction='DESC' using='{sales}'/>" for d in ('[none:category:nk]','[none:state:nk]'))),
        bars('Freight share by state','state','[usr:freight_share:qk]')]
    layouts={'Sales overview':[('KPIs',0,8000,100000,15000),('Monthly sales',0,23000,58000,38000),('Sales by state',58000,23000,42000,38000),
                               ('Sales by category',0,61000,50000,39000),('Items by category',50000,61000,50000,39000)],
             'Market mix':[('Category by state',0,8000,64000,92000),('Freight share by state',64000,8000,36000,92000)]}
    boards=windows=''
    for title,zones in layouts.items():
        inner=''.join(f"<zone h='8000' id='{10+i}' name={quoteattr(zones[0][0])} param='{ref(f)}' type-v2='filter' mode='checkdropdown' w='33333' x='{33333*i}' y='0'/>" for i,f in enumerate(FILTERS))
        inner+=''.join(f"<zone h='{h}' id='{20+i}' name={quoteattr(n)} w='{w}' x='{x}' y='{y}'/>" for i,(n,x,y,w,h) in enumerate(zones))
        boards+=(f"<dashboard name={quoteattr(title)}><style/><size maxheight='900' maxwidth='1300' minheight='900' minwidth='1300' sizing-mode='fixed'/>"
                 f"<zones><zone h='100000' id='1' type-v2='layout-basic' w='100000' x='0' y='0'>{inner}</zone></zones>{ident(title)}</dashboard>")
        points=''.join(f"<viewpoint name={quoteattr(z[0])}><zoom type='entire-view'/></viewpoint>" if z[0] in ('KPIs','Monthly sales') else f"<viewpoint name={quoteattr(z[0])}/>" for z in zones)
        top='' if windows else " maximized='true'"
        windows+=f"<window class='dashboard'{top} name={quoteattr(title)}><viewpoints>{points}</viewpoints><active id='-1'/>{ident('window/'+title)}</window>"
    source=''.join(f"<column datatype='{f[2]}' name='{f[0]}' ordinal='{i}'/>" for i,f in enumerate(FIELDS))
    return (f"""<?xml version='1.0' encoding='utf-8'?>
<workbook original-version='26.1' source-build='0.0.0 (0000.0.0.0)' source-platform='win' version='26.1' xmlns:user='http://www.tableausoftware.com/xml/user'>
<document-format-change-manifest><ManifestByVersion/></document-format-change-manifest><preferences/>
<datasources><datasource caption='Olist delivered items' inline='true' name='{DS}' version='26.1'><connection class='federated'><named-connections>
<named-connection caption='olist_dashboard' name='textscan.olist'><connection class='textscan' directory='Data' filename='olist_dashboard.csv' password='' server=''/></named-connection></named-connections>
<relation connection='textscan.olist' name='olist_dashboard.csv' table='[olist_dashboard#csv]' type='table'><columns character-set='UTF-8' header='yes' locale='en_US' separator=','>{source}</columns></relation></connection>
<aliases enabled='yes'/>{columns()}</datasource></datasources>
<shared-views><shared-view name='{DS}'>{SOURCES}{DEPENDENCIES}{shared_filters()}</shared-view></shared-views>
<worksheets>{''.join(sheets)}</worksheets><dashboards>{boards}</dashboards><windows>{windows}</windows></workbook>""")
def build(folder):
    xml=workbook()
    ET.fromstring(xml.encode())
    with ZipFile(folder/'Olist_Module3.twbx','w',ZIP_DEFLATED) as z:
        z.writestr('Olist_Module3.twb',xml)
        z.write(folder/'olist_dashboard.csv','Data/olist_dashboard.csv')
