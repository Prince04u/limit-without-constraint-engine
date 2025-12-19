# LWCE AWS Infrastructure Variables
# Terraform variables for LWCE 10× ULTRA SCALE deployment

# ============================================================================
# ENVIRONMENT CONFIGURATION
# ============================================================================

variable "environment" {
  description = "Environment name (development, staging, production)"
  type        = string
  default     = "development"

  validation {
    condition     = contains(["development", "staging", "production"], var.environment)
    error_message = "Environment must be one of: development, staging, production"
  }
}

variable "aws_region" {
  description = "AWS region for deployment"
  type        = string
  default     = "us-east-1"
}

variable "availability_zones" {
  description = "List of availability zones"
  type        = list(string)
  default     = ["us-east-1a", "us-east-1b", "us-east-1c"]
}

# ============================================================================
# NETWORKING CONFIGURATION
# ============================================================================

variable "vpc_id" {
  description = "Existing VPC ID (leave empty to create new VPC)"
  type        = string
  default     = ""
}

variable "vpc_cidr" {
  description = "CIDR block for new VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "allowed_cidr_blocks" {
  description = "CIDR blocks allowed to access LWCE services"
  type        = list(string)
  default     = ["0.0.0.0/0"]
}

variable "ssh_allowed_cidr_blocks" {
  description = "CIDR blocks allowed SSH access"
  type        = list(string)
  default     = ["10.0.0.0/8"]
}

# ============================================================================
# APPLICATION CONFIGURATION
# ============================================================================

variable "lwce_image_version" {
  description = "LWCE Docker image version"
  type        = string
  default     = "latest"
}

variable "backend_desired_count" {
  description = "Desired number of backend instances"
  type        = number
  default     = 3

  validation {
    condition     = var.backend_desired_count >= 1 && var.backend_desired_count <= 10
    error_message = "Backend desired count must be between 1 and 10"
  }
}

variable "backend_cpu" {
  description = "CPU units for backend containers (1024 = 1 vCPU)"
  type        = number
  default     = 2048

  validation {
    condition     = var.backend_cpu >= 256 && var.backend_cpu <= 4096
    error_message = "Backend CPU must be between 256 and 4096"
  }
}

variable "backend_memory" {
  description = "Memory for backend containers (MB)"
  type        = number
  default     = 4096

  validation {
    condition     = var.backend_memory >= 512 && var.backend_memory <= 8192
    error_message = "Backend memory must be between 512 and 8192 MB"
  }
}

variable "orchestration" {
  description = "Container orchestration platform (ecs or eks)"
  type        = string
  default     = "ecs"

  validation {
    condition     = contains(["ecs", "eks"], var.orchestration)
    error_message = "Orchestration must be either 'ecs' or 'eks'"
  }
}

# ============================================================================
# DATABASE CONFIGURATION
# ============================================================================

variable "db_instance_class" {
  description = "RDS instance class for database"
  type        = string
  default     = "db.t3.medium"
}

variable "db_master_username" {
  description = "Master username for database"
  type        = string
  default     = "lwce_admin"
}

variable "db_master_password" {
  description = "Master password for database (use AWS Secrets Manager in production)"
  type        = string
  sensitive   = true

  validation {
    condition     = length(var.db_master_password) >= 8
    error_message = "Database password must be at least 8 characters long"
  }
}

variable "db_min_capacity" {
  description = "Minimum Aurora Serverless v2 capacity"
  type        = number
  default     = 0.5
}

variable "db_max_capacity" {
  description = "Maximum Aurora Serverless v2 capacity"
  type        = number
  default     = 16
}

# ============================================================================
# CACHE CONFIGURATION
# ============================================================================

variable "cache_node_type" {
  description = "ElastiCache node type"
  type        = string
  default     = "cache.t3.micro"
}

variable "cache_num_nodes" {
  description = "Number of cache nodes"
  type        = number
  default     = 1
}

# ============================================================================
# KUBERNETES CONFIGURATION (EKS)
# ============================================================================

variable "eks_node_instance_type" {
  description = "EKS node instance type"
  type        = string
  default     = "t3.medium"
}

