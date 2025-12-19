# LWCE (Limit-Without-Constraint Engine) - AWS Infrastructure as Code
# Terraform Configuration for 10× ULTRA SCALE Deployment
#
# This configuration deploys the complete LWCE infrastructure on AWS,
# including ECS, RDS, ElastiCache, CloudWatch, and all supporting services.

terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.0"
    }
    helm = {
      source  = "hashicorp/helm"
      version = "~> 2.0"
    }
  }

  backend "s3" {
    bucket         = "lwce-terraform-state"
    key            = "aws/terraform.tfstate"
    region         = "us-east-1"
    encrypt        = true
    dynamodb_table = "lwce-terraform-locks"
  }
}

# ============================================================================
# PROVIDER CONFIGURATION
# ============================================================================

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "LWCE"
      Environment = var.environment
      ManagedBy   = "Terraform"
      Version     = "10.0.0"
    }
  }
}

provider "kubernetes" {
  host                   = module.eks.cluster_endpoint
  cluster_ca_certificate = base64decode(module.eks.cluster_certificate_authority_data)
  token                  = data.aws_eks_cluster_auth.cluster.token
}

provider "helm" {
  kubernetes {
    host                   = module.eks.cluster_endpoint
    cluster_ca_certificate = base64decode(module.eks.cluster_certificate_authority_data)
    token                  = data.aws_eks_cluster_auth.cluster.token
  }
}

# ============================================================================
# DATA SOURCES
# ============================================================================

data "aws_caller_identity" "current" {}
data "aws_region" "current" {}

data "aws_eks_cluster_auth" "cluster" {
  name = module.eks.cluster_name
}

data "aws_vpc" "selected" {
  id = var.vpc_id != "" ? var.vpc_id : aws_vpc.lwce_vpc[0].id
}

data "aws_subnets" "private" {
  filter {
    name   = "vpc-id"
    values = [data.aws_vpc.selected.id]
  }

  filter {
    name   = "tag:Type"
    values = ["private"]
  }
}

data "aws_subnets" "public" {
  filter {
    name   = "vpc-id"
    values = [data.aws_vpc.selected.id]
  }

  filter {
    name   = "tag:Type"
    values = ["public"]
  }
}

# ============================================================================
# VPC MODULE (Conditional)
# ============================================================================

resource "aws_vpc" "lwce_vpc" {
  count = var.vpc_id == "" ? 1 : 0

  cidr_block           = var.vpc_cidr
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = {
    Name = "${var.environment}-lwce-vpc"
  }
}

module "vpc_subnets" {
  count = var.vpc_id == "" ? 1 : 0

  source = "./modules/vpc"

  vpc_id          = aws_vpc.lwce_vpc[0].id
  environment     = var.environment
  availability_zones = var.availability_zones
}

# ============================================================================
# SECURITY GROUPS
# ============================================================================

resource "aws_security_group" "lwce_backend" {
  name_prefix = "${var.environment}-lwce-backend-"
  description = "Security group for LWCE backend services"
  vpc_id      = data.aws_vpc.selected.id

  ingress {
    description = "LWCE API access"
    from_port   = 8000
    to_port     = 8000
    protocol    = "tcp"
    cidr_blocks = var.allowed_cidr_blocks
  }

  ingress {
    description = "LWCE metrics endpoint"
    from_port   = 8001
    to_port     = 8001
    protocol    = "tcp"
    cidr_blocks = var.allowed_cidr_blocks
  }

  ingress {
    description = "SSH access"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = var.ssh_allowed_cidr_blocks
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.environment}-lwce-backend-sg"
  }
}

resource "aws_security_group" "lwce_database" {
  name_prefix = "${var.environment}-lwce-database-"
  description = "Security group for LWCE database"
  vpc_id      = data.aws_vpc.selected.id

  ingress {
    description     = "PostgreSQL access from backend"
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.lwce_backend.id]
  }

  tags = {
    Name = "${var.environment}-lwce-database-sg"
  }
}

