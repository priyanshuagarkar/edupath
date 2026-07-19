resource "aws_sqs_queue" "ingestion_dlq" {
  name                      = "${var.prefix}-ingestion-dlq"
  message_retention_seconds = 1209600  # 14 days
}

resource "aws_sqs_queue" "ingestion" {
  name                       = "${var.prefix}-ingestion"
  visibility_timeout_seconds = 900
  message_retention_seconds  = 86400

  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.ingestion_dlq.arn
    maxReceiveCount     = 3
  })
}
