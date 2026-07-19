resource "aws_s3_bucket" "pdfs" {
  bucket = "${var.prefix}-pdfs"
}

resource "aws_s3_bucket" "indexes" {
  bucket = "${var.prefix}-indexes"
}

resource "aws_s3_bucket_public_access_block" "pdfs" {
  bucket                  = aws_s3_bucket.pdfs.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_public_access_block" "indexes" {
  bucket                  = aws_s3_bucket.indexes.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_lifecycle_configuration" "pdfs" {
  bucket = aws_s3_bucket.pdfs.id

  rule {
    id     = "expire-raw-pdfs"
    status = "Enabled"
    filter { prefix = "" }
    expiration { days = 90 }
  }
}