variable "eks_node_desired_size" {
  description = "Desired number of EKS nodes"
  type        = number
  default     = 3
}

variable "eks_node_min_size" {
  description = "Minimum number of EKS nodes"
  type        = number
  default     = 1
}

variable "eks_node_max_size" {
  description = "Maximum number of EKS nodes"
  type        = number
  default     = 10
}

variable "kubernetes_namespace" {
  description = "Kubernetes namespace for LWCE deployment"
  type        = string
  default     = "lwce"
}

variable "helm_repository_url" {
  description = "Helm repository URL for LWCE charts"
  type        = string
  default     = "https://lwce.engine/helm"
}

variable "helm_chart_version" {
  description = "Helm chart version"
  type        = string
  default     = "10.0.0"
}

# ============================================================================
# MONITORING & LOGGING
# ============================================================================

variable "log_retention_days" {
  description = "CloudWatch log retention in days"
  type        = number
  default     = 30

  validation {
    condition = contains([1, 3, 5, 7, 14, 30, 60, 90, 120, 150, 180, 365, 400, 545, 731, 1827, 3653], var.log_retention_days)
    error_message = "Log retention must be a valid CloudWatch retention period"
  }
}

variable "alert_email" {
  description = "Email address for CloudWatch alerts"
  type        = string
  default     = "alerts@lwce.engine"
}

# ============================================================================
# DOMAIN & SSL CONFIGURATION
# ============================================================================

variable "enable_https" {
  description = "Enable HTTPS with SSL certificate"
  type        = bool
  default     = false
}

variable "domain_name" {
  description = "Domain name for LWCE (leave empty to disable Route 53)"
  type        = string
  default     = ""
}

variable "route53_zone_id" {
  description = "Route 53 hosted zone ID (required if domain_name is set)"
  type        = string
  default     = ""
}

# ============================================================================
# TAGS
# ============================================================================

variable "tags" {
  description = "Additional tags to apply to all resources"
  type        = map(string)
  default     = {}
}

# ============================================================================
# COST OPTIMIZATION
# ============================================================================

variable "enable_spot_instances" {
  description = "Enable spot instances for cost optimization"
  type        = bool
  default     = false
}

variable "enable_reserved_instances" {
  description = "Use reserved instances (requires manual setup)"
  type        = bool
  default     = false
}

variable "backup_schedule" {
  description = "Database backup schedule (cron expression)"
  type        = string
  default     = "0 3 * * *"  # Daily at 3 AM
}

# ============================================================================
# SECURITY CONFIGURATION
# ============================================================================

variable "enable_waf" {
  description = "Enable AWS WAF for application protection"
  type        = bool
  default     = false
}

variable "enable_shield" {
  description = "Enable AWS Shield for DDoS protection"
  type        = bool
  default     = false
}

variable "enable_guardduty" {
  description = "Enable Amazon GuardDuty for threat detection"
  type        = bool
  default     = true
}

variable "enable_config" {
  description = "Enable AWS Config for compliance monitoring"
  type        = bool
  default     = true
}

# ============================================================================
# PERFORMANCE CONFIGURATION
# ============================================================================

variable "enable_cloudfront" {
  description = "Enable CloudFront CDN for static assets"
  type        = bool
  default     = false
}

variable "enable_global_accelerator" {
  description = "Enable AWS Global Accelerator for improved performance"
  type        = bool
  default     = false
}

variable "enable_performance_insights" {
  description = "Enable RDS Performance Insights"
  type        = bool
  default     = true
}

# ============================================================================
# BACKUP & DISASTER RECOVERY
# ============================================================================

variable "enable_cross_region_backup" {
  description = "Enable cross-region backup for disaster recovery"
  type        = bool
  default     = false
}

variable "backup_regions" {
  description = "Regions for cross-region backup"
  type        = list(string)
  default     = ["us-west-2"]
}

variable "rto_minutes" {
  description = "Recovery Time Objective in minutes"
  type        = number
  default     = 60
}

