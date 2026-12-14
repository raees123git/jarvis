import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

MONGODB_URI = os.environ["MONGODB_URI"]
MONGODB_DATABASE = os.environ["MONGODB_DATABASE"]

client = MongoClient(
    MONGODB_URI,
    serverSelectionTimeoutMS=5000,
    tz_aware=True
)

db = client[MONGODB_DATABASE]

conversations_collection = db["conversations"]
messages_collection = db["messages"]
user_collection = db["users"]


def check_connection():
    client.admin.command("ping")
    print("MongoDB connected successfully!")