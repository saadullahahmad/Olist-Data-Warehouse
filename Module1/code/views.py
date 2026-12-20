from pathlib import Path
import pandas as pd
from playwright.sync_api import sync_playwright
import os
root=Path(__file__).resolve().parents[1]
df=pd.read_csv(root/'bi/delivered.csv')
df['order']=pd.factorize(df.order_id)[0]
df['cents']=(100*df.sales_brl).round().astype(int)
data=df[['month','state','category','order','cents']].to_json(orient='values')
path=root/'bi/Explore.html'
path.write_text((root/'code/dashboard.html').read_text(encoding='utf8').replace('DATAHERE',data),encoding='utf8')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv("BROWSER_PATH"))
    page=browser.new_page(viewport={'width':1280,'height':760})
    page.goto(path.as_uri())
    assert '13,221,498' in page.inner_text('#cards')
    for view in ['a','b']:
        page.click('#'+view)
        page.locator('main').screenshot(path=root/f'evidence/{view}.png')
        page.select_option('#year','2017')
        assert '13,221,498' not in page.inner_text('#cards')
        page.select_option('#year','')
    browser.close()
