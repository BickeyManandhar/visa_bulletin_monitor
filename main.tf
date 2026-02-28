terraform {
  required_version = ">= 1.0"
  
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# Data source for current AWS account
data "aws_caller_identity" "current" {}

# DynamoDB Table for storing bulletin status
resource "aws_dynamodb_table" "visa_bulletin_status" {
  name           = "VisaBulletinStatus"
  billing_mode   = "PAY_PER_REQUEST"
  hash_key       = "id"

  attribute {
    name = "id"
    type = "S"
  }

  tags = {
    Name        = "Visa Bulletin Status Storage"
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}

# SNS Topic for notifications
resource "aws_sns_topic" "visa_notifications" {
  name = "Visa-Bulletin-Notifications"

  tags = {
    Name        = "Visa Bulletin Notifications"
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}

# SNS Email Subscription
resource "aws_sns_topic_subscription" "email_subscription" {
  topic_arn = aws_sns_topic.visa_notifications.arn
  protocol  = "email"
  endpoint  = var.notification_email
}

# Additional email subscriptions
resource "aws_sns_topic_subscription" "additional_emails" {
  for_each  = toset(var.additional_emails)
  topic_arn = aws_sns_topic.visa_notifications.arn
  protocol  = "email"
  endpoint  = each.value
}

# IAM Role for Lambda
resource "aws_iam_role" "lambda_role" {
  name = "Visa-Bulletin-Lambda-Role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Name        = "Visa Bulletin Lambda Role"
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}

# IAM Policy for Lambda to access DynamoDB
resource "aws_iam_role_policy" "lambda_dynamodb_policy" {
  name = "Visa-Bulletin-DynamoDB-Policy"
  role = aws_iam_role.lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "dynamodb:GetItem",
          "dynamodb:PutItem",
          "dynamodb:UpdateItem"
        ]
        Resource = aws_dynamodb_table.visa_bulletin_status.arn
      }
    ]
  })
}

# IAM Policy for Lambda to publish to SNS
resource "aws_iam_role_policy" "lambda_sns_policy" {
  name = "Visa-Bulletin-SNS-Policy"
  role = aws_iam_role.lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "sns:Publish"
        ]
        Resource = aws_sns_topic.visa_notifications.arn
      }
    ]
  })
}

# Attach AWS managed policy for Lambda basic execution
resource "aws_iam_role_policy_attachment" "lambda_basic_execution" {
  role       = aws_iam_role.lambda_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

# Lambda Layer for dependencies
resource "aws_lambda_layer_version" "dependencies" {
  filename            = "lambda_layer.zip"
  layer_name          = "Visa-Bulletin-Dependencies"
  compatible_runtimes = ["python3.11", "python3.12"]
  
  description = "Dependencies for Visa Bulletin Monitor: requests, beautifulsoup4, python-dateutil"

  source_code_hash = fileexists("lambda_layer.zip") ? filebase64sha256("lambda_layer.zip") : null
}

# Lambda Function
resource "aws_lambda_function" "visa_bulletin_monitor" {
  filename         = "lambda_function.zip"
  function_name    = "Visa-Bulletin-Monitor"
  role            = aws_iam_role.lambda_role.arn
  handler         = "lambda_function.lambda_handler"
  source_code_hash = fileexists("lambda_function.zip") ? filebase64sha256("lambda_function.zip") : null
  runtime         = "python3.11"
  timeout         = 30
  memory_size     = 256

  layers = [aws_lambda_layer_version.dependencies.arn]

  environment {
    variables = {
      SNS_TOPIC_ARN   = aws_sns_topic.visa_notifications.arn
      DYNAMODB_TABLE  = aws_dynamodb_table.visa_bulletin_status.name
      MY_PRIORITY_DATE = var.my_priority_date
    }
  }

  tags = {
    Name        = "Visa Bulletin Monitor Function"
    Environment = var.environment
    ManagedBy   = "Terraform"
  }

  depends_on = [
    aws_iam_role_policy_attachment.lambda_basic_execution,
    aws_iam_role_policy.lambda_dynamodb_policy,
    aws_iam_role_policy.lambda_sns_policy
  ]
}

# CloudWatch Log Group for Lambda
resource "aws_cloudwatch_log_group" "lambda_logs" {
  name              = "/aws/lambda/${aws_lambda_function.visa_bulletin_monitor.function_name}"
  retention_in_days = 7

  tags = {
    Name        = "Visa Bulletin Monitor Logs"
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}

# EventBridge Rule for checking on days 15-20 at 9 AM ET
resource "aws_cloudwatch_event_rule" "monthly_check" {
  name                = "Visa-Bulletin-Monthly-Check"
  description         = "Check visa bulletin on days 15-20 at 9 AM ${var.timezone}"
  schedule_expression = var.check_cron

  tags = {
    Name        = "Visa Bulletin Monthly Check"
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}

# EventBridge Target
resource "aws_cloudwatch_event_target" "monthly_lambda" {
  rule      = aws_cloudwatch_event_rule.monthly_check.name
  target_id = "VisaBulletinMonitor"
  arn       = aws_lambda_function.visa_bulletin_monitor.arn
}

# Lambda permission for EventBridge
resource "aws_lambda_permission" "allow_eventbridge" {
  statement_id  = "AllowExecutionFromEventBridge"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.visa_bulletin_monitor.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.monthly_check.arn
}

# API Gateway for manual trigger
resource "aws_apigatewayv2_api" "visa_bulletin_api" {
  name          = "Visa-Bulletin-API"
  protocol_type = "HTTP"

  tags = {
    Name        = "Visa Bulletin API"
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}

# Default stage with auto-deploy
resource "aws_apigatewayv2_stage" "default" {
  api_id      = aws_apigatewayv2_api.visa_bulletin_api.id
  name        = "$default"
  auto_deploy = true

  tags = {
    Name        = "Visa Bulletin API Default Stage"
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}

# Lambda integration
resource "aws_apigatewayv2_integration" "lambda" {
  api_id             = aws_apigatewayv2_api.visa_bulletin_api.id
  integration_type   = "AWS_PROXY"
  integration_uri    = aws_lambda_function.visa_bulletin_monitor.invoke_arn
  integration_method = "POST"
}

# Route to trigger Lambda
resource "aws_apigatewayv2_route" "trigger" {
  api_id    = aws_apigatewayv2_api.visa_bulletin_api.id
  route_key = "GET /trigger"
  target    = "integrations/${aws_apigatewayv2_integration.lambda.id}"
}

# Permission for API Gateway to invoke Lambda
resource "aws_lambda_permission" "api_gateway" {
  statement_id  = "AllowAPIGatewayInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.visa_bulletin_monitor.function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_apigatewayv2_api.visa_bulletin_api.execution_arn}/*/*"
}
