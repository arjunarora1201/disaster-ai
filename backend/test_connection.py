from dotenv import load_dotenv
load_dotenv()

import os
from pymongo import MongoClient

uri = os.getenv("MONGODB_URI")
print("URI:", uri[:50] + "..." if uri else "None")

try:
    client = MongoClient(uri, serverSelectionTimeoutMS=8000)
    client.admin.command("ping")
    print("✅  MongoDB connection successful!")
except Exception as e:
    print("❌  MongoDB connection failed:", e)