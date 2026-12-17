SELECT merchant,segment,count(*) volume,avg(fraud) rate,sum(amount*fraud) exposure
FROM events JOIN merchants USING(merchant)
GROUP BY merchant HAVING count(*)>=50 ORDER BY exposure DESC
LIMIT :n;
