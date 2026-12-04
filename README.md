# College Attendance & System Monitor

A containerized Python Flask web application backed by MongoDB and monitored with Mongo Express, built to practice end-to-end Docker, Docker Compose, volume persistence, and GitHub Actions CI workflows.

## Tech Stack

- **Backend:** Python, Flask, PyMongo (`os`, `sys`, `json`, `re`)
- **Database:** MongoDB (with persistent named volume storage)
- **Database UI:** Mongo Express
- **Containerization & Orchestration:** Docker, Docker Compose
- **CI/CD:** GitHub Actions (`.github/workflows/docker-ci.yml`) & Docker Hub (`archanata/attendance-app:1.0`)

## Project Structure

```text
devops-attendance-app/
├── .github/
│   └── workflows/
│       └── docker-ci.yml
├── .gitignore
├── app.py
├── Dockerfile
├── requirements.txt
└── compose.yaml
