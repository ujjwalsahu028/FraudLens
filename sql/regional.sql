SELECT region,sum(fraud*amount) exposure,sum(amount) turnover
FROM events
GROUP BY region ORDER BY exposure DESC
LIMIT :n;
