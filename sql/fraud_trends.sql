WITH daily AS (SELECT date(ts) day, count(*) volume,sum(fraud) hits
FROM events
GROUP BY 1)
SELECT *,1.0*sum(hits) OVER w/sum(volume) OVER w rate_7d
FROM daily WINDOW w AS (ORDER BY day ROWS 6 PRECEDING) ORDER BY day DESC
LIMIT :n;
