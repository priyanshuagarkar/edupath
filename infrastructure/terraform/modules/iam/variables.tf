variable "prefix"                 { type = string }
variable "aws_region"             { type = string }
variable "aws_account_id"         { type = string }
variable "dynamodb_table_arns"    { type = list(string) }
variable "s3_pdfs_bucket_arn"     { type = string }
variable "s3_indexes_bucket_arn"  { type = string }
variable "sqs_ingestion_queue_arn" { type = string }
variable "sqs_ingestion_dlq_arn"  { type = string }
