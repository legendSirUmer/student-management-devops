# Resource 1: Isolated Docker bridge network for the Student Management stack
resource "docker_network" "sms_network" {
  name   = "${var.project_name}-network"
  driver = "bridge"
}

# Resource 2: Persistent Docker volume for PostgreSQL database storage
resource "docker_volume" "sms_db_data" {
  name = "${var.project_name}-postgres-data"
}

# Resource 3: Pull PostgreSQL container image
resource "docker_image" "postgres" {
  name         = var.postgres_image
  keep_locally = true
}

# Resource 4: Provision PostgreSQL database container
resource "docker_container" "postgres_db" {
  name  = "${var.project_name}-db"
  image = docker_image.postgres.image_id

  env = [
    "POSTGRES_USER=${var.db_user}",
    "POSTGRES_PASSWORD=${var.db_password}",
    "POSTGRES_DB=${var.db_name}",
  ]

  volumes {
    volume_name    = docker_volume.sms_db_data.name
    container_path = "/var/lib/postgresql/data"
  }

  networks_advanced {
    name    = docker_network.sms_network.name
    aliases = ["db"]
  }

  restart = "unless-stopped"
}

# Resource 5: Build the Student Management Flask Docker image
resource "docker_image" "sms_app" {
  name = "${var.project_name}-app:${var.app_version}"

  build {
    context = abspath("${path.module}/..")
    tag     = ["${var.project_name}-app:${var.app_version}"]
  }
}

# Resource 6: Provision the Student Management Flask web container
resource "docker_container" "sms_web" {
  name  = "${var.project_name}-web"
  image = docker_image.sms_app.image_id

  depends_on = [docker_container.postgres_db]

  ports {
    internal = 5000
    external = var.app_port
  }

  env = [
    "DATABASE_URL=postgresql://${var.db_user}:${var.db_password}@db:5432/${var.db_name}",
    "APP_VERSION=${var.app_version}",
    "APP_ENVIRONMENT=terraform-docker",
  ]

  networks_advanced {
    name = docker_network.sms_network.name
  }

  restart = "unless-stopped"
}