resource "aws_security_group" "lwce_cache" {
  name_prefix = "${var.environment}-lwce-cache-"
  description = "Security group for LWCE cache"
  vpc_id      = data.aws_vpc.selected.id

  ingress {
    description     = "Redis access from backend"
    from_port       = 6379
    to_port         = 6379
    protocol        = "tcp"
    security_groups = [aws_security_group.lwce_backend.id]
  }

  tags = {
    Name = "${var.environment}-lwce-cache-sg"
  }
}

resource "aws_security_group" "lwce_load_balancer" {
  name_prefix = "${var.environment}-lwce-alb-"
  description = "Security group for LWCE load balancer"
  vpc_id      = data.aws_vpc.selected.id

  ingress {
    description = "HTTP access"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "HTTPS access"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.environment}-lwce-alb-sg"
  }
}

# ============================================================================
# DATABASE LAYER
# ============================================================================

resource "aws_db_subnet_group" "lwce_database" {
  name       = "${var.environment}-lwce-database"
  subnet_ids = data.aws_subnets.private.ids

  tags = {
    Name = "${var.environment}-lwce-database-subnet-group"
  }
}

resource "aws_rds_cluster" "lwce_database" {
  cluster_identifier     = "${var.environment}-lwce-postgres"
  engine                 = "aurora-postgresql"
  engine_version         = "15.4"
  database_name          = "lwce"
  master_username        = var.db_master_username
  master_password        = var.db_master_password
  vpc_security_group_ids = [aws_security_group.lwce_database.id]
  db_subnet_group_name   = aws_db_subnet_group.lwce_database.name

  backup_retention_period = var.environment == "production" ? 30 : 7
  preferred_backup_window = "03:00-04:00"
  preferred_maintenance_window = "sun:04:00-sun:05:00"

  storage_encrypted = true
  kms_key_id        = aws_kms_key.lwce_database.arn

  enabled_cloudwatch_logs_exports = [
    "postgresql"
  ]

  serverlessv2_scaling_configuration {
    min_capacity = var.db_min_capacity
    max_capacity = var.db_max_capacity
  }

  tags = {
    Name = "${var.environment}-lwce-postgres"
  }
}

resource "aws_rds_cluster_instance" "lwce_database_instances" {
  count              = var.environment == "production" ? 2 : 1
  identifier         = "${var.environment}-lwce-postgres-${count.index}"
  cluster_identifier = aws_rds_cluster.lwce_database.id
  instance_class     = var.db_instance_class
  engine             = aws_rds_cluster.lwce_database.engine
  engine_version     = aws_rds_cluster.lwce_database.engine_version
}

resource "aws_kms_key" "lwce_database" {
  description             = "KMS key for LWCE database encryption"
  deletion_window_in_days = 30

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "Enable IAM User Permissions"
        Effect = "Allow"
        Principal = {
          AWS = "arn:aws:iam::${data.aws_caller_identity.current.account_id}:root"
        }
        Action   = "kms:*"
        Resource = "*"
      },
      {
        Sid    = "Allow use of the key"
        Effect = "Allow"
        Principal = {
          AWS = aws_iam_role.lwce_backend.arn
        }
        Action = [
          "kms:Encrypt",
          "kms:Decrypt",
          "kms:ReEncrypt*",
          "kms:GenerateDataKey*",
          "kms:DescribeKey"
        ]
        Resource = "*"
      }
    ]
  })

  tags = {
    Name = "${var.environment}-lwce-database-key"
  }
}

# ============================================================================
# CACHE LAYER
# ============================================================================

resource "aws_elasticache_subnet_group" "lwce_cache" {
  name       = "${var.environment}-lwce-cache"
  subnet_ids = data.aws_subnets.private.ids

  tags = {
    Name = "${var.environment}-lwce-cache-subnet-group"
  }
}

