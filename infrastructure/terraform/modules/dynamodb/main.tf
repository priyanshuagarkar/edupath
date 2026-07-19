# ── Courses Table ─────────────────────────────────────────────────────────────
resource "aws_dynamodb_table" "courses" {
  name         = "${var.prefix}-courses"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "course_id"
  range_key    = "sk"

  attribute {
    name = "course_id"
    type = "S"
  }
  attribute {
    name = "sk"
    type = "S"
  }
  attribute {
    name = "learner_id"
    type = "S"
  }

  global_secondary_index {
    name            = "learner_id-index"
    hash_key        = "learner_id"
    projection_type = "ALL"
  }

  tags = { Name = "${var.prefix}-courses" }
}

# ── Learners Table ────────────────────────────────────────────────────────────
resource "aws_dynamodb_table" "learners" {
  name         = "${var.prefix}-learners"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "learner_id"
  range_key    = "sk"

  attribute {
    name = "learner_id"
    type = "S"
  }
  attribute {
    name = "sk"
    type = "S"
  }

  tags = { Name = "${var.prefix}-learners" }
}

# ── Quizzes Table ─────────────────────────────────────────────────────────────
resource "aws_dynamodb_table" "quizzes" {
  name         = "${var.prefix}-quizzes"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "course_id"
  range_key    = "quiz_id"

  attribute {
    name = "course_id"
    type = "S"
  }
  attribute {
    name = "quiz_id"
    type = "S"
  }
  attribute {
    name = "learner_id"
    type = "S"
  }

  global_secondary_index {
    name            = "learner_id-index"
    hash_key        = "learner_id"
    projection_type = "ALL"
  }

  tags = { Name = "${var.prefix}-quizzes" }
}

# ── Plans Table ───────────────────────────────────────────────────────────────
resource "aws_dynamodb_table" "plans" {
  name         = "${var.prefix}-plans"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "learner_id"
  range_key    = "course_id"

  attribute {
    name = "learner_id"
    type = "S"
  }
  attribute {
    name = "course_id"
    type = "S"
  }

  tags = { Name = "${var.prefix}-plans" }
}
