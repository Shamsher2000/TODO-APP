# TaskFlow

TaskFlow is a responsive final-year-project web application for secure task management. It follows the technology stack requested in the project document:

- Backend: Python 3.x with Flask
- Frontend: HTML5, CSS3 and JavaScript
- Database: SQLite
- Production server: Waitress

The application supports:

- User registration and login
- Personal task privacy for each user
- Task create, view, update and delete workflows
- Completed and pending status tracking
- Responsive UI for mobile and laptop screens
- Deployment-ready packaging
- QA coverage with automated tests
- Deep written documentation plus a generated PDF guide

## Project Structure

```text
Todo-app/
|-- app/
|   |-- auth/
|   |-- core/
|   |-- tasks/
|   |-- static/
|   |-- templates/
|-- data/
|-- docs/
|-- scripts/
|-- tests/
|-- requirements.txt
|-- run.py
|-- run_waitress.py
|-- wsgi.py
|-- Dockerfile
|-- Procfile
```

## Features

- Secure registration and login with password hashing
- Session-based authentication
- User-specific task isolation
- Task dashboard with summary cards
- Task board with search, filter and sort options
- Task CRUD operations
- Completed and pending status toggle
- Due-date tracking and overdue insight
- Responsive layout with a polished color palette
- Health endpoint for deployment checks

## How To Run On A Laptop

### 1. Open the project folder

```powershell
cd d:\codeit\webdeb\Todo-app
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .flask-venv
```

Linux or macOS:

```bash
python3 -m venv .flask-venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\.flask-venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .flask-venv/bin/activate
```

### 4. Install dependencies

```powershell
pip install -r requirements.txt
```

### 5. Start the development server

```powershell
python run.py
```

Open:

```text
http://127.0.0.1:5000
```

### 6. Start the production-style server locally

```powershell
python run_waitress.py
```

Open:

```text
http://127.0.0.1:8000
```

## How To Use The Application

1. Register a new account.
2. Login with your credentials.
3. Create tasks with title, description, due date and status.
4. Open the dashboard to see task summaries and recent activity.
5. Use the task board to search, filter, edit, complete or delete tasks.

## Run QA Tests

```powershell
python -m unittest discover -s tests -v
```

## Generate The Project PDF Documentation

```powershell
python scripts/generate_project_pdf.py
```

The generated file will be saved to:

```text
docs/TaskFlow_Project_Documentation.pdf
```

## Deployment

### Option 1. Generic Python hosting

- Set `SECRET_KEY`
- Optionally set `DATABASE_PATH`
- Set `PORT`
- Start with `python run_waitress.py`

### Option 2. Procfile-based hosting

This repo includes a `Procfile`:

```text
web: waitress-serve --listen=0.0.0.0:$PORT wsgi:app
```

### Option 3. Docker

Build the image:

```powershell
docker build -t taskflow .
```

Run the container:

```powershell
docker run -p 8000:8000 taskflow
```

## Documentation

- Deep project documentation: [docs/PROJECT_DOCUMENTATION.md](/d:/codeit/webdeb/Todo-app/docs/PROJECT_DOCUMENTATION.md)
- Deployment guide: [docs/DEPLOYMENT_GUIDE.md](/d:/codeit/webdeb/Todo-app/docs/DEPLOYMENT_GUIDE.md)
- QA report: [docs/QA_REPORT.md](/d:/codeit/webdeb/Todo-app/docs/QA_REPORT.md)
- Generated PDF guide: [docs/TaskFlow_Project_Documentation.pdf](/d:/codeit/webdeb/Todo-app/docs/TaskFlow_Project_Documentation.pdf)

## GitHub Push Steps

If you want to push manually:

```powershell
git init
git add .
git commit -m "Build TaskFlow final year project"
git branch -M main
git remote add origin https://github.com/Shamsher2000/TODO-APP.git
git push -u origin main
```

## Notes

- SQLite database files are intentionally ignored from Git.
- The app creates the database automatically on first run.
- The project stays within the requested stack and does not replace Flask with another framework.
