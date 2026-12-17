import numpy as np
import pandas as pd

from .config import SEED


def generate(n=100000, seed=SEED):
    r = np.random.default_rng(seed)
    c = r.integers(0, max(10, n // 15), n)
    m = r.integers(0, max(5, n // 120), n)
    # Distinct seconds give an unambiguous decision order.
    t = pd.to_datetime("2025-01-01") + pd.to_timedelta(
        np.sort(r.choice(86400 * 120, n, replace=False)), unit="s"
    )
    remote = r.random(n) < 0.14
    changed = r.random(n) < 0.16
    web = r.random(n) < 0.45
    scale = r.normal(3.6, 0.6, c.max() + 1)
    amount = np.round(
        np.clip(np.exp(scale[c] + r.normal(0, 0.95, n) + 0.35 * web), 1, 5000), 2
    )
    region = (c + remote * r.integers(1, 5, n)) % 5
    device = c + changed * (n + np.arange(n))
    # Overlapping account takeover and high-ticket patterns plus background risk.
    risk = (
        0.004
        + 0.19 * (changed & remote)
        + 0.095 * (web & (amount > 160))
        + 0.045 * ((t.hour < 5) & changed)
        + 0.035 * (m % 12 == 0)
        + 0.06 * (remote & web)
    )
    return pd.DataFrame(
        {
            "id": np.arange(n),
            "ts": t,
            "customer": c,
            "merchant": m,
            "device": device,
            "region": region,
            "channel": np.where(web, "Web", "App"),
            "method": r.choice(["Card", "Wallet", "Transfer"], n, p=[0.6, 0.3, 0.1]),
            "amount": amount,
            "fraud": r.binomial(1, risk),
        }
    )
