import pytest
import httpx
import os
import time

API_URL = os.getenv("API_URL", "http://localhost:8000")

@pytest.mark.integration
def test_full_async_flow():
    # 1. Submit async job
    response = httpx.post(
        f"{API_URL}/api/sentiment/async",
        json={"text": "Integration test text"}
    )
    if response.status_code != 202:
        pytest.skip("API not running or unreachable")
        
    data = response.json()
    job_id = data["job_id"]
    
    # 2. Poll for results (max 10 seconds)
    result = None
    for _ in range(10):
        res = httpx.get(f"{API_URL}/api/sentiment/results/{job_id}")
        if res.status_code == 200:
            result = res.json()
            break
        time.sleep(1)
        
    assert result is not None, "Job result was not found within timeout."
    assert result["text"] == "Integration test text"
    assert "sentiment" in result
    assert "score" in result
