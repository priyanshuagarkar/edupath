import json
import signal
import time

import boto3

from app.core.config import settings
from app.core.logging import configure_logging, get_logger
from app.services.ingestion_service import IngestionService

configure_logging()
logger = get_logger(__name__)

_running = True


def _handle_signal(signum, frame):
    global _running
    logger.info("worker_shutdown_signal", signal=signum)
    _running = False


def _process_message(body: str, ingestion_svc: IngestionService) -> None:
    payload = json.loads(body)
    course_id = payload["course_id"]
    pdf_s3_key = payload["pdf_s3_key"]
    logger.info("processing_message", course_id=course_id)
    ingestion_svc.process(course_id, pdf_s3_key)


def run() -> None:
    signal.signal(signal.SIGTERM, _handle_signal)
    signal.signal(signal.SIGINT, _handle_signal)

    if not settings.sqs_ingestion_queue_url:
        logger.error("sqs_queue_url_not_configured")
        return

    sqs = boto3.client("sqs", **settings.boto3_kwargs)
    ingestion_svc = IngestionService()
    logger.info("ingestion_worker_started", queue=settings.sqs_ingestion_queue_url)

    while _running:
        try:
            response = sqs.receive_message(
                QueueUrl=settings.sqs_ingestion_queue_url,
                MaxNumberOfMessages=1,
                WaitTimeSeconds=20,
                VisibilityTimeout=900,
            )

            for message in response.get("Messages", []):
                try:
                    _process_message(message["Body"], ingestion_svc)
                    sqs.delete_message(
                        QueueUrl=settings.sqs_ingestion_queue_url,
                        ReceiptHandle=message["ReceiptHandle"],
                    )
                    logger.info("message_processed", message_id=message["MessageId"])
                except Exception as exc:
                    logger.error("message_processing_failed", error=str(exc), message_id=message["MessageId"])

        except Exception as exc:
            logger.error("sqs_poll_error", error=str(exc))
            time.sleep(5)

    logger.info("ingestion_worker_stopped")


if __name__ == "__main__":
    run()
