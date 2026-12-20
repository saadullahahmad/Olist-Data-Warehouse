"""Build a portable Tableau workbook from the eight leading categories by value."""
import pandas as pd
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.etree import ElementTree as ET
root=Path(__file__).resolve().parents[1]/'bi'
data=pd.read_csv(root/'category.csv').nlargest(8,'sales_brl')[['category','sales_brl','items']]
data.to_csv(root/'leaders.csv',index=False)
cols=[('category','string','dimension','nominal'),('sales_brl','real','measure','quantitative'),('items','integer','measure','quantitative')]
defs=''.join(f'<column datatype="{t}" name="[{n}]" role="{r}" type="{ty}" />' for n,t,r,ty in cols)
conn=''.join(f'<column datatype="{t}" name="{n}" ordinal="{i}"/>' for i,(n,t,r,ty) in enumerate(cols))
xml=f"""<?xml version="1.0" encoding="utf-8"?>
<workbook original-version="10.5" version="10.5" xmlns:user="http://www.tableausoftware.com/xml/user">
<preferences/><datasources><datasource caption="Top eight by sales" inline="true" name="olist" version="10.5">
<connection class="textscan" directory="Data" filename="leaders.csv" password="" server="">
<relation name="leaders" table="[leaders#csv]" type="table"><columns character-set="UTF-8" header="yes" locale="en_US" separator=",">{conn}</columns></relation></connection>
{defs}</datasource></datasources><worksheets>"""
zones=''
for i,(name,col) in enumerate([('Sales in BRL','sales_brl'),('Items sold','items')]):
    xml+=f"""<worksheet name="{name}"><table><view><datasources><datasource caption="Top eight by sales" name="olist"/></datasources>
<datasource-dependencies datasource="olist">{defs}
<column-instance column="[category]" derivation="None" name="[none:category:nk]" pivot="key" type="nominal"/>
<column-instance column="[{col}]" derivation="Sum" name="[sum:{col}:qk]" pivot="key" type="quantitative"/>
</datasource-dependencies><aggregation value="true"/></view><style/><panes><pane selection-relaxation-option="selection-relaxation-allow"><view><breakdown value="auto"/></view><mark class="Bar"/><encodings><text column="[olist].[sum:{col}:qk]"/></encodings></pane></panes>
<rows>[olist].[none:category:nk]</rows><cols>[olist].[sum:{col}:qk]</cols></table></worksheet>"""
    zones+=f'<zone h="50000" id="{i+1}" name="{name}" w="100000" x="0" y="{50000*i}"/>'
xml+=f"""</worksheets><dashboards><dashboard name="Olist category leaders"><style/><size maxheight="840" maxwidth="1100" minheight="840" minwidth="1100"/><zones>{zones}</zones></dashboard></dashboards></workbook>"""
ET.fromstring(xml)
with ZipFile(root/'Category_leaders.twbx','w',ZIP_DEFLATED) as z:
    z.writestr('Olist.twb',xml)
    z.write(root/'leaders.csv','Data/leaders.csv')
