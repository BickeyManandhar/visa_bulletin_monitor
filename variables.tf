variable "aws_region" {
  description = "AWS region for resources"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "production"
}

variable "notification_email" {
  description = "Email address for notifications"
  type        = string
}

variable "additional_emails" {
  description = "Additional email addresses for notifications"
  type        = list(string)
  default     = []
}

variable "check_cron" {
  description = "Cron expression for checking visa bulletin (default: days 15-20 at 9 AM ET)"
  type        = string
  # This cron runs at 9 AM ET (2 PM UTC) on days 15-20 of every month
  default     = "cron(0 14 15-20 * ? *)"
}

variable "timezone" {
  description = "Timezone for schedule display"
  type        = string
  default     = "America/New_York"
}

variable "my_priority_date" {
  description = "Your I-140 priority date (format: DDMMMYY, e.g., 03OCT24)"
  type        = string
  default     = "03OCT24"
}
