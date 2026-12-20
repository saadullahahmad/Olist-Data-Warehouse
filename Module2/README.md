# Olist marketplace | UMT Data Warehousing & BI | Category B

**Repository edition.** Start with [the root instructions](../README.md). Run `python restore.py` from the root to unpack the original sources and SQLite export. Run `python rebuild.py` to generate all intermediate CSV inputs. The optional PyQt5 captures can be regenerated from Module2 with `python viewer.py --capture`. Four captures are embedded in the Module 2 report.


Read Module2_Report.pdf first. Open Olist.sqlite directly with any current SQLite client. Run sql/04_analysis.sql and sql/05_kpis.sql in that database. For a quick test run SELECT COUNT(*) FROM delivered and expect 110197. The SQL uses window functions (SQLite 3.25 or newer).

## Rebuild on Windows

Extract the entire ZIP. In the Module2 folder run `py -3 build.py` (or `python build.py`). On Linux or macOS use `python3 build.py`. Python 3.10+ with sqlite3 is sufficient. No downloads or account needed. Rebuilding replaces the generated database after validation and regenerates results/*.csv. Keep input/ and sql/ beside build.py. The PDF is a fixed report of the supplied run.

01_schema and 02_load are builder steps. Python fills the temporary stage between them in the same connection. Do not run these against the populated file. 03_checks is independently runnable. Its six statements correspond to check1 through check6. A header-only check2 means no foreign key violations. Q1 through Q5 follow the order in 04_analysis. Validation compares 05_kpis against independent Decimal totals from order_items.csv and orders.csv, including a count of all delivered headers. A mismatch stops the build. The three CSV inputs are unchanged Module 1 cleaned outputs.

schema.dmql is a conceptual cube definition, not SQLite syntax. Measures are stored in centavos. Customer attributes are a set, not a single roll-up path. Use the geographic hierarchy in the report. Order ID and line number identify detail rows. Apply the delivered status before computing business KPIs.

## Viva prompts

- Why two counts? COUNT(*) counts units. COUNT(DISTINCT order_id) counts checkouts. One order may span categories.
- Why keep canceled lines? They allow reconciliation to the source. The delivered view excludes them from sales.
- Why use integer money? Centavos sum exactly. Convert to BRL after aggregation.
- Why does an order-level freight ratio differ from the portfolio ratio? The portfolio divides total freight by total merchandise, weighting orders by merchandise value.
- How would you add payments? Aggregate each fact independently to order level before joining. Joining payment lines to item lines directly multiplies values.

Data derived from Olist, Brazilian E-Commerce Public Dataset by Olist, https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce . Preserve source attribution and applicable dataset terms. See report for tools and assistance.

## Inspect and reproduce the SQL evidence

Open [the complete project](https://github.com/saadullahahmad/Olist-Data-Warehouse) or [download both modules](https://github.com/saadullahahmad/Olist-Data-Warehouse/archive/refs/heads/main.zip). The report includes SQL on pages 11 and 12 and captures on pages 13 and 14. The optional viewer requires PyQt5. With PyQt5 installed, run `python viewer.py` for an interactive read-only window or `python viewer.py --capture` to regenerate screenshots. Images 01–05 correspond to Q1–Q5, 06 to all KPIs and 07–12 to the six checks. The viewer uses the SQLite library provided by its Python installation. The build and queries do not require PyQt5.
