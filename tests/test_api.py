import pytest
from fastapi.testclient import TestClient
from chronos.app import app
from unittest.mock import MagicMock

# Create a mock for the database
mock_db = MagicMock()

def get_mock_database():
    return mock_db

# This is a sample of what the data in MongoDB might look like.
# The `_id` is an ObjectId, which json_util will handle.
mock_articles = [
    {
        "_id": {"$oid": "638f8f8f8f8f8f8f8f8f8f8f"},
        "headline": "Test Headline 1",
        "url": "http://example.com/1",
        "analysis": {"news_value_score": 8}
    },
    {
        "_id": {"$oid": "638f8f8f8f8f8f8f8f8f8f90"},
        "headline": "Test Headline 2",
        "url": "http://example.com/2",
        "analysis": {"news_value_score": 5}
    }
]

@pytest.fixture(autouse=True)
def override_get_database(monkeypatch):
    """
    Fixture to automatically replace the get_database dependency with a mock.
    This ensures that no real database connection is made during tests.
    """
    monkeypatch.setattr("chronos.app.get_database", get_mock_database)
    monkeypatch.setattr("chronos.database.get_database", get_mock_database)

@pytest.fixture
def client():
    """
    Provides a TestClient instance for making requests to the FastAPI app.
    """
    return TestClient(app)

def test_health_check_connected(client):
    """
    Tests the /health endpoint when the database is connected.
    """
    # Configure the mock to simulate a successful connection
    mock_db.admin.command.return_value = {"ok": 1}
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}

def test_health_check_disconnected(client, monkeypatch):
    """
    Tests the /health endpoint when the database is disconnected.
    """
    # Temporarily override the mock to simulate a failed connection
    monkeypatch.setattr("chronos.app.get_database", lambda: None)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "error", "database": "disconnected"}

def test_get_intelligence_feed_success(client):
    """
    Tests the /intelligence endpoint, ensuring it returns mocked data correctly.
    """
    # Configure the mock collection and its find method
    mock_collection = MagicMock()
    mock_collection.find.return_value.limit.return_value.sort.return_value = mock_articles
    mock_db.analyzed_articles = mock_collection

    response = client.get("/intelligence")
    assert response.status_code == 200
    
    # The response should be a list of articles.
    # We check the length and the headline of the first article to confirm.
    response_data = response.json()
    assert len(response_data) == 2
    assert response_data[0]['headline'] == "Test Headline 1"
    assert response_data[1]['headline'] == "Test Headline 2"

def test_get_intelligence_feed_db_disconnected(client, monkeypatch):
    """
    Tests that the /intelligence endpoint returns a 500 error if the DB is down.
    """
    monkeypatch.setattr("chronos.app.get_database", lambda: None)
    response = client.get("/intelligence")
    assert response.status_code == 500
    assert response.json() == {"detail": "Database is not connected"}