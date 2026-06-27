import os
from datetime import datetime
import pymongo
import motor.motor_asyncio
from bson import ObjectId

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/sentiment_db")
DB_NAME = MONGO_URI.split("/")[-1]

# Sync client for Worker
sync_client = pymongo.MongoClient(MONGO_URI)
sync_db = sync_client[DB_NAME]
sync_collection = sync_db["sentiment_results"]

# Async client for FastAPI
async_client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URI)
async_db = async_client[DB_NAME]
async_collection = async_db["sentiment_results"]

def save_result_sync(job_id: str, text: str, sentiment: str, score: float):
    doc = {
        "job_id": job_id,
        "text": text,
        "sentiment": sentiment,
        "score": score,
        "timestamp": datetime.utcnow()
    }
    sync_collection.insert_one(doc)

async def get_result_async(job_id: str):
    doc = await async_collection.find_one({"job_id": job_id})
    if doc:
        # Convert ObjectId to string and timestamp to ISO format for JSON serialization
        doc["_id"] = str(doc["_id"])
        # ensure timestamp is a string
        if isinstance(doc["timestamp"], datetime):
            doc["timestamp"] = doc["timestamp"].isoformat() + "Z"
    return doc
