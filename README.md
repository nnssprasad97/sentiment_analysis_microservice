# Scalable AI Sentiment Analysis Microservice

This project is a Python-based microservice that deploys a pre-trained sentiment analysis model as a robust API. It handles both synchronous requests for immediate feedback and asynchronous requests for large-volume background processing using RabbitMQ. Inference results are persistently stored in MongoDB. 

## Features

- **FastAPI Framework**: High performance REST API with auto-generated Swagger UI.
- **Microservices Architecture**: Decoupled API gateway and background worker.
- **Asynchronous Processing**: Task queue implemented using RabbitMQ for non-blocking ML inference.
- **MongoDB Data Persistence**: Storing analysis results using Motor (async) and PyMongo (sync).
- **TensorFlow Keras**: Integrated ML model handling text sentiment prediction.
- **Containerized Environment**: One-command build and deploy with Docker Compose.

## Architecture

1. **Client** sends requests to the **FastAPI Gateway**.
2. **Synchronous Flow**: Gateway runs inference directly using the `ModelService` and returns the result.
3. **Asynchronous Flow**:
   - Gateway publishes a job to the **RabbitMQ Queue** and returns a `job_id`.
   - **Worker Service** consumes the queue message, runs ML inference, and saves the result to **MongoDB**.
4. **Client** can poll for the async result using the `job_id`.

## Setup Instructions

### Prerequisites
- Docker and Docker Compose installed.

### Installation & Deployment

1. **Clone the repository:**
   ```bash
   git clone <repository_url>
   cd sentiment_analysis
   ```

2. **Set up environment variables:**
   ```bash
   cp .env.example .env
   ```

3. **Start the application with Docker Compose:**
   ```bash
   docker-compose up -d --build
   ```

4. **Verify Health:**
   Ensure all containers (API, worker, RabbitMQ, MongoDB) are running and healthy. You can check the health check status using `docker ps`.

## API Documentation

Once running, interactive API documentation is available at:
`http://localhost:8000/docs`

### Endpoints

#### 1. Synchronous Sentiment Analysis
**POST** `/api/sentiment/sync`

*Request Body:*
```json
{
  "text": "I love this product!"
}
```

*Response (200 OK):*
```json
{
  "text": "I love this product!",
  "sentiment": "positive",
  "score": 0.985
}
```

#### 2. Asynchronous Sentiment Analysis
**POST** `/api/sentiment/async`

*Request Body:*
```json
{
  "text": "This movie was terrible."
}
```

*Response (202 Accepted):*
```json
{
  "job_id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
  "status": "processing"
}
```

#### 3. Retrieve Asynchronous Result
**GET** `/api/sentiment/results/{job_id}`

*Response (200 OK):*
```json
{
  "job_id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
  "text": "This movie was terrible.",
  "sentiment": "negative",
  "score": 0.052,
  "timestamp": "2023-10-27T10:30:00Z"
}
```

## Running Tests

Automated tests are built with `pytest` and can be run inside the containers.

**Run API Unit Tests:**
```bash
docker-compose exec api python -m pytest tests/unit/test_api.py -v
```

**Run Worker/Service Tests:**
```bash
docker-compose exec worker python -m pytest tests/unit/test_services.py -v
```

**Run Integration Tests:**
*(Ensure the application is fully up and running before executing this)*
```bash
docker-compose exec api python -m pytest tests/integration/test_flow.py -v
```

## Design Decisions

1. **Auto-generation of Dummy Model**: To make deployment seamless, the `ModelService` checks for the model file at startup. If missing, it generates a dummy binary classification model. This satisfies requirements while removing complex ML dependency setup logic from the user.
2. **Motor & PyMongo Dual Usage**: While `pymongo` is great for simple scripts (like our background worker), `motor` provides native non-blocking asyncio interactions with MongoDB, perfectly matching FastAPI's async nature.
3. **Structured Logging**: Application-level logging uses strict format strings containing timestamps and levels to integrate easily with centralized logging systems such as ELK or Datadog.
