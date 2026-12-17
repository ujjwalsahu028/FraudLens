# Data dictionary

All data are synthetic. Seed 42 generates unique UTC seconds uniformly across 120 days from 1 January 2025. Activity has no realistic weekly seasonality. Customer and merchant draws are uniform with replacement.

| Field | Meaning |
|---|---|
| id, ts | Chronological integer key and timezone-naive UTC event time |
| customer, merchant | Integer references to entity tables |
| segment | Illustrative merchant category assigned by ID modulo four |
| device | Usual customer device or unique alternative |
| region | Integer 0–4, usually the customer's home region |
| amount | USD, customer-specific lognormal ticket with web uplift, clipped to $1–5,000 |
| method, channel | Card, Wallet or Transfer via Web or App |
| fraud | Bernoulli simulation outcome, available retrospectively |
| risk | Selected supervised score for holdout events |
| anomaly | Negative Isolation Forest score_samples, larger means more unusual |
| reason | Strongest positive single-feature shift in the saved report |
| prior, mean, ratio | Earlier customer count, mean ticket and current ticket divided by previous mean |
| velocity | Earlier payments in the preceding 24 hours including the left endpoint |
| merchant_volume | Previous payment count at merchant |
| new_device, new_region | First occurrence for customer, including first-ever payment |
| hour, weekday, web, card | UTC hour, Monday-zero weekday and binary indicators |

The simulator adds probabilities to a 0.4% background for changed devices away from home, large web purchases, overnight device changes, selected merchants and remote web activity. Hidden home region and change flags are absent from model inputs. Category and ID patterns can be simulation artifacts.
