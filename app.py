from fastapi import FastAPI, HTTPException
from .database import get_database
from bson import json_util
import json

app = FastAPI(
    title="Operation CHRONOS",
    description="Real-time, multi-source intelligence aggregator and analysis engine.",
    version="0.1.0"
)

@app.on_event("startup")
async def startup_db_client():
    # This is to ensure the database connection is available when the app starts.
    # In a production environment, you might have more robust health checks.
    if get_database() is None:
        raise HTTPException(status_code=500, detail="Database connection failed")

@app.get("/intelligence", summary="Get the latest analyzed intelligence")
async def get_intelligence_feed():
    """
    Retrieves the latest analyzed articles from the MongoDB database.
    """
    db = get_database()
    if db is None:
        raise HTTPException(status_code=500, detail="Database is not connected")
        
    # Access the collection where results are stored.
    # This collection will be populated by the analysis Celery task.
    collection = db.analyzed_articles
    
    # Fetch the 10 most recent articles.
    # The `json_util` from bson is used to handle MongoDB's ObjectId.
    articles = list(collection.find().limit(10).sort("_id", -1))
    
    # Convert the list to a JSON string and then back to a list of dicts
    # to ensure proper serialization of MongoDB specific types like ObjectId.
    return json.loads(json_util.dumps(articles))

@app.get("/health", summary="Health check endpoint")
async def health_check():
    """
    Provides a simple health check for the service and its database connection.
    """
    db = get_database()
    if db is not None:
        return {"status": "ok", "database": "connected"}
    else:
        return {"status": "error", "database": "disconnected"}