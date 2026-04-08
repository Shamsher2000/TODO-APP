# Deployment Guide

## 1. Local Development

Create and activate a virtual environment, install dependencies and run:

```powershell
python run.py
```

## 2. Local Production-Style Run

Use Waitress:

```powershell
python run_waitress.py
```

Default port:

- `8000`

## 3. Environment Variables

Supported variables:

- `SECRET_KEY`
- `DATABASE_PATH`
- `PORT`

Example:

```powershell
$env:SECRET_KEY = "replace-this-secret"
$env:PORT = "8000"
python run_waitress.py
```

## 4. Procfile Deployment

The project includes:

```text
web: waitress-serve --listen=0.0.0.0:$PORT wsgi:app
```

This supports platforms that use Procfiles.

## 5. Docker Deployment

Build:

```powershell
docker build -t taskflow .
```

Run:

```powershell
docker run -p 8000:8000 taskflow
```

## 6. Database Notes

- SQLite is used by default.
- The database file is created automatically inside `data/`.
- Database files are ignored from Git so the repository stays clean.

## 7. Health Verification

Check the deployment with:

```text
/health
```

Expected response:

```json
{"service":"taskflow","status":"ok"}
```
