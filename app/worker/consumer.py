import os
import pika
import json
import logging
import sys
import time

# Add the parent directory to the path so that app modules can be imported
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from app.services.model_service import model_service
from app.services.db_service import save_result_sync
from app.services.queue_service import QUEUE_NAME, RABBITMQ_HOST, RABBITMQ_PORT, RABBITMQ_USER, RABBITMQ_PASS

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def callback(ch, method, properties, body):
    try:
        message = json.loads(body)
        job_id = message.get("job_id")
        text = message.get("text")
        
        logger.info(f"Processing job {job_id}")
        
        sentiment, score = model_service.predict(text)
        save_result_sync(job_id, text, sentiment, score)
        
        logger.info(f"Successfully processed job {job_id}")
        
        # Acknowledge the message
        ch.basic_ack(delivery_tag=method.delivery_tag)
    except Exception as e:
        logger.error(f"Error processing message: {e}")
        # Reject message and optionally requeue
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

def main():
    logger.info("Initializing worker...")
    credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
    parameters = pika.ConnectionParameters(
        host=RABBITMQ_HOST,
        port=RABBITMQ_PORT,
        credentials=credentials,
        heartbeat=600,
        blocked_connection_timeout=300
    )
    
    # Simple retry logic for connection
    connection = None
    for i in range(5):
        try:
            connection = pika.BlockingConnection(parameters)
            break
        except pika.exceptions.AMQPConnectionError as e:
            logger.warning(f"Connection to RabbitMQ failed, retrying in 5 seconds... ({e})")
            time.sleep(5)
            
    if not connection:
        logger.error("Could not connect to RabbitMQ.")
        sys.exit(1)

    channel = connection.channel()
    channel.queue_declare(queue=QUEUE_NAME, durable=True)
    
    # Fetch one message at a time
    channel.basic_qos(prefetch_count=1)
    
    channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback)
    
    logger.info("Worker started. Waiting for messages.")
    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        logger.info("Worker stopped.")
        channel.stop_consuming()
    except Exception as e:
        logger.error(f"Worker encountered an error: {e}")
    finally:
        connection.close()

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--healthcheck", action="store_true", help="Run health check")
    args = parser.parse_args()
    
    if args.healthcheck:
        try:
            credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
            parameters = pika.ConnectionParameters(
                host=RABBITMQ_HOST, port=RABBITMQ_PORT, credentials=credentials
            )
            connection = pika.BlockingConnection(parameters)
            connection.close()
            
            # check db
            from app.services.db_service import sync_client
            sync_client.admin.command('ping')
            
            print("Healthy")
            sys.exit(0)
        except Exception as e:
            print(f"Unhealthy: {e}")
            sys.exit(1)
            
    main()