variable "rpo_minutes" {
  description = "Recovery Point Objective in minutes"
  type        = number
  default     = 15
}

# ============================================================================
# COMPLIANCE & GOVERNANCE
# ============================================================================

variable "enable_encryption" {
  description = "Enable encryption for all data at rest"
  type        = bool
  default     = true
}

variable "kms_key_rotation" {
  description = "Enable automatic KMS key rotation"
  type        = bool
  default     = true
}

variable "enable_cloudtrail" {
  description = "Enable AWS CloudTrail for audit logging"
  type        = bool
  default     = true
}

variable "enable_access_logging" {
  description = "Enable access logging for load balancers and CloudFront"
  type        = bool
  default     = true
}

# ============================================================================
# ADVANCED FEATURES
# ============================================================================

variable "enable_machine_learning" {
  description = "Enable machine learning features (SageMaker integration)"
  type        = bool
  default     = false
}

variable "enable_quantum_computing" {
  description = "Enable quantum computing integration (AWS Braket)"
  type        = bool
  default     = false
}

variable "enable_blockchain" {
  description = "Enable blockchain integration (Amazon Managed Blockchain)"
  type        = bool
  default     = false
}

variable "enable_iot" {
  description = "Enable IoT integration (AWS IoT Core)"
  type        = bool
  default     = false
}

# ============================================================================
# DEVELOPMENT & TESTING
# ============================================================================

variable "enable_development_tools" {
  description = "Enable development tools (AWS CodeCommit, CodeBuild, CodePipeline)"
  type        = bool
  default     = false
}

variable "enable_testing_environment" {
  description = "Create separate testing environment"
  type        = bool
  default     = false
}

variable "chaos_testing_enabled" {
  description = "Enable chaos testing tools"
  type        = bool
  default     = false
}

# ============================================================================
# RESOURCE SCALING
# ============================================================================

variable "auto_scaling_enabled" {
  description = "Enable automatic scaling based on metrics"
  type        = bool
  default     = true
}

variable "scaling_cpu_threshold" {
  description = "CPU utilization threshold for scaling"
  type        = number
  default     = 70

  validation {
    condition     = var.scaling_cpu_threshold >= 10 && var.scaling_cpu_threshold <= 90
    error_message = "CPU threshold must be between 10 and 90 percent"
  }
}

variable "scaling_memory_threshold" {
  description = "Memory utilization threshold for scaling"
  type        = number
  default     = 80

  validation {
    condition     = var.scaling_memory_threshold >= 10 && var.scaling_memory_threshold <= 90
    error_message = "Memory threshold must be between 10 and 90 percent"
  }
}

variable "scaling_request_threshold" {
  description = "Request per minute threshold for scaling"
  type        = number
  default     = 1000
}

# ============================================================================
# COST MONITORING
# ============================================================================

variable "enable_cost_allocation_tags" {
  description = "Enable cost allocation tags for detailed billing"
  type        = bool
  default     = true
}

variable "cost_budget_amount" {
  description = "Monthly cost budget amount in USD"
  type        = number
  default     = 1000
}

variable "cost_alert_threshold" {
  description = "Cost alert threshold percentage"
  type        = number
  default     = 80

  validation {
    condition     = var.cost_alert_threshold >= 50 && var.cost_alert_threshold <= 100
    error_message = "Cost alert threshold must be between 50 and 100 percent"
  }
}

# ============================================================================
# INTEGRATIONS
# ============================================================================

variable "slack_webhook_url" {
  description = "Slack webhook URL for alerts (leave empty to disable)"
  type        = string
  default     = ""
  sensitive   = true
}

variable "pagerduty_integration_key" {
  description = "PagerDuty integration key for critical alerts (leave empty to disable)"
  type        = string
  default     = ""
  sensitive   = true
}

variable "datadog_api_key" {
  description = "Datadog API key for enhanced monitoring (leave empty to disable)"
  type        = string
  default     = ""
  sensitive   = true
}

variable "new_relic_license_key" {
  description = "New Relic license key for APM (leave empty to disable)"
  type        = string
  default     = ""
  sensitive   = true
}
