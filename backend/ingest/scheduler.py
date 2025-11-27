from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
from .weather_openmeteo import run_flood_forecast
from .earthquakes_usgs import run_tsunami_proxy
from ..db import db
from ..alerting.telegram import send_telegram
from .earthquakes_usgs import run_tsunami_proxy

scheduler = BackgroundScheduler()

def _alert_summary():
    """basic info to verify job ran"""
    n = db.forecasts.count_documents({"created_at":
         {"$gte": datetime.utcnow()}})
    print("[scheduler]", datetime.utcnow(), "total docs:", n)

def check_and_alert():
    """Send Telegram alerts for high-risk forecasts."""
    alerts = list(db.forecasts.find({"prob": {"$gte": 0.7}}).sort("created_at", -1).limit(5))
    # alerts = list(db.forecasts.find({"prob": {"$gte": 0.0005}}).sort("created_at", -1).limit(5))
    if alerts:
        msg_lines = ["⚠️ High Flood Risk Detected:"]
        for a in alerts:
            lon, lat = a["geometry"]["coordinates"]
            prob = a["prob"]
            msg_lines.append(f"• Prob={prob:.2f} @ [{lat:.2f},{lon:.2f}]")
        send_telegram("\n".join(msg_lines))
        print("[alert] sent Telegram notification.")

def start_scheduler():
    scheduler.add_job(run_flood_forecast, "interval", minutes=60, next_run_time=None)
    scheduler.add_job(run_tsunami_proxy, "interval", minutes=30, next_run_time=None)
    scheduler.add_job(_alert_summary, "interval", minutes=15, next_run_time=None)
    scheduler.add_job(check_and_alert, "interval", minutes=15, next_run_time=None)
    # Run once immediately
    run_flood_forecast()
    run_tsunami_proxy()
    _alert_summary()
    run_tsunami_proxy()
    scheduler.start()
    print("[scheduler started]")