variable "docker_host" {
  description = "Docker daemon socket URI"
  type        = string
  default     = "unix:///var/run/docker.sock"
}

variable "project_name" {
  description = "Base name prefix for provisioned infrastructure resources"
  type        = string
  default     = "sms-tf"
}

variable "app_version" {
  description = "Application version tag deployed by Terraform"
  type        = string
  default     = "v1.0.0"
}

variable "app_port" {
  description = "External host port mapped to the Flask application container"
  type        = number
  default     = 5050
}

variable "postgres_image" {
  description = "PostgreSQL Docker image to provision for the database tier"
  type        = string
  default     = "postgres:16-alpine"
}

variable "db_name" {
  description = "PostgreSQL database name"
  type        = string
  default     = "student_db"
}

variable "db_user" {
  description = "PostgreSQL database username"
  type        = string
  default     = "sms_user"
}

variable "db_password" {
  description = "PostgreSQL database password"
  type        = string
  sensitive   = true
  default     = "sms_tf_password"
}
