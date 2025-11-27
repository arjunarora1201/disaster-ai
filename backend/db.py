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

# import os
# from pymongo import MongoClient
# from pymongo.errors import ServerSelectionTimeoutError

# MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")

# client = MongoClient(
#     MONGODB_URI,
#     serverSelectionTimeoutMS=10000           # note: no TLS/SSL flags!
# )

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
#         print("✅ Connected to local MongoDB")
#         return True
#     except ServerSelectionTimeoutError as e:
#         print("❌ MongoDB connection error:", e)
#         return False

import os
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError, ConnectionFailure
import logging

# Set up logging
logger = logging.getLogger(__name__)

# Get MongoDB URI from environment with local fallback
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/disaster_ai")

def create_mongo_client():
    """
    Create MongoDB client with appropriate configuration based on connection type
    """
    try:
        # Check if it's a MongoDB Atlas connection (mongodb+srv://)
        if "mongodb+srv" in MONGODB_URI:
            logger.info("Connecting to MongoDB Atlas...")
            client = MongoClient(
                MONGODB_URI,
                serverSelectionTimeoutMS=10000,
                tls=True,  # Enable TLS for Atlas
                tlsAllowInvalidCertificates=True,  # Bypass SSL cert validation for local dev
                retryWrites=True,
                w='majority'
            )
        else:
            # Local MongoDB connection
            logger.info("Connecting to local MongoDB...")
            client = MongoClient(
                MONGODB_URI,
                serverSelectionTimeoutMS=10000
            )
        
        return client
    
    except Exception as e:
        logger.error(f"Error creating MongoDB client: {e}")
        raise

# Create client
client = create_mongo_client()
db = client["disaster_ai"]

def init_indexes():
    """
    Initialize database indexes
    """
    try:
        db.forecasts.create_index([("hazard_type", 1), ("created_at", -1)])
        db.forecasts.create_index([("geometry", "2dsphere")])
        db.alert_rules.create_index([("hazard_type", 1)])
        db.alert_rules.create_index([("created_at", -1)])
        db.alerts.create_index([("created_at", -1)])
        logger.info("✅ Database indexes created successfully")
    except Exception as e:
        logger.error(f"❌ Error creating database indexes: {e}")
        # Don't raise the exception - allow app to continue without indexes

def check_db():
    """
    Check database connection
    """
    try:
        client.admin.command("ping")
        
        # Additional info for debugging
        if "mongodb+srv" in MONGODB_URI:
            logger.info("✅ Connected to MongoDB Atlas")
        else:
            logger.info("✅ Connected to local MongoDB")
            
        return True
        
    except (ServerSelectionTimeoutError, ConnectionFailure) as e:
        logger.error(f"❌ MongoDB connection error: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ Unexpected database error: {e}")
        return False

def get_database_info():
    """
    Get database information for debugging
    """
    try:
        if check_db():
            db_info = {
                "database": db.name,
                "collections": db.list_collection_names(),
                "connection_type": "Atlas" if "mongodb+srv" in MONGODB_URI else "Local"
            }
            logger.info(f"Database info: {db_info}")
            return db_info
        return None
    except Exception as e:
        logger.error(f"Error getting database info: {e}")
        return None

# Optional: Test connection on import (for debugging)
if __name__ == "__main__":
    print(f"Testing MongoDB connection to: {MONGODB_URI}")
    if check_db():
        print("✅ Database connection successful!")
        get_database_info()
    else:
        print("❌ Database connection failed!")