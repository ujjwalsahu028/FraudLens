SELECT id,ts,amount,risk,row_number() OVER(ORDER BY risk DESC,id) priority
FROM scores JOIN events USING(id) ORDER BY priority
LIMIT :n;
