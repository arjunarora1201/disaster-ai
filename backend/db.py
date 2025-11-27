# import os
# from pymongo import MongoClient
# from pymongo.errors import ServerSelectionTimeoutError

# MONGODB_URI = os.getenv("MONGODB_URI")

# client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=10000, tls=True)
# db = client["disaster_ai"]

# def init_indexes():
#     db.forecasts.create_index([("hazard_type", 1), ("created_at", -1)])
#     db.forecasts.create_index([("geometry", "2dsphere")])
#     db.alert_rules.create_index([("hazard_type", 1)])
#     db.alert_rules.create_index([("created_at", -1)])
#     db.alerts.create_index([("created_at", -1)])

# def check_db():
#     try:
#         client.admin.command("ping")
#         print("✅ Connected to MongoDB (Atlas)")
#         return True
#     except ServerSelectionTimeoutError as e:
#         print("❌ MongoDB connection error:", e)
#         return False

import os
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")

client = MongoClient(
    MONGODB_URI,
    serverSelectionTimeoutMS=10000           # note: no TLS/SSL flags!
)

db = client["disaster_ai"]

def init_indexes():
    db.forecasts.create_index([("hazard_type", 1), ("created_at", -1)])
    db.forecasts.create_index([("geometry", "2dsphere")])
    db.alert_rules.create_index([("hazard_type", 1)])
    db.alert_rules.create_index([("created_at", -1)])
    db.alerts.create_index([("created_at", -1)])

def check_db():
    try:
        client.admin.command("ping")
        print("✅ Connected to local MongoDB")
        return True
    except ServerSelectionTimeoutError as e:
        print("❌ MongoDB connection error:", e)
        return False