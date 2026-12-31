# Olist marketplace sales and product demand

University of Management and Technology · Data Warehousing and Business Intelligence · Category B

[Download all modules](https://github.com/saadullahahmad/Olist-Data-Warehouse/archive/refs/heads/main.zip)

| Sequence | Scope | Start here |
| --- | --- | --- |
| 01 | Five Olist sources, cleaning, joins and descriptive analysis | [Module 1 report](Module1/Module1_Report.pdf) |
| 02 | Star schema, integrity checks, five SQL analyses and six validated KPIs | [Module 2 report](Module2/Module2_Report.pdf) |
| 03 | Six OLAP queries, filtered KPI checks, and inputs for the Looker Studio and Tableau dashboards | [Module 3 notes](Module3/) |

## Open the database

Extract the ZIP and run `python restore.py` from the top folder. This uses the Python standard library to unpack the SQLite export and join the two large source tables. It verifies all three restored files before writing them. You can now query Module2/Olist.sqlite directly. Both reports and all CSV query results can also be read without installing software.

## Rebuild all modules

Use a fresh extraction with Python 3.11 or 3.12. The following commands restore the sources, regenerate the cleaned files and Tableau workbook, transfer the three inputs and rebuild the warehouse. They then run the OLAP queries and write the dashboard files.

```sh
python -m pip install pandas==2.2.3
python rebuild.py
```

For optional dashboard and screenshot generation, see the [Module 1 notes](Module1/) and [Module 2 notes](Module2/). Public files omit account screenshots and nonpublic dashboard links. The public Module 1 report uses the same aggregate data for its charts.

The second module uses Python's standard library. Open the generated Module2/Olist.sqlite with a SQLite client and execute [the five queries](Module2/sql/04_analysis.sql) and [KPI calculations](Module2/sql/05_kpis.sql). The [validation output](Module2/results/validation.csv) compares SQL totals with the cleaned headers and items. The optional PyQt5 viewer displays the results without modifying the database.

### Expected results

112,650 source items, 110,197 delivered units, 96,478 delivered orders, R$13,221,498.11 in merchandise sales and R$2,198,275.64 in freight. The largest category by merchandise value was Health Beauty. Bed Bath Table led by units.

### Data and attribution

[Olist, Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). The project uses orders, order items, customers, products and the product category translation table. Preserve Olist attribution and follow the dataset terms. This is an academic analysis of Brazilian transactions. No simulated transactions are included. OpenAI Codex assisted with code, testing and writing.
