from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data/events.db"
MODEL = ROOT / "models/result.joblib"
SEED = 42
K = 200
