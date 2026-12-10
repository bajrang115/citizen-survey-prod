output "cluster_name" {
  value = module.eks.cluster_name
}

output "database_secret_arn" {
  value       = aws_db_instance.database.master_user_secret[0].secret_arn
  description = "AWS-managed Secrets Manager secret for the RDS master credentials"
}

output "database_name" {
  value = var.db_name
}

output "load_balancer_dns_name" {
  value = aws_lb.app.dns_name
}
