# Student Management System — End-to-End DevOps Pipeline

**Course:** DevOps (SEN-429) — Assignment #2 (Fall 2026)  
**Institution:** Bahria University (Karachi Campus)  
**Instructor:** Engr. Muhammad Faisal

## Overview
A containerized Python Flask web application for managing university students (Add, View All, Update, Delete), backed by PostgreSQL and automated through an end-to-end DevOps toolchain:

- **Task 1 — Source Code Management:** Git & GitHub (`main`, `development`, and feature branch workflow)
- **Task 2 — Continuous Integration:** GitHub Actions (`.github/workflows/ci.yml`)
- **Task 3 — Automated Testing & Code Quality:** `pytest` unit/integration tests + `flake8` static linting
- **Task 4 — Containerization:** `Dockerfile` (Python 3.12 + Gunicorn) and `docker-compose.yml` (Flask + PostgreSQL 16)
- **Task 5 — Infrastructure as Code:** Terraform (`terraform/`) with the local Docker provider (`kreuzwerker/docker`)
- **Task 6 — Configuration Management:** Ansible (`ansible/`) with inventory, idempotent playbook, and environment templating
- **Task 7 — Application Deployment:** Docker Compose deployment, browser CRUD verification, and live v2.0.0 update rollout

## Quick Start (Local Python)
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate | Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
pytest -v
flake8 app tests run.py
python run.py
```

## Quick Start (Docker Compose)
```bash
docker compose up -d --build
# Open http://localhost:5000
```