resource "aws_elasticache_cluster" "lwce_cache" {
  cluster_id           = "${var.environment}-lwce-redis"
  engine               = "redis"
  node_type            = var.cache_node_type
  num_cache_nodes      = var.cache_num_nodes
  parameter_group_name = "default.redis7"
  subnet_group_name    = aws_elasticache_subnet_group.lwce_cache.name
  security_group_ids   = [aws_security_group.lwce_cache.id]

  snapshot_retention_limit = 7
  snapshot_window          = "03:00-04:00"
  maintenance_window       = "sun:04:00-sun:05:00"

  tags = {
    Name = "${var.environment}-lwce-redis"
  }
}

# ============================================================================
# CONTAINER ORCHESTRATION (ECS or EKS)
# ============================================================================

# ECS Option
module "ecs_cluster" {
  count  = var.orchestration == "ecs" ? 1 : 0
  source = "./modules/ecs"

  environment         = var.environment
  vpc_id             = data.aws_vpc.selected.id
  subnet_ids         = data.aws_subnets.private.ids
  security_group_id  = aws_security_group.lwce_backend.id
  desired_count      = var.backend_desired_count
  cpu                = var.backend_cpu
  memory             = var.backend_memory
  image_version      = var.lwce_image_version
}

# EKS Option
module "eks" {
  count  = var.orchestration == "eks" ? 1 : 0
  source = "./modules/eks"

  environment         = var.environment
  vpc_id             = data.aws_vpc.selected.id
  subnet_ids         = data.aws_subnets.private.ids
  node_instance_type = var.eks_node_instance_type
  node_desired_size  = var.eks_node_desired_size
  node_min_size      = var.eks_node_min_size
  node_max_size      = var.eks_node_max_size
}

# Helm deployment for EKS
resource "helm_release" "lwce_backend" {
  count      = var.orchestration == "eks" ? 1 : 0
  name       = "lwce-backend"
  repository = var.helm_repository_url
  chart      = "lwce-backend"
  version    = var.helm_chart_version
  namespace  = var.kubernetes_namespace

  set {
    name  = "image.tag"
    value = var.lwce_image_version
  }

  set {
    name  = "database.host"
    value = aws_rds_cluster.lwce_database.endpoint
  }

  set {
    name  = "cache.host"
    value = aws_elasticache_cluster.lwce_cache.cache_nodes[0].address
  }

  set {
    name  = "replicaCount"
    value = var.backend_desired_count
  }

  set {
    name  = "resources.limits.cpu"
    value = "${var.backend_cpu}m"
  }

  set {
    name  = "resources.limits.memory"
    value = "${var.backend_memory}Mi"
  }
}

# ============================================================================
# LOAD BALANCER
# ============================================================================

resource "aws_lb" "lwce_backend" {
  name               = "${var.environment}-lwce-backend"
  internal           = false
  load_balancer_type = "application"
  security_groups    = [aws_security_group.lwce_load_balancer.id]
  subnets            = data.aws_subnets.public.ids

  enable_deletion_protection = var.environment == "production"

  tags = {
    Name = "${var.environment}-lwce-backend-alb"
  }
}

resource "aws_lb_target_group" "lwce_backend" {
  name        = "${var.environment}-lwce-backend"
  port        = 8000
  protocol    = "HTTP"
  vpc_id      = data.aws_vpc.selected.id
  target_type = "ip"

  health_check {
    enabled             = true
    path                = "/health"
    port                = "traffic-port"
    protocol            = "HTTP"
    matcher             = "200"
    interval            = 30
    timeout             = 5
    healthy_threshold   = 2
    unhealthy_threshold = 2
  }

  tags = {
    Name = "${var.environment}-lwce-backend-target-group"
  }
}

resource "aws_lb_listener" "lwce_backend_http" {
  load_balancer_arn = aws_lb.lwce_backend.arn
  port              = "80"
  protocol          = "HTTP"

  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.lwce_backend.arn
  }
}

resource "aws_lb_listener" "lwce_backend_https" {
  count             = var.enable_https ? 1 : 0
  load_balancer_arn = aws_lb.lwce_backend.arn
  port              = "443"
  protocol          = "HTTPS"
  ssl_policy        = "ELBSecurityPolicy-2016-08"
  certificate_arn   = aws_acm_certificate.lwce_backend[0].arn

  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.lwce_backend.arn
  }
}

