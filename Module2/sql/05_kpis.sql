SELECT sum(price_ct)/100.0 AS sales,count(DISTINCT order_id) AS orders,count(*) AS items,
sum(freight_ct)/100.0 AS freight,round(sum(price_ct)/100.0/count(DISTINCT order_id),2) AS aov,
round(100.0*sum(freight_ct)/sum(price_ct),2) AS freight_pct FROM delivered;
