# FormulaDays — F1 Racing Management System

A full-stack Django capstone project with Formula 1 information pages, account authentication, profile management, bookings, F1 T-shirt order CRUD, pagination, and deployment configuration.

## Run locally in VS Code

Open this folder (the one containing `manage.py`) in VS Code. In the integrated PowerShell terminal run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/`, register an account, and log in. If creating `.venv` fails under a free-threaded Python installation, use a standard Python installation or install the requirements in an already working environment. Do not run the commands from a parent folder; `manage.py` must be listed by `Get-ChildItem` first.

To create an administrator, stop the server with **Ctrl+C**, run `python manage.py createsuperuser`, and restart the server. The admin site is at `/admin/`.

## Project features

- **EXP 6 — Authentication:** Django password hashing and password validators, account signup, username/email login, CSRF-protected POST logout, login-required pages, and safe `next` redirects.
- **EXP 7 — Profiles:** Update username/name/email, upload or remove a photo, validate image type/content/size/dimensions, and show the image on the dashboard.
- **EXP 8 — Pagination:** Booking and shirt-order tables show eight records per page and provide first/previous/next/last navigation.
- **EXP 9 — Deployment:** Render Blueprint, PostgreSQL `DATABASE_URL` support, Gunicorn, WhiteNoise static files, HTTPS/security settings, and persistent profile-image storage. PostgreSQL's `psycopg` driver is isolated in `requirements-deploy.txt`, so local Windows development with SQLite does not need it. See [DEPLOYMENT.md](DEPLOYMENT.md).
- **Existing FormulaDays features:** F1 information pages, go-kart booking CRUD, and F1 T-shirt order CRUD remain part of the project.

## Git workflow

The included Git repository contains a `main` baseline and an `exp6-9-auth-profile-pagination-deploy` feature branch. `.gitignore` protects the local database, uploaded images, virtual environments, secrets, and generated static files. Follow [GIT_SETUP.md](GIT_SETUP.md) to connect your own GitHub repository and push both branches.

## Data and deployment

Local development uses the included SQLite database. `python manage.py migrate` adds the profile table without deleting existing account, booking, or order records. Production uses PostgreSQL and a separate persistent media disk configured through `render.yaml`; review Render's current costs before applying the Blueprint.
