SELECT id, customer,ts,count(*) OVER(PARTITION BY customer ORDER BY unixepoch(ts) RANGE BETWEEN 86400 PRECEDING AND 1 PRECEDING) prior_day
FROM events ORDER BY id
LIMIT :n;
