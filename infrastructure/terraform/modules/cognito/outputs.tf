output "user_pool_id"  { value = aws_cognito_user_pool.learners.id }
output "client_id"     { value = aws_cognito_user_pool_client.spa.id }
output "user_pool_arn" { value = aws_cognito_user_pool.learners.arn }
