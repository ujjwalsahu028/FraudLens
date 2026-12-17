def validate(d):
    if (
        d.empty
        or d.isna().any().any()
        or not d.id.is_unique
        or not d.ts.is_unique
        or not d.ts.is_monotonic_increasing
        or d.ts.dtype.kind != "M"
    ):
        raise ValueError("Missing, duplicate or unordered events")
    if not (
        d.amount.between(0.01, 5000).all()
        and d.fraud.isin([0, 1]).all()
        and d.region.between(0, 4).all()
        and d.channel.isin(["Web", "App"]).all()
        and d.method.isin(["Card", "Wallet", "Transfer"]).all()
        and (d[["customer", "merchant", "device"]] >= 0).all().all()
    ):
        raise ValueError("Invalid transaction domain")
