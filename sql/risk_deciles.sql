WITH bins AS (SELECT fraud,risk,ntile(10) OVER(ORDER BY risk DESC,id) bucket
FROM scores JOIN events USING(id)) SELECT bucket,avg(risk) predicted,avg(fraud) observed
FROM bins
GROUP BY bucket
LIMIT :n;
