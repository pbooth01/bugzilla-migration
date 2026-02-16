# FastAPI Demo Application

A modern FastAPI application demonstrating migration patterns from Bugzilla.

## Setup

### Prerequisites
- Python 3.9+
- Poetry

### Installation

```bash
# Install dependencies
poetry install

# Activate virtual environment
poetry shell
```

## Running the Application

```bash
# Development server with auto-reload
poetry run uvicorn main:app --reload

# Or if in poetry shell
uvicorn main:app --reload
```

The API will be available at:
- Application: http://localhost:8000
- Interactive API docs: http://localhost:8000/docs
- Alternative API docs: http://localhost:8000/redoc

## Project Structure

```
fastapi-demo/
├── main.py           # Main FastAPI application
├── pyproject.toml    # Poetry configuration
└── README.md         # This file
```

## Available Endpoints

- `GET /` - Root endpoint
- `GET /health` - Health check endpoint

