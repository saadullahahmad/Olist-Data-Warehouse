-- Q1 Peak purchase months
SELECT month,sum(price_ct)/100.0 AS sales,count(DISTINCT order_id) AS orders,count(*) AS items FROM delivered GROUP BY month ORDER BY sales DESC,month LIMIT 5;
-- Q2 Customer states
SELECT state,sum(price_ct)/100.0 AS sales,round(100.0*sum(price_ct)/(SELECT sum(price_ct) FROM delivered),2) AS share_pct,count(DISTINCT order_id) AS orders FROM delivered GROUP BY state ORDER BY sales DESC,state LIMIT 5;
-- Q3 Category leaders on either measure
WITH totals AS (SELECT category,sum(price_ct)/100.0 AS sales,count(*) AS items FROM delivered GROUP BY category),
ranked AS (SELECT *,rank() OVER(ORDER BY sales DESC) AS sales_rank,rank() OVER(ORDER BY items DESC) AS volume_rank FROM totals)
SELECT * FROM ranked WHERE sales_rank<=3 OR volume_rank<=3 ORDER BY sales_rank,category;
-- Q4 Freight relative to sales for large markets
SELECT state,count(DISTINCT order_id) AS orders,sum(freight_ct)/100.0 AS freight,round(100.0*sum(freight_ct)/sum(price_ct),2) AS freight_pct FROM delivered GROUP BY state HAVING count(DISTINCT order_id)>=1000 ORDER BY freight_pct DESC,state LIMIT 5;
-- Q5 Basket size
WITH baskets AS (SELECT order_id,count(*) AS n,sum(price_ct) AS amount FROM delivered GROUP BY order_id)
SELECT CASE WHEN n=1 THEN 'Single' ELSE 'Multiple' END AS basket,count(*) AS orders,sum(n) AS items,sum(amount)/100.0 AS sales,round(avg(amount)/100,2) AS aov FROM baskets GROUP BY 1 ORDER BY orders DESC;
