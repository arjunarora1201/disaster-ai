import joblib
import numpy as np
import os
from glob import glob

def _latest_model_path() -> str:
    """
    Return the newest flood‑risk model file from the /models directory.
    Falls back to the default flood_risk_xgb.pkl if no versions are found.
    """
    paths = sorted(glob("models/flood_risk_xgb*.pkl"), reverse=True)
    return paths[0] if paths else os.path.join("models", "flood_risk_xgb.pkl")

# Locate and load the latest model
MODEL_PATH = _latest_model_path()
print(f"[model] Using {MODEL_PATH}")
model = joblib.load(MODEL_PATH)

def predict_flood_prob(sum6: float, sum24: float) -> float:
    """Return flood probability from rainfall values."""
    features = np.array([[sum6, sum24]])
    prob = float(model.predict_proba(features)[0, 1])
    return prob