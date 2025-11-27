from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime
from typing import Literal
from .db import db, init_indexes, check_db
from .ingest.scheduler import start_scheduler
from fastapi import Query

# create FastAPI app
app = FastAPI(title="DisasterAI MVP")

# auto‑create indexes and check DB on startup
@app.on_event("startup")
def startup():
    init_indexes()
    if check_db():
        print("✅ Connected to MongoDB")
        start_scheduler()
    else:
        print("⚠️ Could not connect to MongoDB")


# --- Example data models ---
class AlertRuleIn(BaseModel):
    name: str
    hazard_type: Literal["Flood", "tsunami"]
    center_lat: float
    center_lon: float
    radius_km: float = 25.0
    threshold_prob: float = 0.6
    min_severity: int = 2


@app.get("/health")
def health():
    return {"ok": True, "time": datetime.utcnow().isoformat()}


@app.post("/admin/alert-rules")
def create_alert_rule(rule: AlertRuleIn):
    """Save a simple rule in MongoDB."""
    doc = rule.dict() | {"created_at": datetime.utcnow()}
    res = db.alert_rules.insert_one(doc)
    return {"id": str(res.inserted_id), "ok": True}


@app.get("/rules")
def list_rules():
    """Return all alert‑rules now stored."""
    data = list(db.alert_rules.find({}))
    for d in data:
        d["_id"] = str(d["_id"])
    return {"count": len(data), "items": data}

@app.get("/forecasts/latest")
def latest(hazard: str = Query("flood"), limit: int = 200):
    items = list(db.forecasts.find({"hazard_type": hazard})
                 .sort("created_at", -1)
                 .limit(limit))
    for d in items:
        d["_id"] = str(d["_id"])
    return {"count": len(items), "items": items}

@app.get("/predict/flood")
def predict(sum6: float, sum24: float):
    """
    AI-based flood probability endpoint.
    Example: /predict/flood?sum6=20&sum24=60
    """
    from .model_serving import predict_flood_prob
    prob = predict_flood_prob(sum6, sum24)
    return {"probability": round(prob, 3)}
