import numpy as np
from sklearn.linear_model import LogisticRegression


def logits(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))[:, None]


def calibrate(y, p):
    return LogisticRegression(C=10).fit(logits(p), y)


def apply(cal, p):
    return cal.predict_proba(logits(p))[:, 1] if cal is not None else p
