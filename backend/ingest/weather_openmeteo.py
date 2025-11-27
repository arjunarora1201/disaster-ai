import requests, time
from datetime import datetime, timedelta, timezone
from ..db import db

# Rough bounding box around Chennai
BBOX = dict(lat_min=12.6, lat_max=13.3, lon_min=79.8, lon_max=80.4)
STEP = 0.1   # about 11 km grid
URL = "https://api.open-meteo.com/v1/forecast"

def _points():
    pts = []
    lat = BBOX["lat_min"]
    while lat <= BBOX["lat_max"]:
        lon = BBOX["lon_min"]
        while lon <= BBOX["lon_max"]:
            pts.append((round(lat,3), round(lon,3)))
            lon += STEP
        lat += STEP
    return pts

def _flood_prob(sum6, sum24):
    p6 = min(1.0, sum6 / 30.0)      # heavy 6‑hour rain
    p24 = min(1.0, sum24 / 70.0)    # broad 24‑hour rain
    return 0.7*p6 + 0.3*p24

def _sev(prob):
    if prob >= 0.8: return 4
    if prob >= 0.6: return 3
    if prob >= 0.4: return 2
    if prob >= 0.2: return 1
    return 0

def fetch_point(lat, lon):
    r = requests.get(URL, params={
        "latitude": lat, "longitude": lon,
        "hourly": "precipitation",
        "forecast_days": 2, "timezone": "UTC"
    }, timeout=15)
    r.raise_for_status()
    data = r.json()
    now = datetime.utcnow().replace(tzinfo=timezone.utc)
    hours = data["hourly"]["time"]
    precip = data["hourly"]["precipitation"]
    sum6 = sum(p for t,p in zip(hours,precip)
               if 0 <= (datetime.fromisoformat(t.replace("Z","")).replace(tzinfo=timezone.utc)
                        - now).total_seconds() <= 6*3600)
    sum24 = sum(p for t,p in zip(hours,precip)
                if 0 <= (datetime.fromisoformat(t.replace("Z","")).replace(tzinfo=timezone.utc)
                         - now).total_seconds() <= 24*3600)
    prob = _flood_prob(sum6, sum24)
    sev = _sev(prob)
    return {
        "hazard_type": "flood",
        "source": "open-meteo",
        "created_at": now, "valid_to": now + timedelta(hours=6),
        "metrics": {"sum6_mm": sum6, "sum24_mm": sum24},
        "prob": prob, "severity": sev,
        "geometry": {"type":"Point","coordinates":[lon, lat]}
    }

def run_flood_forecast():
    from ..model_serving import predict_flood_prob  # import your AI model

    pts = _points()
    docs = []
    for lat, lon in pts:
        try:
            doc = fetch_point(lat, lon)
            # Replace heuristic prob/severity with AI prediction
            ai_prob = predict_flood_prob(doc["metrics"]["sum6_mm"], doc["metrics"]["sum24_mm"])
            doc["prob"] = ai_prob
            # Scale severity roughly based on AI output
            if ai_prob >= 0.8:
                doc["severity"] = 4
            elif ai_prob >= 0.6:
                doc["severity"] = 3
            elif ai_prob >= 0.4:
                doc["severity"] = 2
            elif ai_prob >= 0.2:
                doc["severity"] = 1
            else:
                doc["severity"] = 0
            docs.append(doc)
        except Exception as e:
            print("Open‑Meteo error:", lat, lon, e)

    if docs:
        db.forecasts.insert_many(docs)
        print(f"[AI-flood] inserted {len(docs)} records with AI probabilities")