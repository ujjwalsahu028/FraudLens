import pandas as pd


def features(d):
    g = d.groupby("customer")
    count = g.cumcount()
    mean = (g.amount.cumsum() - d.amount) / count.replace(0, float("nan"))
    velocity = (
        d.set_index("ts")
        .groupby("customer")
        .amount.rolling("24h", closed="left")
        .count()
        .droplevel(0)
        .reindex(d.ts)
        .fillna(0)
    )
    return pd.DataFrame(
        {
            "amount": d.amount,
            "hour": d.ts.dt.hour,
            "weekday": d.ts.dt.weekday,
            "prior": count,
            "mean": mean,
            "ratio": d.amount / mean,
            "velocity": velocity.to_numpy(),
            "merchant_volume": d.groupby("merchant").cumcount(),
            "new_device": (~d.duplicated(["customer", "device"])).astype(int),
            "new_region": (~d.duplicated(["customer", "region"])).astype(int),
            "web": d.channel.eq("Web").astype(int),
            "card": d.method.eq("Card").astype(int),
        }
    )


def split(d):
    return tuple(
        d.iloc[len(d) * a // 100 : len(d) * b // 100]
        for a, b in [(0, 55), (55, 65), (65, 80), (80, 100)]
    )
