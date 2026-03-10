import os
from motor.motor_asyncio import AsyncIOMotorClient
from mongomock_motor import AsyncMongoMockClient
from dotenv import load_dotenv

load_dotenv()

USE_MOCK = os.getenv("USE_MOCK_DB", "true").lower() == "true"
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "adaptive_engine")

if USE_MOCK:
    client = AsyncMongoMockClient()
else:
    client = AsyncIOMotorClient(MONGO_URI)

db = client[DB_NAME]

questions_collection = db.get_collection("questions")
sessions_collection = db.get_collection("user_sessions")
