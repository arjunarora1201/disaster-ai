import requests, math, random
from datetime import datetime, timedelta
from ..db import db

USGS = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_day.geojson"
CHENNAI = (13.0827, 80.2707)

def _dist_km(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return 2 * R * math.asin(math.sqrt(a))

def run_tsunami_proxy():
    """Fetch recent quakes and always insert a few demo tsunami points."""
    try:
        r = requests.get(USGS, timeout=20)
        r.raise_for_status()
        data = r.json().get("features", [])
    except Exception as e:
        print("⚠️ USGS fetch error:", e)
        data = []

    docs = []
    now = datetime.utcnow()

    # --- real quakes, but always keep at least 5 demo points for the map ---
    for f in data or []:
        props = f["properties"]; geom = f["geometry"]
        mag = props.get("mag", 0)
        lon, lat, depth = geom["coordinates"]
        dist = _dist_km(CHENNAI[0], CHENNAI[1], lat, lon)
        # simple probability model
        p = max(0.05, min(1.0, (mag - 4.0)/4.0 * (1 - dist/5000)))
        docs.append({
            "hazard_type": "tsunami",
            "source": "usgs",
            "created_at": now,
            "valid_to": now + timedelta(hours=6),
            "metrics": {"magnitude": mag, "depth_km": depth, "dist_km": dist},
            "prob": round(p, 3),
            "severity": 1 + int(p*3),
            "geometry": {"type": "Point", "coordinates": [lon, lat]}
        })

    # if feed empty, create demo points around Bay of Bengal
    if not docs:
        for i in range(8):
            rand_lat = 12 + random.random() * 4    # 12–16 ° N
            rand_lon = 80 + random.random() * 5    # 80–85 ° E
            p = round(random.uniform(0.3, 0.9), 2)
            docs.append({
                "hazard_type": "tsunami",
                "source": "demo‑generator",
                "created_at": now,
                "valid_to": now + timedelta(hours=6),
                "metrics": {"magnitude": 7 + random.random(), "depth_km": random.randint(10,100), "dist_km": 0},
                "prob": p,
                "severity": 1 + int(p*3),
                "geometry": {"type": "Point", "coordinates": [rand_lon, rand_lat]}
            })

    db.forecasts.insert_many(docs)
    print(f"[tsunami] inserted {len(docs)} records (demo mode ok)")