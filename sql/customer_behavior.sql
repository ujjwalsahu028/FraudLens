SELECT customer,count(*) volume,avg(amount) ticket,count(DISTINCT device) devices,sum(fraud) hits
FROM events JOIN customers USING(customer)
GROUP BY customer ORDER BY devices DESC,customer
LIMIT :n;
