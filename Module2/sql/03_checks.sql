PRAGMA integrity_check;
PRAGMA foreign_key_check;
SELECT 'fact_item' AS relation,count(*) AS rows FROM fact_item
UNION ALL SELECT 'dim_date',count(*) FROM dim_date
UNION ALL SELECT 'dim_customer',count(*) FROM dim_customer
UNION ALL SELECT 'dim_product',count(*) FROM dim_product
UNION ALL SELECT 'dim_seller',count(*) FROM dim_seller
UNION ALL SELECT 'dim_status',count(*) FROM dim_status;
SELECT count(*) AS duplicate_keys FROM (SELECT order_id,line_no FROM fact_item GROUP BY 1,2 HAVING count(*)>1);
SELECT count(*) AS inconsistent_orders FROM (SELECT order_id FROM fact_item GROUP BY order_id HAVING count(DISTINCT customer_key)>1 OR count(DISTINCT date_key)>1 OR count(DISTINCT status_key)>1);
SELECT status,count(*) AS items,count(DISTINCT order_id) AS orders FROM fact_item JOIN dim_status USING(status_key) GROUP BY status ORDER BY items DESC;
