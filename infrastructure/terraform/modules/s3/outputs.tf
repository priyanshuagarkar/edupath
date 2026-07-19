output "pdfs_bucket_name"    { value = aws_s3_bucket.pdfs.bucket }
output "indexes_bucket_name" { value = aws_s3_bucket.indexes.bucket }
output "pdfs_bucket_arn"     { value = aws_s3_bucket.pdfs.arn }
output "indexes_bucket_arn"  { value = aws_s3_bucket.indexes.arn }
