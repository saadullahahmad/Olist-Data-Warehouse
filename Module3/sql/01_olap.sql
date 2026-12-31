-- O1 Roll-up: quarter to year to all periods. Orders are recounted at each level.
WITH levels AS (
 SELECT 1 AS depth,quarter AS period,order_id,price_ct,freight_ct FROM delivered
 UNION ALL SELECT 2,CAST(year AS TEXT)||' total',order_id,price_ct,freight_ct FROM delivered
 UNION ALL SELECT 3,'All periods',order_id,price_ct,freight_ct FROM delivered)
SELECT CASE depth WHEN 1 THEN 'Quarter' WHEN 2 THEN 'Year' ELSE 'All' END AS level,period,sum(price_ct)/100.0 AS sales,count(DISTINCT order_id) AS orders,count(*) AS items,round(sum(price_ct)/100.0/count(DISTINCT order_id),2) AS aov FROM levels GROUP BY depth,period ORDER BY substr(period,1,4),depth,period;
-- O2 Drill-down: the 2017-Q4 quarter to its months
SELECT quarter,month,sum(price_ct)/100.0 AS sales,round(100.0*sum(price_ct)/sum(sum(price_ct)) OVER(),2) AS share_pct,count(DISTINCT order_id) AS orders,count(*) AS items FROM delivered WHERE quarter='2017-Q4' GROUP BY quarter,month ORDER BY month;
-- O3 Drill-down: November 2017 to its five highest days
SELECT day,sum(price_ct)/100.0 AS sales,round(100.0*sum(price_ct)/(SELECT sum(price_ct) FROM delivered WHERE month='2017-11'),2) AS share_pct,count(DISTINCT order_id) AS orders,count(*) AS items FROM delivered WHERE month='2017-11' GROUP BY day ORDER BY sales DESC,day LIMIT 5;
-- O4 Slice: one state (SP), with each category's share there and nationwide
WITH sp AS (SELECT category,sum(price_ct) AS ct,count(*) AS items FROM delivered WHERE state='SP' GROUP BY category),
brazil AS (SELECT category,sum(price_ct) AS ct FROM delivered GROUP BY category)
SELECT category,sp.ct/100.0 AS sp_sales,sp.items AS sp_items,round(100.0*sp.ct/(SELECT sum(ct) FROM sp),2) AS sp_share_pct,round(100.0*brazil.ct/(SELECT sum(ct) FROM brazil),2) AS brazil_share_pct FROM sp JOIN brazil USING(category) ORDER BY sp_sales DESC,category LIMIT 5;
-- O5 Dice: January to August in both years, three states and three categories
SELECT category,state,sum(CASE WHEN year=2017 THEN price_ct ELSE 0 END)/100.0 AS sales_2017,sum(CASE WHEN year=2018 THEN price_ct ELSE 0 END)/100.0 AS sales_2018,round(100.0*sum(CASE WHEN year=2018 THEN price_ct ELSE 0 END)/sum(CASE WHEN year=2017 THEN price_ct ELSE 0 END)-100,1) AS growth_pct FROM delivered WHERE year IN (2017,2018) AND substr(month,6,2) BETWEEN '01' AND '08' AND state IN ('SP','RJ','MG') AND category IN ('Health Beauty','Watches Gifts','Bed Bath Table') GROUP BY category,state ORDER BY category,sales_2018 DESC;
-- O6 Pivot: category rows by customer state columns, merchandise sales in BRL
WITH leaders AS (SELECT category FROM delivered GROUP BY category ORDER BY sum(price_ct) DESC,category LIMIT 6)
SELECT CASE WHEN category IN (SELECT category FROM leaders) THEN category ELSE 'All other categories' END AS category_group,
sum(CASE WHEN state='SP' THEN price_ct ELSE 0 END)/100.0 AS SP,sum(CASE WHEN state='RJ' THEN price_ct ELSE 0 END)/100.0 AS RJ,sum(CASE WHEN state='MG' THEN price_ct ELSE 0 END)/100.0 AS MG,sum(CASE WHEN state='RS' THEN price_ct ELSE 0 END)/100.0 AS RS,sum(CASE WHEN state='PR' THEN price_ct ELSE 0 END)/100.0 AS PR,
sum(CASE WHEN state NOT IN ('SP','RJ','MG','RS','PR') THEN price_ct ELSE 0 END)/100.0 AS other_states,sum(price_ct)/100.0 AS total FROM delivered GROUP BY 1 ORDER BY category_group='All other categories',total DESC;
