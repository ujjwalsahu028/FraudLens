from .risk_engine import decide


def scenario(d, low, high, capacity, loss=1, review=4, friction=8, effect=0.7):
    q = decide(d, low, high, capacity)
    active = q.action.isin(["Review", "Escalate"])
    exposure = q.amount * q.fraud * loss
    residual = exposure.sum() - effect * exposure[active].sum()
    ops = review * active.sum()
    fp = friction * (active & q.fraud.eq(0)).sum()
    return {
        "low": low,
        "capacity": capacity,
        "worked": active.sum(),
        "overflow": q.action.eq("Overflow").sum(),
        "hits": q.fraud[active].sum(),
        "residual": residual,
        "operations": ops,
        "friction": fp,
        "total": residual + ops + fp,
    }