resource "aws_acm_certificate" "lwce_backend" {
  count             = var.enable_https ? 1 : 0
  domain_name       = var.domain_name
  validation_method = "DNS"

  tags = {
    Name = "${var.environment}-lwce-backend-cert"
  }

  lifecycle {
    create_before_destroy = true
  }
}

# ============================================================================
# MONITORING & LOGGING
# ============================================================================

resource "aws_cloudwatch_log_group" "lwce_backend" {
  name              = "/aws/lwce/${var.environment}/backend"
  retention_in_days = var.log_retention_days

  tags = {
    Name = "${var.environment}-lwce-backend-logs"
  }
}

resource "aws_cloudwatch_dashboard" "lwce_backend" {
  dashboard_name = "${var.environment}-lwce-backend"

  dashboard_body = jsonencode({
    widgets = [
      {
        type   = "metric"
        x      = 0
        y      = 0
        width  = 12
        height = 6
        properties = {
          metrics = [
            ["AWS/ECS", "CPUUtilization", "ServiceName", "${var.environment}-lwce-backend", "ClusterName", "${var.environment}-lwce-cluster"]
          ]
          view    = "timeSeries"
          stacked = false
          region  = var.aws_region
          title   = "Backend CPU Utilization"
          period  = 300
        }
      },
      {
        type   = "metric"
        x      = 12
        y      = 0
        width  = 12
        height = 6
        properties = {
          metrics = [
            ["AWS/ECS", "MemoryUtilization", "ServiceName", "${var.environment}-lwce-backend", "ClusterName", "${var.environment}-lwce-cluster"]
          ]
          view    = "timeSeries"
          stacked = false
          region  = var.aws_region
          title   = "Backend Memory Utilization"
          period  = 300
        }
      }
    ]
  })
}

resource "aws_cloudwatch_metric_alarm" "lwce_backend_cpu" {
  alarm_name          = "${var.environment}-lwce-backend-cpu-alarm"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CPUUtilization"
  namespace           = var.orchestration == "ecs" ? "AWS/ECS" : "ContainerInsights"
  period              = "300"
  statistic           = "Average"
  threshold           = "80"
  alarm_description   = "This metric monitors LWCE backend CPU utilization"

  alarm_actions = [aws_sns_topic.lwce_alerts.arn]
  ok_actions    = [aws_sns_topic.lwce_alerts.arn]

  dimensions = var.orchestration == "ecs" ? {
    ClusterName = "${var.environment}-lwce-cluster"
    ServiceName = "${var.environment}-lwce-backend"
  } : {
    Namespace  = "LWCE"
    Service    = "backend"
    Environment = var.environment
  }
}

resource "aws_sns_topic" "lwce_alerts" {
  name = "${var.environment}-lwce-alerts"

  tags = {
    Name = "${var.environment}-lwce-alerts"
  }
}

resource "aws_sns_topic_subscription" "lwce_alerts_email" {
  topic_arn = aws_sns_topic.lwce_alerts.arn
  protocol  = "email"
  endpoint  = var.alert_email
}

# ============================================================================
# IAM ROLES & POLICIES
# ============================================================================

resource "aws_iam_role" "lwce_backend" {
  name = "${var.environment}-lwce-backend-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = var.orchestration == "ecs" ? "ecs-tasks.amazonaws.com" : "ec2.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Name = "${var.environment}-lwce-backend-role"
  }
}

