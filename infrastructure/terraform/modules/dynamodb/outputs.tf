output "courses_table_name"  { value = aws_dynamodb_table.courses.name }
output "learners_table_name" { value = aws_dynamodb_table.learners.name }
output "quizzes_table_name"  { value = aws_dynamodb_table.quizzes.name }
output "plans_table_name"    { value = aws_dynamodb_table.plans.name }

output "all_table_arns" {
  value = [
    aws_dynamodb_table.courses.arn,
    aws_dynamodb_table.learners.arn,
    aws_dynamodb_table.quizzes.arn,
    aws_dynamodb_table.plans.arn,
  ]
}
