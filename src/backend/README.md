# FastAPI Backend

## Requirements
- Python
- FastAPI
- Uvicorn

## Activate Virtual Environment

From the project root:

```powershell
.\.venv\Scripts\Activate.ps1
```

## Install Dependencies

```powershell
python -m pip install -r src/backend/requirements.txt
```

## Run Backend

```powershell
Set-Location src/backend
python -m uvicorn app.main:app --reload
```

## API Endpoints

- GET / - API information
- GET /health - Health check

## API Documentation

http://127.0.0.1:8000/docs

## AI Configuration

Default Ollama URL: http://localhost:11434

Default model: gemma3:1b

These settings can be overridden using environment variables.
