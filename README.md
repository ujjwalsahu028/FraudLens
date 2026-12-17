# FraudLens — Financial Transaction Fraud Detection & Risk Decision Intelligence

**FraudLens | Transaction Fraud Detection, Explainable Machine Learning & Risk-Based Investigation**

A payments team can investigate only 200 cases in a batch of 20,000. Which payments should it examine, how much exposure remains, and how costly are false alarms?

FraudLens demonstrates a retrospective review desk with reproducible synthetic data. The top 200 contain **50 of 467** labeled frauds. That leaves 417 outside the queue. The model concentrates risk but has limited coverage.

## Run locally

From this folder with Python 3.12, create an environment and activate it. On Windows PowerShell use the following commands.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r dev.txt
python -m scripts.train_models
python -m scripts.validate_project
python -m streamlit run app.py
```

On Linux or macOS use `python3.12 -m venv .venv` and `source .venv/bin/activate` for the first two commands. Training regenerates SQLite and the model bundle. Validation runs pip check, compilation, Ruff, pytest including notebook execution, a loopback health check and Streamlit AppTest navigation. Standalone pytest initializes missing artifacts through the application loader. The app requires only requirements.txt. A clean checkout builds missing data and models once at startup and caches the results. Use Python 3.12 and app.py for Streamlit Community Cloud. Generated databases and models stay out of Git.

## From event to investigation

- **Source** — NumPy seed 42, 100,000 synthetic payments over 120 days, 2,410 labeled frauds (2.41%). Bernoulli outcomes combine device changes, channel, geography, amount, time and merchant risk with background noise. No external records.
- **Storage** — SQLite customer and merchant dimensions, indexed events and one-to-one test scores. Ten parameterized reports cover rolling trends, merchant exposure, customer behavior, trailing velocity, queue rank, hours, regions, payment mix, device reuse and score deciles.
- **Features** — Prior-only customer and merchant history, novelty, amounts, channel and time. Earlier observed activity carries across chronological boundaries. No label-derived predictors.
- **Experiment** — 55% fit, 10% calibration, 15% validation, 20% holdout. Compare raw validation average precision (AP), breaking ties by precision at 200. Natural class frequencies preserve the simulated prior. Tune tree complexity on validation.
- **Desk** — Sort by risk, apply a review floor, escalate the highest scores and report overflow. Compare Isolation Forest and inspect training-median perturbations for explanations.

## Measured results

| Validation candidate | AP | ROC AUC | Brier | Precision at 200 |
|---|---:|---:|---:|---:|
| Prior | .02420 | .50000 | .02361 | .025 |
| Logistic regression | .09383 | .76363 | .02313 | .170 |
| Random Forest | .14421 | .79022 | .02209 | .295 |
| Histogram boosting, 7 leaves | .14579 | .80016 | .02188 | .260 |
| Histogram boosting, 15 leaves | .12666 | .79287 | .02220 | .205 |

The seven-leaf model led on AP across operating points. Random Forest had higher yield at exactly 200 slots. A desk with permanently fixed staffing should revisit the selection criterion on fresh validation periods. The sigmoid increased validation Brier from .02188024 to .02188483, so the raw probabilities were retained.

Holdout AP was **.13438** against prevalence .02335, ROC AUC .79880 and Brier .02122. Isolation Forest AP was .06014. See the [model card](docs/model_card.md) for classification errors and limits.

## Policy replay

The [validation cost comparison](docs/business_case.md) shows why the AP winner is conditional on the goal. Random Forest captured the most frauds at 200 slots and logistic regression minimized simulated cost. At the dashboard defaults the holdout splits into 19,452 allows, 123 reviews, 77 escalations and 348 overflow cases.

All validation floors from 0% through 15% in the grid selected the same 200 cases. The highest tied floor, 15%, admits 548 holdout payments. The dashboard defaults to 25% for escalation, a routing choice with identical unit costs for both actions. The financial replay assumes full ticket loss, 70% recovery on worked fraud, $4 per reviewed payment and $8 extra per legitimate review.

| Slots | Labeled frauds worked | Residual USD | Total modeled USD |
|---:|---:|---:|---:|
| 0 | 0 | 84,481.27 | 84,481.27 |
| 100 | 24 | 81,287.87 | 82,295.87 |
| 200 | 50 | 79,557.72 | 81,557.72 |
| 500 | 102 | 67,443.09 | 72,627.09 |

At 200 slots, $800 review expense and $1,200 friction leave a modeled difference of $2,923.55 versus no review. This is a simulation. Recovery, capacity and customer effects require controlled measurement.

## Explore

The 12 dashboard views cover executive exposure, filtered transactions, fraud patterns, performance, scores, anomalies, explanations, queue export, threshold sensitivity, financial impact, SQL and limitations. Sidebar policy settings affect operational views. Model performance remains frozen.

1. [Explore training history](notebooks/01_fraud_exploratory_analysis.ipynb) — quality, amount distributions and cohorts.
2. [Repeat model experiments](notebooks/02_fraud_model_experiments.ipynb) — split boundaries, precision-recall curves, calibration and holdout.
3. [Stress-test policy economics](notebooks/03_risk_decision_analysis.ipynb) — staffing, threshold and recovery assumptions.

Read the [architecture](docs/architecture.md), [field definitions](docs/data_dictionary.md), [methodology](docs/methodology.md), [business case](docs/business_case.md) and [35 interview questions](docs/interview_guide.md).

## Limits and next experiments

This portfolio prototype has no banking certification or evidence of real fraud prevention. Uniform arrival times, immediate outcomes and programmed relationships omit drift, delayed disputes and adversarial adaptation. Validate on licensed independent data, backtest multiple time windows, compare expected-dollar ranking, and audit segment errors before considering a monitored pilot.
