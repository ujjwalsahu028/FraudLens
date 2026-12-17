# A review desk with finite capacity

## Validation decision

The primary goal is ranking quality across changing workloads. AP measures this across recall levels. The 200-slot replay is a secondary check using raw validation probabilities, a 15% floor and a 25% escalation threshold. Each candidate below filled 200 slots from 15,000 events with 363 positives. No review costs $53,672.70 in this simulation.

| Candidate | AP | Hits | Precision@200 | Recall@200 | Total USD |
|---|---:|---:|---:|---:|---:|
| Random Forest | .14421 | 59 | 29.5% | 16.25% | 51,225.68 |
| Histogram boosting, 7 leaves | .14579 | 52 | 26.0% | 14.33% | 51,031.56 |
| Histogram boosting, 15 leaves | .12666 | 41 | 20.5% | 11.29% | 50,347.09 |
| Logistic regression | .09383 | 34 | 17.0% | 9.37% | 49,231.12 |

Seven-leaf boosting leads on AP. The forest finds more cases at fixed capacity, while logistic regression captures more dollars under these assumptions. The largest tickets can dominate a single replay. If staffing is fixed or net recovery becomes primary, predeclare that objective and compare on new chronological windows. Keep the current holdout out of reselection.

## Queue rules

Rank the entire evaluation batch by descending estimated risk, then earlier transaction ID. The default desk has 200 slots per batch. This is a retrospective batch prioritization exercise. An instant authorization service cannot observe the entire future batch ranking.

The lower cutoff determines eligibility. At or above the upper cutoff an eligible payment receives escalation priority. Cases above capacity go to overflow with no assumed recovery. All remaining payments are allowed. Each worked payment consumes one slot. Both action types have the same financial assumptions, so changing only the escalation cutoff affects routing and leaves modeled cost unchanged.

| Assumption | Base value |
|---|---:|
| Gross fraud loss | 100% of labeled fraud amount |
| Recovery on worked fraud | 70% |
| Review expense | $4 per worked payment |
| Incremental customer friction | $8 per worked legitimate payment |

Residual exposure equals gross loss less assumed recovery on worked fraud. Add review expenses and friction for total policy cost. The comparison case with zero slots bears all gross losses. Changing capacity while holding unit assumptions constant isolates the effect of extra investigations. Dollar amounts are hypothetical USD.

The validation grid prefers the highest tied minimum-cost floor. The same absolute capacity applies to a larger test period, so review share changes. A high-risk small payment can displace a lower-risk large payment. Evaluate expected recoverable dollars as an alternative ordering in a future pilot. Track complaint and appeal rates alongside recovery. A simulated difference alone cannot justify production blocking.
