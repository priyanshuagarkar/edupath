output "prefix"      { value = local.prefix }
output "environment" { value = var.environment }

output "dynamodb_courses_table"  { value = module.dynamodb.courses_table_name }
output "dynamodb_learners_table" { value = module.dynamodb.learners_table_name }
output "dynamodb_quizzes_table"  { value = module.dynamodb.quizzes_table_name }
output "dynamodb_plans_table"    { value = module.dynamodb.plans_table_name }

output "s3_pdfs_bucket"    { value = module.s3.pdfs_bucket_name }
output "s3_indexes_bucket" { value = module.s3.indexes_bucket_name }

output "sqs_ingestion_queue_url" { value = module.sqs.ingestion_queue_url }
output "sqs_ingestion_dlq_url"   { value = module.sqs.ingestion_dlq_url }

output "cognito_user_pool_id" { value = module.cognito.user_pool_id }
output "cognito_client_id"    { value = module.cognito.client_id }

output "api_role_arn" { value = module.iam.api_role_arn }
