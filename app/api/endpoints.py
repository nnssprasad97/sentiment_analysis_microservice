from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
import uuid
import logging
from app.services.model_service import model_service
from app.services.queue_service import publish_message
from app.services.db_service import get_result_async

router = APIRouter()
logger = logging.getLogger(__name__)

class SentimentRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Text must not be empty.")

class SyncResponse(BaseModel):
    text: str
    sentiment: str
    score: float

class AsyncResponse(BaseModel):
    job_id: str
    status: str

@router.post("/sync", response_model=SyncResponse, status_code=status.HTTP_200_OK)
async def analyze_sync(request: SentimentRequest):
    try:
        sentiment, score = model_service.predict(request.text)
        return SyncResponse(text=request.text, sentiment=sentiment, score=score)
    except Exception as e:
        logger.error(f"Error during synchronous analysis: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/async", response_model=AsyncResponse, status_code=status.HTTP_202_ACCEPTED)
async def analyze_async(request: SentimentRequest):
    job_id = str(uuid.uuid4())
    try:
        publish_message(job_id, request.text)
        return AsyncResponse(job_id=job_id, status="processing")
    except Exception as e:
        logger.error(f"Error publishing message to queue: {e}")
        raise HTTPException(status_code=500, detail="Internal server error while queueing task")

@router.get("/results/{job_id}", status_code=status.HTTP_200_OK)
async def get_result(job_id: str):
    try:
        result = await get_result_async(job_id)
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Job ID '{job_id}' not found."
            )
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving job result: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