resource "aws_iam_role_policy" "lwce_backend" {
  name = "${var.environment}-lwce-backend-policy"
  role = aws_iam_role.lwce_backend.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "rds-db:connect",
          "rds:DescribeDBInstances",
          "rds:DescribeDBClusters"
        ]
        Resource = [
          aws_rds_cluster.lwce_database.arn,
          "${aws_rds_cluster.lwce_database.arn}:*"
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "elasticache:DescribeCacheClusters",
          "elasticache:DescribeReplicationGroups"
        ]
        Resource = aws_elasticache_cluster.lwce_cache.arn
      },
      {
        Effect = "Allow"
        Action = [
          "ssm:GetParameter",
          "ssm:GetParameters",
          "ssm:GetParametersByPath"
        ]
        Resource = "arn:aws:ssm:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:parameter/lwce/${var.environment}/*"
      },
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents",
          "logs:DescribeLogStreams"
        ]
        Resource = "arn:aws:logs:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:log-group:/aws/lwce/${var.environment}/*"
      },
      {
        Effect = "Allow"
        Action = [
          "cloudwatch:PutMetricData",
          "cloudwatch:GetMetricData",
          "cloudwatch:ListMetrics"
        ]
        Resource = "*"
      },
      {
        Effect = "Allow"
        Action = [
          "kms:Encrypt",
          "kms:Decrypt",
          "kms:ReEncrypt*",
          "kms:GenerateDataKey*",
          "kms:DescribeKey"
        ]
        Resource = aws_kms_key.lwce_database.arn
      }
    ]
  })
}

# ============================================================================
# PARAMETER STORE
# ============================================================================

resource "aws_ssm_parameter" "lwce_database_url" {
  name  = "/lwce/${var.environment}/database/url"
  type  = "SecureString"
  value = "postgresql://${var.db_master_username}:${var.db_master_password}@${aws_rds_cluster.lwce_database.endpoint}/${aws_rds_cluster.lwce_database.database_name}"

  tags = {
    Environment = var.environment
    Service     = "database"
  }
}

resource "aws_ssm_parameter" "lwce_cache_url" {
  name  = "/lwce/${var.environment}/cache/url"
  type  = "SecureString"
  value = "redis://${aws_elasticache_cluster.lwce_cache.cache_nodes[0].address}:${aws_elasticache_cluster.lwce_cache.cache_nodes[0].port}"

  tags = {
    Environment = var.environment
    Service     = "cache"
  }
}

# ============================================================================
# S3 BUCKET FOR CONFIGURATION
# ============================================================================

resource "aws_s3_bucket" "lwce_config" {
  bucket = "${var.environment}-lwce-config-${data.aws_caller_identity.current.account_id}"

  tags = {
    Name        = "${var.environment}-lwce-config"
    Environment = var.environment
  }
}

resource "aws_s3_bucket_versioning" "lwce_config" {
  bucket = aws_s3_bucket.lwce_config.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "lwce_config" {
  bucket = aws_s3_bucket.lwce_config.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_public_access_block" "lwce_config" {
  bucket = aws_s3_bucket.lwce_config.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# ============================================================================
# ROUTE 53 (Optional)
# ============================================================================

resource "aws_route53_record" "lwce_backend" {
  count   = var.domain_name != "" ? 1 : 0
  zone_id = var.route53_zone_id
  name    = var.domain_name
  type    = "A"

  alias {
    name                   = aws_lb.lwce_backend.dns_name
    zone_id                = aws_lb.lwce_backend.zone_id
    evaluate_target_health = true
  }
}

# ============================================================================
# OUTPUTS
# ============================================================================

output "load_balancer_dns" {
  description = "DNS name of the LWCE Application Load Balancer"
  value       = aws_lb.lwce_backend.dns_name
}

output "database_endpoint" {
  description = "Endpoint address of the LWCE PostgreSQL database"
  value       = aws_rds_cluster.lwce_database.endpoint
}

output "cache_endpoint" {
  description = "Endpoint address of the LWCE Redis cache"
  value       = aws_elasticache_cluster.lwce_cache.cache_nodes[0].address
}

output "backend_role_arn" {
  description = "ARN of the LWCE backend IAM role"
  value       = aws_iam_role.lwce_backend.arn
}

output "s3_config_bucket" {
  description = "S3 bucket for LWCE configuration"
  value       = aws_s3_bucket.lwce_config.bucket
}

output "eks_cluster_endpoint" {
  description = "EKS cluster endpoint"
  value       = var.orchestration == "eks" ? module.eks[0].cluster_endpoint : null
}

output "eks_cluster_name" {
  description = "EKS cluster name"
  value       = var.orchestration == "eks" ? module.eks[0].cluster_name : null
}
