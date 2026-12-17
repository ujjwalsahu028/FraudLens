# FraudLens interview guide

1. **What decision is supported?** Allocate scarce investigation slots to payments with high estimated fraud risk.
2. **Why simulate payments?** A seeded simulator gives reproducible history without exposing customers. Transfer to live traffic is unknown.
3. **Why rare positives?** They force evaluation of alert burden even when most decisions look correct.
4. **Why avoid accuracy?** Allowing everything scores near 98% while missing every fraud.
5. **What does AP measure?** Precision weighted by successive increases in recall along the ranking.
6. **What is the reference AP?** A constant score yields the evaluation period’s positive share.
7. **What does ROC AUC mean?** Probability a random positive outranks a negative, counting ties halfway.
8. **Why inspect precision at K?** It estimates analyst yield when exactly K top cases can be worked.
9. **Why also recall at K?** A productive small queue can leave most fraud outside it.
10. **How are ties handled?** Earlier IDs win, matching stable ordering of chronological inputs.
11. **Why separate periods?** Random splits can overstate performance under drift and obscure temporal dependencies.
12. **Can earlier test events enter history?** Yes, their transaction details are observable at later decisions. Outcomes are excluded.
13. **Why enforce unique timestamps?** A single ordering avoids ambiguous concurrent payments in the simulation.
14. **What is cold start?** No prior mean exists. Boosting learns missing routes and linear preprocessing uses training medians.
15. **Why avoid ID predictors?** They encourage memorizing entities and transfer poorly to new ones.
16. **Why logistic regression?** It provides a low-complexity benchmark for additive log odds.
17. **Why scale inputs?** Regularization then operates on comparable units.
18. **Why a forest?** Averaging decorrelated trees captures interactions while reducing individual tree variance.
19. **Why limit leaf depth or size?** Sparse positives lead to unstable small-leaf rates.
20. **How does boosting differ?** Each stage fits loss gradients left by previous stages.
21. **Why avoid oversampling?** It shifts the effective prior and complicates probability interpretation.
22. **What does Brier measure?** Mean squared error between probability and binary outcome, combining calibration and discrimination.
23. **Why can calibration preserve AP?** Strictly increasing transforms preserve ranking except for numerical ties.
24. **What can a reliability plot hide?** Averages within bins can conceal segment miscalibration.
25. **What does Isolation Forest measure?** Random splits tend to isolate unusual points in fewer steps.
26. **Can high anomaly scores trigger sanctions?** No. Legitimate behavior can be unusual.
27. **How are explanations computed?** Replace one input with its training median and compare predicted risk.
28. **Why avoid causal language?** Correlated inputs and impossible replacements can distort marginal sensitivities.
29. **What is the break-even condition?** Expected avoided loss must exceed review cost plus expected legitimate friction.
30. **Why might ranking by risk lose money?** A lower probability on a much larger ticket can imply higher expected loss.
31. **How would you monitor drift?** Compare feature distributions, score quantiles and delayed label performance by cohort.
32. **How would you handle delayed labels?** Use mature outcomes and a time gap before each fitting boundary.
33. **What is selective labeling?** Investigated cases may be more likely to acquire labels. Random audits can reduce evaluation bias.
34. **How would you measure real impact?** Run a controlled pilot with customer harm, workload and net recovery endpoints.
35. **How can velocity scale?** Maintain timestamp queues per customer and expire events older than the window before scoring.
