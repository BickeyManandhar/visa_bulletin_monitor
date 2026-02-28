output "lambda_function_name" {
  description = "Name of the Lambda function"
  value       = aws_lambda_function.visa_bulletin_monitor.function_name
}

output "lambda_function_arn" {
  description = "ARN of the Lambda function"
  value       = aws_lambda_function.visa_bulletin_monitor.arn
}

output "sns_topic_arn" {
  description = "ARN of the SNS topic for notifications"
  value       = aws_sns_topic.visa_notifications.arn
}

output "dynamodb_table_name" {
  description = "Name of the DynamoDB table"
  value       = aws_dynamodb_table.visa_bulletin_status.name
}

output "api_endpoint" {
  description = "API Gateway endpoint URL for manual trigger"
  value       = "${aws_apigatewayv2_api.visa_bulletin_api.api_endpoint}/trigger"
}

output "cloudwatch_log_group" {
  description = "CloudWatch Log Group for Lambda logs"
  value       = aws_cloudwatch_log_group.lambda_logs.name
}

output "schedule" {
  description = "EventBridge schedule expression"
  value       = aws_cloudwatch_event_rule.monthly_check.schedule_expression
}

output "check_days" {
  description = "Days of month when bulletin is checked"
  value       = "15th-20th of each month at 9 AM ET"
}
