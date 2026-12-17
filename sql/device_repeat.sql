WITH seq AS (SELECT *,row_number() OVER(PARTITION BY customer,device ORDER BY ts) visit
FROM events) SELECT visit=1 first_use,count(*) volume,avg(fraud) rate
FROM seq
GROUP BY 1
LIMIT :n;
