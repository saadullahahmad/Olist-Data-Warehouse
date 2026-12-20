PRAGMA foreign_keys=ON;
CREATE TEMP TABLE stage(order_id TEXT,line_no INTEGER,day TEXT,customer_id TEXT,buyer TEXT,city TEXT,state TEXT,product_id TEXT,category TEXT,seller_id TEXT,status TEXT,price_ct INTEGER,freight_ct INTEGER, PRIMARY KEY(order_id,line_no));
CREATE TABLE dim_date(date_key INTEGER PRIMARY KEY,day TEXT NOT NULL UNIQUE,month TEXT NOT NULL,quarter TEXT NOT NULL,year INTEGER NOT NULL);
CREATE TABLE dim_customer(customer_key INTEGER PRIMARY KEY,customer_id TEXT NOT NULL UNIQUE,buyer TEXT NOT NULL,city TEXT NOT NULL,state TEXT NOT NULL);
CREATE TABLE dim_product(product_key INTEGER PRIMARY KEY,product_id TEXT NOT NULL UNIQUE,category TEXT NOT NULL);
CREATE TABLE dim_seller(seller_key INTEGER PRIMARY KEY,seller_id TEXT NOT NULL UNIQUE);
CREATE TABLE dim_status(status_key INTEGER PRIMARY KEY,status TEXT NOT NULL UNIQUE);
CREATE TABLE fact_item(
 order_id TEXT NOT NULL,line_no INTEGER NOT NULL CHECK(line_no>0),
 date_key INTEGER NOT NULL REFERENCES dim_date,
 customer_key INTEGER NOT NULL REFERENCES dim_customer,
 product_key INTEGER NOT NULL REFERENCES dim_product,
 seller_key INTEGER NOT NULL REFERENCES dim_seller,
 status_key INTEGER NOT NULL REFERENCES dim_status,
 price_ct INTEGER NOT NULL CHECK(price_ct>=0),
 freight_ct INTEGER NOT NULL CHECK(freight_ct>=0),
 PRIMARY KEY(order_id,line_no)) WITHOUT ROWID;
