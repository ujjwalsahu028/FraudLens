from sklearn.ensemble import IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline

from .config import SEED


def detector(x):
    return make_pipeline(
        SimpleImputer(strategy="median"),
        IsolationForest(n_estimators=60, random_state=SEED),
    ).fit(x)
