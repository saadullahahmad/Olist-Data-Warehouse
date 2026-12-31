-- One row per filter combination to compare with the KPI cards in both dashboards
WITH views AS (
 SELECT 1 AS n,'No filter' AS filters,* FROM delivered
 UNION ALL SELECT 2,'Year = 2017',* FROM delivered WHERE year=2017
 UNION ALL SELECT 3,'State = SP',* FROM delivered WHERE state='SP'
 UNION ALL SELECT 4,'Category = Bed Bath Table',* FROM delivered WHERE category='Bed Bath Table'
 UNION ALL SELECT 5,'Year = 2018, State = SP, Category = Health Beauty',* FROM delivered WHERE year=2018 AND state='SP' AND category='Health Beauty')
SELECT filters,sum(price_ct)/100.0 AS sales,count(DISTINCT order_id) AS orders,count(*) AS items,sum(freight_ct)/100.0 AS freight,
round(sum(price_ct)/100.0/count(DISTINCT order_id),2) AS aov,round(100.0*sum(freight_ct)/sum(price_ct),2) AS freight_pct FROM views GROUP BY n,filters ORDER BY n;
