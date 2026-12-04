# FormulaDays deployment guide

This capstone deployment uses Render, PostgreSQL, Gunicorn, WhiteNoise, and a persistent disk for profile photos.

## Deploy with Render Blueprint

1. Create a GitHub repository and push the project to its `main` branch.
2. In Render, create a PostgreSQL database in the same region as the web service. Copy its **internal** connection URL.
3. Create a Blueprint from the connected repository and select `render.yaml`.
4. When prompted for `DATABASE_URL`, paste the database's internal URL. The Blueprint creates a paid Starter web service and a 1 GB persistent disk for uploads; review the current Render pricing before applying it.
5. Render builds the project, collects static files, and applies migrations. When deployment completes, open the service's `.onrender.com` URL and register a user.
6. Create an administrator with Render's service shell: `python manage.py createsuperuser`.

Render supplies `RENDER_EXTERNAL_HOSTNAME`; the project adds it to allowed hosts and trusted HTTPS origins. The Blueprint generates `DJANGO_SECRET_KEY`, disables debug mode, connects PostgreSQL, and stores uploads under `/var/data/media`. For a custom domain, set `DJANGO_ALLOWED_HOSTS` to the hostname and `DJANGO_CSRF_TRUSTED_ORIGINS` to its full `https://` origin in the Render environment.

## Local development

From the folder containing `manage.py`:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py manage.py migrate
py manage.py runserver
```

Open `http://127.0.0.1:8000/`. If the Python launcher cannot create the virtual environment, use a standard non-free-threaded Python installation or install the requirements into an already working environment.

## Upload storage note

The included Render Blueprint attaches a persistent disk so profile images survive restarts and redeployments. Render persistent disks require a paid service and keep the service to one instance. For a larger multi-instance deployment, replace local media storage with object storage such as S3 or a compatible provider.

## Production checklist

- Keep `.env` and real secrets out of Git. Set a long, private `DJANGO_SECRET_KEY` in the host's environment.
- Use PostgreSQL through `DATABASE_URL`; do not deploy the local SQLite database.
- Keep `DJANGO_DEBUG=false` and configure any custom domain in Render.
- Back up the database and uploaded media before major changes.
- Run `python manage.py check --deploy` after setting production environment variables.
