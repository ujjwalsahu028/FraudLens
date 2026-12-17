SELECT strftime('%H',ts) hour,channel,avg(fraud) rate,count(*) volume
FROM events
GROUP BY 1,2 ORDER BY rate DESC
LIMIT :n;
