from src.cost_analysis import scenario
from src.training import prepare

r = prepare()
print(
    r["comparison"].round(5).to_string(),
    r["winner"],
    r["cal"],
    r["trial"]["Brier"],
    r["policies"],
    r["metrics"],
    r["anomaly_metrics"],
)
for k in [0, 100, 200, 500]:
    print(scenario(r["test"], r["low"], 0.15, k))
