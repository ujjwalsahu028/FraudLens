SELECT method,channel,sum(CASE WHEN fraud=0 THEN amount ELSE 0 END) legitimate,avg(fraud) rate
FROM events
GROUP BY method,channel ORDER BY rate DESC
LIMIT :n;
