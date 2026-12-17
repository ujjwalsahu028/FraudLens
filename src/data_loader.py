import joblib

from .config import DB, MODEL
from .training import prepare


def load():
    return joblib.load(MODEL) if MODEL.exists() and DB.exists() else prepare()
