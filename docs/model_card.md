# Model card · FraudLens

**Purpose.** Rank a synthetic payment batch for human investigation. Exclude automated blocking, credit eligibility, compliance decisions and claims of real fraud prevention.

**Estimator.** HistGradientBoostingClassifier, seven maximum leaves, learning rate .07, 100 iterations, minimum 60 samples per leaf. Fit on 55,000 events with seed 42. Validation AP .14579 beat the forest by .00158. The forest placed 59 positives in the top 200 versus 52 for boosting. No statistical significance is claimed. Sigmoid calibration slightly worsened validation Brier and was discarded.

**Holdout.** 20,000 events, 467 positives. AP .13438, ROC AUC .79880, Brier .02122. At the inclusive 15% floor before capacity, precision .19343, recall .22698, F1 .20887 and false-positive rate .02263.

| Outcome | Below floor | Eligible |
|---|---:|---:|
| Legitimate | 19,091 | 442 |
| Fraud | 361 | 106 |

At 200 slots precision is 25% and recall 10.71%. Another 348 eligible events remain outside capacity. Scores are raw probability estimates and may be unreliable for individual payments. See the dashboard for decile reliability.

**Risks.** Synthetic patterns may not transfer. Novel devices can flag legitimate newcomers. Regional novelty may proxy for travel. No protected-group fairness evaluation is possible. Feature shifts are descriptive and the anomaly detector measures isolation only. Monitor mature-label AP, queue precision, calibration and friction by cohort, with human appeal and review controls. Retraining requires fresh out-of-time evaluation.
