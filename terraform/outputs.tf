output "network_name" {
  description = "Name of the provisioned Docker network"
  value       = docker_network.sms_network.name
}

output "volume_name" {
  description = "Name of the persistent PostgreSQL volume"
  value       = docker_volume.sms_db_data.name
}

output "db_container_name" {
  description = "Name of the provisioned PostgreSQL container"
  value       = docker_container.postgres_db.name
}

output "app_container_name" {
  description = "Name of the provisioned Flask application container"
  value       = docker_container.sms_web.name
}

output "app_container_id" {
  description = "Short container ID of the running Flask application"
  value       = substr(docker_container.sms_web.id, 0, 12)
}

output "application_url" {
  description = "Local URL where the provisioned Student Management System is accessible"
  value       = "http://localhost:${var.app_port}"
}
