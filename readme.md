# Codebase Research Agent

A Django REST API that uses an AI agent to answer technical questions about public GitHub repositories by exploring the codebase and saving findings to the database.

## Features

- Accepts a GitHub repository URL and natural language question
- Clones the repository locally
- Uses code exploration tools:
  - list_files
  - read_file
  - search_code
- Uses database tools:
  - save_finding
  - get_previous_findings
- Saves repositories, sessions, findings, and tool call logs
- Returns final answer with code references

## Tech Stack

- Python
- Django
- Django REST Framework
- PostgreSQL
- Gemini Developer API
- GitPython

## Why Gemini?

I used Gemini Flash/Flash-Lite because it has a free developer API tier, official Python SDK support, and is good enough for codebase research workflows.

## Setup

```bash
git clone
cd codebase-research-agent
```

Create environment file

```
cp .env.example .env
```

Update .env with your Gemini API key
Build and start the container

```
docker compose up --build
```

open another terminal and run,

```
docker compose exec web python manage.py migrate

```

create admin user

```
docker compose exec web python manage.py createsuperuser
```

test,

```
docker compose exec web python manage.py test
```

Database seed,

```
docker compose exec web python manage.py seed_demo
```

Endpoints
Base Url

```
http://localhost:8000/api
```

Endpoints

```
POST /api/research/
GET  /api/research/<session_id>/
GET  /api/research/sessions/
GET  /api/repos/
GET  /api/repos/<repo_id>/sessions/
```
