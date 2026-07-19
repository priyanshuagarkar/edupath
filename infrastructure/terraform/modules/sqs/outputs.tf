output "ingestion_queue_url"  { value = aws_sqs_queue.ingestion.url }
output "ingestion_queue_arn"  { value = aws_sqs_queue.ingestion.arn }
output "ingestion_dlq_url"    { value = aws_sqs_queue.ingestion_dlq.url }
output "ingestion_dlq_arn"    { value = aws_sqs_queue.ingestion_dlq.arn }
