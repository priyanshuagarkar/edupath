provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "EduPath"
      Environment = var.environment
      ManagedBy   = "Terraform"
      Repository  = "edupath"
    }
  }
}

data "aws_caller_identity" "current" {}
data "aws_region" "current" {}

locals {
  prefix         = "${var.project_name}-${var.environment}"
  aws_account_id = data.aws_caller_identity.current.account_id
  aws_region     = data.aws_region.current.name
}

module "dynamodb" {
  source = "./modules/dynamodb"
  prefix = local.prefix
}

module "s3" {
  source = "./modules/s3"
  prefix = local.prefix
}

module "sqs" {
  source = "./modules/sqs"
  prefix = local.prefix
}

module "cognito" {
  source = "./modules/cognito"
  prefix = local.prefix
}

module "iam" {
  source                   = "./modules/iam"
  prefix                   = local.prefix
  aws_region               = local.aws_region
  aws_account_id           = local.aws_account_id
  dynamodb_table_arns      = module.dynamodb.all_table_arns
  s3_pdfs_bucket_arn       = module.s3.pdfs_bucket_arn
  s3_indexes_bucket_arn    = module.s3.indexes_bucket_arn
  sqs_ingestion_queue_arn  = module.sqs.ingestion_queue_arn
  sqs_ingestion_dlq_arn    = module.sqs.ingestion_dlq_arn
}
