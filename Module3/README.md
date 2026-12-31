# Module 3: dashboards and OLAP

Run these from the top folder. `restore.py` unpacks the warehouse, and `build.py` needs only the Python standard library.

```sh
python restore.py
python Module3/build.py
```

| Output | Use |
| --- | --- |
| `results/O1.csv` to `O6.csv` | Roll-up, two drill-downs, slice, dice and pivot, from `sql/01_olap.sql` |
| `results/dashboard_checks.csv` | Correct KPI values for five filter settings, from `sql/02_dashboard_checks.sql` |
| `dashboard/olist_dashboard.csv` | One row per delivered item. Upload this to Google Data Studio |
| `dashboard/Olist_Module3.twbx` | Tableau workbook with the same data inside |

The build stops if the OLAP totals or the filtered KPIs do not match the warehouse. The workbook XML validates against Tableau's published 2026.1 schema. It has not been opened in Tableau by the build, so check its KPI cards against the table below.

## Tableau

1. Install the free [Tableau Desktop Public Edition](https://www.tableau.com/products/public/download), version 2026.1 or newer.
2. Open `Olist_Module3.twbx`. It has two dashboards, **Sales overview** and **Market mix**, with Year, State and Category filters that apply to every chart.
3. With no filter set, compare the KPI cards with the first row of the table below.
4. Take a full-window screenshot of each dashboard.
5. On **Sales overview**, set Year to 2018, State to SP and Category to Health Beauty. Check the last row of the table and take a third screenshot.

If the file does not open, choose Connect, Text file and select `olist_dashboard.csv`. Create the calculated fields listed below, using `COUNTD` in place of `COUNT_DISTINCT`, and build the same charts.

## Google Data Studio (formerly Looker Studio)

1. Sign in at <https://datastudio.google.com>. Choose Create, Data source, CSV file upload. Add `olist_dashboard.csv` and choose Connect.
2. Set `purchase_date` to Date, `year` to Text, and `sales_brl` and `freight_brl` to Number.
3. Add these calculated fields:

| Field | Formula |
| --- | --- |
| Orders | `COUNT_DISTINCT(order_id)` |
| Average order value | `SUM(sales_brl) / COUNT_DISTINCT(order_id)` |
| Freight share | `SUM(freight_brl) / SUM(sales_brl)` (type Percent) |

4. Choose Create report. Add three drop-down controls across the top for `year`, `state` and `category`.
5. Add six scorecards: sum of `sales_brl`, Orders, Record Count (rename it Items), Average order value, sum of `freight_brl` and Freight share.
6. Add a time series of `sales_brl` by `purchase_date` with the date set to Year Month.
7. Add bar charts of `sales_brl` by `state`, `sales_brl` by `category` and Record Count by `category`. Sort each one descending and show ten bars.
8. If the report has a date range control or a default date range, set it to 1 September 2016 to 31 August 2018. Otherwise recent-date defaults can hide all the data.
9. Take one full screenshot with no filter and one with Year 2018, State SP and Category Health Beauty.

## Correct KPI values

| Filters | Sales (R$) | Orders | Items | Average order (R$) | Freight (R$) | Freight share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 13,221,498.11 | 96,478 | 110,197 | 137.04 | 2,198,275.64 | 16.63% |
| Year 2017 | 5,962,902.01 | 43,428 | 49,556 | 137.31 | 958,633.23 | 16.08% |
| State SP | 5,067,633.16 | 40,501 | 46,448 | 125.12 | 702,069.99 | 13.85% |
| Category Bed Bath Table | 1,023,434.76 | 9,272 | 10,953 | 110.38 | 201,774.50 | 19.72% |
| 2018, SP, Health Beauty | 298,148.40 | 2,442 | 2,739 | 122.09 | 37,723.76 | 12.65% |
