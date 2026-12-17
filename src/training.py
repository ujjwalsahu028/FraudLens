import sqlite3
from contextlib import closing

import joblib
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from .anomaly_detection import detector
from .calibration import apply, calibrate
from .config import DB, MODEL, SEED
from .cost_analysis import scenario
from .data_generation import generate
from .data_validation import validate
from .database import build
from .evaluation import evaluate, reliability
from .explainability import explain, reasons
from .feature_engineering import features, split


def train(d):
    validate(d)
    x = features(d)
    a, b, v, t = split(x)
    ya, yb, yv, yt = split(d.fraud)
    candidates = {
        "Prior": DummyClassifier(),
        "Logistic": make_pipeline(
            SimpleImputer(strategy="median"),
            StandardScaler(),
            LogisticRegression(max_iter=500),
        ),
        "Forest": make_pipeline(
            SimpleImputer(strategy="median"),
            RandomForestClassifier(
                n_estimators=70, min_samples_leaf=35, max_depth=12, random_state=SEED
            ),
        ),
    }
    for leaves in (7, 15):
        candidates[f"Boost {leaves}"] = HistGradientBoostingClassifier(
            max_leaf_nodes=leaves,
            learning_rate=0.07,
            max_iter=100,
            min_samples_leaf=60,
            early_stopping=False,
            random_state=SEED,
        )
    metrics = {}
    curves = {}
    for name, m in candidates.items():
        p = m.fit(a, ya).predict_proba(v)[:, 1]
        metrics[name] = evaluate(yv, p)
        curves[name] = p
    comparison = pd.DataFrame(metrics).T
    winner = comparison.sort_values(["AP", "precision_K"], ascending=False).index[0]
    model = candidates[winner]
    raw = curves[winner]
    cal = calibrate(yb, model.predict_proba(b)[:, 1])
    adjusted = apply(cal, raw)
    trial = evaluate(yv, adjusted)
    if trial["Brier"] >= metrics[winner]["Brier"] or cal.coef_[0, 0] <= 0:
        cal = None
    val = d.loc[v.index].assign(risk=apply(cal, raw))
    policies = pd.DataFrame(
        [
            scenario(val, floor, 0.15, 200)
            for floor in [0, 0.025, 0.05, 0.075, 0.10, 0.15]
        ]
    )
    low = float(policies.loc[policies.total == policies.total.min(), "low"].max())
    iso = detector(a)
    # All choices frozen before scoring test.
    score = apply(cal, model.predict_proba(t)[:, 1])
    anomaly = -iso.score_samples(t)
    effects, importance = explain(model, cal, t, a.median())
    test = d.loc[t.index].assign(risk=score, anomaly=anomaly, reason=reasons(effects))
    return {
        "model": model,
        "cal": cal,
        "winner": winner,
        "comparison": comparison,
        "trial": trial,
        "curves": curves,
        "validation": val,
        "policies": policies,
        "low": low,
        "test": test,
        "metrics": evaluate(yt, score, threshold=low),
        "reliability": reliability(yt, score),
        "effects": effects,
        "importance": importance,
        "anomaly_metrics": evaluate(yt, pd.Series(anomaly).rank(pct=True).to_numpy())[
            "AP"
        ],
    }


def prepare():
    d = generate()
    build(d)
    with threadpool_limits(limits=2):
        r = train(d)
    with closing(sqlite3.connect(DB)) as con:
        r["test"][["id", "risk", "anomaly"]].to_sql(
            "scores", con, index=False, if_exists="append"
        )
    MODEL.parent.mkdir(exist_ok=True)
    joblib.dump(r, MODEL, compress=3)
    return r
