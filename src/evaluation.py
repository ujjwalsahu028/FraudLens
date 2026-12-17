import numpy as np
from sklearn import metrics as mt
from sklearn.calibration import calibration_curve

from .config import K


def evaluate(y, p, k=K, threshold=0.05):
    y = np.asarray(y)
    pred = p >= threshold
    tn, fp, fn, tp = mt.confusion_matrix(y, pred, labels=[0, 1]).ravel()
    hits = y[np.argsort(-p, kind="stable")[:k]]
    return {
        "prevalence": y.mean(),
        "AP": mt.average_precision_score(y, p),
        "ROC": mt.roc_auc_score(y, p),
        "Brier": mt.brier_score_loss(y, p),
        "precision": tp / max(tp + fp, 1),
        "recall": tp / (tp + fn),
        "F1": mt.f1_score(y, pred, zero_division=0),
        "FPR": fp / (fp + tn),
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "TP": tp,
        "precision_K": hits.mean(),
        "recall_K": hits.sum() / y.sum(),
    }


def reliability(y, p):
    observed, score = calibration_curve(y, p, n_bins=10, strategy="quantile")
    return {"score": score, "observed": observed}
