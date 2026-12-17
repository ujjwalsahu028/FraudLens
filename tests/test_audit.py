from itertools import pairwise

import numpy as np
import pandas as pd
import pytest

from src.cost_analysis import scenario
from src.data_generation import generate
from src.database import query
from src.feature_engineering import features, split
from src.risk_engine import decide
from src.training import train


def test_boundaries():
    d = generate()
    parts = split(d)
    assert [len(part) for part in parts] == [55000, 10000, 15000, 20000]
    pd.testing.assert_frame_equal(pd.concat(parts), d)
    x = features(d)
    for left, right in pairwise(parts):
        assert left.ts.max() < right.ts.min()
        row = right.iloc[0]
        past = d[d.ts < row.ts]
        history = past[past.customer == row.customer]
        actual = x.loc[row.name]
        assert actual.prior == len(history)
        assert actual.merchant_volume == past.merchant.eq(row.merchant).sum()
        assert actual.new_device == (row.device not in history.device.values)
        assert actual.new_region == (row.region not in history.region.values)
        np.testing.assert_allclose(actual["mean"], history.amount.mean())
    with pytest.raises(ValueError):
        train(d.iloc[::-1])


def test_replay(report):
    result = report
    val = result["validation"]
    for name, scores in result["curves"].items():
        top = val.assign(risk=scores).nlargest(200, "risk")
        metrics = result["comparison"].loc[name]
        assert metrics.precision_K == pytest.approx(top.fraud.mean())
        assert metrics.recall_K == pytest.approx(top.fraud.sum() / val.fraud.sum())

    d = result["test"]
    low = result["low"]
    ranked = d.sort_values("risk", ascending=False, kind="stable")
    assert ranked.id.tolist() == query("investigation_queue", len(d)).id.tolist()
    eligible = ranked[ranked.risk >= low]
    for capacity in (0, 100, 200, 500, len(d)):
        worked = eligible.head(capacity)
        actions = decide(d, low, 0.25, capacity).action
        assert (actions == "Allow").sum() == len(d) - len(eligible)
        assert (actions == "Overflow").sum() == len(eligible) - len(worked)
        assert (actions == "Escalate").sum() == (worked.risk >= 0.25).sum()
        assert (actions == "Review").sum() == (worked.risk < 0.25).sum()
        costs = scenario(d, low, 0.25, capacity)
        assert costs["hits"] == worked.fraud.sum()
        losses = d.loc[d.fraud == 1, "amount"]
        retained = losses.where(~losses.index.isin(worked.index), losses * 0.3)
        expected = retained.sum() + 4 * len(worked) + 8 * (worked.fraud == 0).sum()
        assert costs["total"] == pytest.approx(expected)
