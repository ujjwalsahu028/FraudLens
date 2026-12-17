import numpy as np


def decide(d, low, high, capacity):
    if not 0 <= low <= high <= 1 or capacity < 0:
        raise ValueError("Invalid policy")
    out = d.sort_values(["risk", "id"], ascending=[False, True]).copy()
    eligible = out.risk >= low
    out["action"] = np.select(
        [~eligible, np.arange(len(out)) >= capacity, out.risk >= high],
        ["Allow", "Overflow", "Escalate"],
        default="Review",
    )
    return out
