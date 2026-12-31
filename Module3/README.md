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
| `dashboard/olist_dashboard.csv` | One row per delivered item, for Tableau or a new Data Studio report |
| `dashboard/Olist_Module3.twbx` | Tableau workbook with the same data inside |

The build stops if the OLAP totals or the filtered KPIs do not match the warehouse. The workbook XML validates against Tableau's published 2026.1 schema. It has not been opened in Tableau by the build, so check its KPI cards against the table below.

## Tableau

1. Install the free [Tableau Desktop Public Edition](https://www.tableau.com/products/public/download), version 2026.1 or newer.
2. Open `Olist_Module3.twbx`. It has two dashboards, **Sales overview** and **Market mix**, with Year, State and Category filters that apply to every chart.
3. With no filter set, compare the KPI cards with the first row of the table below.
4. Take a full-window screenshot of each dashboard.
5. On **Sales overview**, set State to SP only. Check the State SP row of the table and take a third screenshot.

If the file does not open, choose Connect, Text file and select `olist_dashboard.csv`. Create the calculated fields listed below, using `COUNTD` in place of `COUNT_DISTINCT`, and build the same charts.

## Google Data Studio (formerly Looker Studio)

Use the Module 1 report, **Olist | Marketplace sales and category performance**. Its source is `Module1/bi/Olist_Sales.csv`, with one row per month and state. Each order has one month and one state, so its order counts can be added.

1. Open the report at <https://datastudio.google.com>, choose Edit and go to the **Sales overview** page.
2. Choose Add a control, Drop-down list. Set its control field to `State` and place it at the top.
3. Choose Add a chart, Scorecard, and add one each for `Sales_BRL`, `Orders`, `Items` and `Freight_BRL`. Each should use Sum.
4. Add two more scorecards. For each, choose the metric, then Add calculated field:

| Name | Formula |
| --- | --- |
| Average order value | `SUM(Sales_BRL) / SUM(Orders)` |
| Freight share | `SUM(Freight_BRL) / SUM(Sales_BRL)` (type Percent) |

5. Choose View. Take a screenshot of the whole page with no filter.
6. Set State to SP only and take a second screenshot.

To build a new report instead, upload `olist_dashboard.csv` and use `COUNT_DISTINCT(order_id)` for orders and Record Count for items.

## Correct KPI values

| Filters | Sales (R$) | Orders | Items | Average order (R$) | Freight (R$) | Freight share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 13,221,498.11 | 96,478 | 110,197 | 137.04 | 2,198,275.64 | 16.63% |
| Year 2017 | 5,962,902.01 | 43,428 | 49,556 | 137.31 | 958,633.23 | 16.08% |
| State SP | 5,067,633.16 | 40,501 | 46,448 | 125.12 | 702,069.99 | 13.85% |
| Category Bed Bath Table | 1,023,434.76 | 9,272 | 10,953 | 110.38 | 201,774.50 | 19.72% |
| 2018, SP, Health Beauty | 298,148.40 | 2,442 | 2,739 | 122.09 | 37,723.76 | 12.65% |
