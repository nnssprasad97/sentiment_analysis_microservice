import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from app.api.endpoints import router as sentiment_router

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

app = FastAPI(
    title="Sentiment Analysis API",
    description="Scalable AI Sentiment Analysis Microservice",
    version="1.0.0"
)

# Custom exception handler for validation errors to match requirements
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    detail = "Invalid input."
    if errors:
        # Format the first error nicely
        err = errors[0]
        field = err.get("loc", [""])[-1]
        msg = err.get("msg", "")
        detail = f"Field '{field}': {msg}"
        if "text" in field and "String should have at least 1 characters" in msg:
             detail = "Text field is required and must not be empty."
             
    return JSONResponse(
        status_code=400,
        content={"detail": detail, "error_code": "INVALID_INPUT"},
    )

app.include_router(sentiment_router, prefix="/api/sentiment", tags=["sentiment"])

@app.get("/health", tags=["health"])
async def health_check():
    return {"status": "healthy"}
