import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

# We must mock the queue and DB services before importing the app
with patch('app.api.endpoints.publish_message'), \
     patch('app.api.endpoints.get_result_async'), \
     patch('app.services.model_service.ModelService.predict', return_value=("positive", 0.9)):
    from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

@patch('app.api.endpoints.model_service.predict', return_value=("positive", 0.95))
def test_sync_sentiment_valid(mock_predict):
    response = client.post(
        "/api/sentiment/sync",
        json={"text": "I love this product!"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["text"] == "I love this product!"
    assert data["sentiment"] == "positive"
    assert data["score"] == 0.95

def test_sync_sentiment_invalid_empty():
    response = client.post(
        "/api/sentiment/sync",
        json={"text": ""}
    )
    assert response.status_code == 400
    assert response.json()["error_code"] == "INVALID_INPUT"

@patch('app.api.endpoints.publish_message')
def test_async_sentiment_valid(mock_publish):
    response = client.post(
        "/api/sentiment/async",
        json={"text": "This movie was terrible."}
    )
    assert response.status_code == 202
    data = response.json()
    assert "job_id" in data
    assert data["status"] == "processing"
    mock_publish.assert_called_once()

@patch('app.api.endpoints.get_result_async')
@pytest.mark.asyncio
def test_get_result_found(mock_get_result):
    mock_get_result.return_value = {
        "job_id": "1234",
        "text": "Great!",
        "sentiment": "positive",
        "score": 0.99,
        "timestamp": "2023-10-27T10:30:00Z"
    }
    # Since get_result_async is an async function being mocked, we must configure it to return a coroutine result
    # actually MagicMock with AsyncMock for async functions is standard in Python 3.8+
    # but since TestClient is synchronous, we use AsyncMock
    from unittest.mock import AsyncMock
    mock_get_result.side_effect = AsyncMock(return_value={
        "job_id": "1234",
        "text": "Great!",
        "sentiment": "positive",
        "score": 0.99,
        "timestamp": "2023-10-27T10:30:00Z"
    })
    
    response = client.get("/api/sentiment/results/1234")
    assert response.status_code == 200
    assert response.json()["job_id"] == "1234"

@patch('app.api.endpoints.get_result_async')
def test_get_result_not_found(mock_get_result):
    from unittest.mock import AsyncMock
    mock_get_result.side_effect = AsyncMock(return_value=None)
    response = client.get("/api/sentiment/results/not_exists")
    assert response.status_code == 404
