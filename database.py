# This module handles the connection to the MongoDB database.
from pymongo import MongoClient
from .config import MONGO_URI, DB_NAME

try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    # The ismaster command is cheap and does not require auth.
    client.admin.command('ismaster')
    db = client[DB_NAME]
    print("Successfully connected to MongoDB.")
except Exception as e:
    print(f"Error connecting to MongoDB: {e}")
    # If the connection fails, set db to None so the app can handle it gracefully.
    db = None

def get_database():
    """Returns the database instance."""
    return db