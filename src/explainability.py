import numpy as np
import pandas as pd

from .calibration import apply


def explain(model, cal, x, reference):
    # Replace one feature across all cases per prediction batch.
    base = apply(cal, model.predict_proba(x)[:, 1])
    delta = {}
    for col in x:
        changed = x.assign(**{col: reference[col]})
        delta[col] = base - apply(cal, model.predict_proba(changed)[:, 1])
    effects = pd.DataFrame(delta, index=x.index)
    return effects, effects.abs().mean().sort_values(ascending=False)


def reasons(effects):
    return np.where(
        effects.max(axis=1) > 0, effects.idxmax(axis=1), "No positive shift"
    )
