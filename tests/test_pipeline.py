import itertools

import joblib
import numpy as np
import pandas as pd
import pytest
from threadpoolctl import threadpool_limits

from src.calibration import apply, calibrate
from src.config import MODEL
from src.cost_analysis import scenario
from src.data_generation import generate
from src.data_validation import validate
from src.database import queries, query
from src.evaluation import evaluate
from src.feature_engineering import features, split
from src.risk_engine import decide


def test_generation():
    d = generate(500)
    pd.testing.assert_frame_equal(d, generate(500))
    validate(d)
    for bad in [d.iloc[::-1], d.assign(id=1), d.assign(amount=-1), d.assign(fraud=2)]:
        with pytest.raises(ValueError):
            validate(bad)


def test_history():
    d = generate(500)
    x = features(d)
    pd.testing.assert_frame_equal(features(d.iloc[:300].assign(fraud=0)), x.iloc[:300])
    assert x.iloc[0].prior == 0 and pd.isna(x.iloc[0]["mean"])
    parts = split(d)
    assert all(floor.ts.max() < r.ts.min() for floor, r in itertools.pairwise(parts))


def test_sql(report):
    assert len(queries) == 10
    for name in queries:
        assert len(query(name)) > 0
    d = generate()
    np.testing.assert_equal(
        query("transaction_velocity", len(d)).prior_day.values,
        features(d).velocity.values,
    )
    assert query("hourly").volume.sum() == len(d)


def test_metrics():
    p = np.array([0.1, 0.6, 0.3, 0.9])
    y = [0, 1, 1, 0]
    m = evaluate(y, p, 2, 0.5)
    assert m["precision_K"] == m["recall_K"] == m["FPR"] == 0.5
    assert m["AP"] == pytest.approx((0.5 + 2 / 3) / 2)
    assert m["Brier"] == pytest.approx((0.01 + 0.16 + 0.49 + 0.81) / 4)
    assert all(0 < z < 1 for z in apply(calibrate(y, p), p))


def test_policy():
    d = pd.DataFrame(
        {
            "id": range(4),
            "risk": [0, 0.1, 0.2, 0.3],
            "amount": [100] * 4,
            "fraud": [1, 0, 1, 0],
        }
    )
    assert decide(d, 0.1, 0.3, 2).action.tolist() == [
        "Escalate",
        "Review",
        "Overflow",
        "Allow",
    ]
    assert scenario(d, 0.1, 0.3, 2)["total"] == pytest.approx(146)
    assert scenario(d, 0, 0.3, 0)["total"] == 200
    with pytest.raises(ValueError):
        decide(d, 0.4, 0.3, 1)


def test_serialized(report):
    r = joblib.load(MODEL)
    assert r["winner"] == report["winner"]
    with threadpool_limits(2):
        raw = r["model"].predict_proba(split(features(generate()))[-1])[:, 1]
    np.testing.assert_allclose(apply(r["cal"], raw), r["test"].risk)
    assert r["winner"] == r["comparison"].AP.idxmax()
    assert r["validation"].ts.max() < r["test"].ts.min()
