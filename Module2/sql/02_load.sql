BEGIN;
INSERT INTO dim_date(day,month,quarter,year)
SELECT DISTINCT day,substr(day,1,7),substr(day,1,4)||'-Q'||((CAST(substr(day,6,2) AS INTEGER)+2)/3),substr(day,1,4) FROM stage ORDER BY day;
INSERT INTO dim_customer(customer_id,buyer,city,state) SELECT DISTINCT customer_id,buyer,city,state FROM stage ORDER BY customer_id;
INSERT INTO dim_product(product_id,category) SELECT DISTINCT product_id,category FROM stage ORDER BY product_id;
INSERT INTO dim_seller(seller_id) SELECT DISTINCT seller_id FROM stage ORDER BY seller_id;
INSERT INTO dim_status(status) SELECT DISTINCT status FROM stage ORDER BY status;
INSERT INTO fact_item
SELECT order_id,line_no,date_key,customer_key,product_key,seller_key,status_key,price_ct,freight_ct
FROM stage JOIN dim_date USING(day) JOIN dim_customer USING(customer_id)
JOIN dim_product USING(product_id) JOIN dim_seller USING(seller_id) JOIN dim_status USING(status);
CREATE VIEW delivered AS
SELECT order_id,line_no,day,month,quarter,year,buyer,state,city,category,product_id,seller_id,price_ct,freight_ct
FROM fact_item JOIN dim_date USING(date_key) JOIN dim_customer USING(customer_key)
JOIN dim_product USING(product_key) JOIN dim_seller USING(seller_key) JOIN dim_status USING(status_key)
WHERE status='delivered';
COMMIT;
