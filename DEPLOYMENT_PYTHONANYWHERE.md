# Deploy FormulaDays on PythonAnywhere

This guide is for the updated FormulaDays Django project in this folder. It uses PythonAnywhere's WSGI web app, a virtual environment, SQLite, and PythonAnywhere static-file mappings. The project already has production-aware settings in `FormulaDays/settings.py`; this guide supplies the host-specific configuration.

## 1. Upload the project

1. Download `FormulaDays_Pro_UI.zip` and sign in to PythonAnywhere.
2. Open **Files**, go to your home folder (`/home/yourusername/`), and upload the ZIP there. Replace `yourusername` below with your PythonAnywhere username.
3. Open a **Bash console** from **Consoles** and run:

```bash
cd ~
unzip FormulaDays_Pro_UI.zip -d FormulaDays
cd ~/FormulaDays
ls
```

You should see `manage.py`, `requirements.txt`, and the `FormulaDays/` and `ff1/` folders. If you uploaded/extracted the files in a different location, use that full path in every step below.

## 2. Create the virtual environment and install packages

Choose Python 3.13 when creating the website. PythonAnywhere's current `innit` system image lists Python 3.13; Django 6.1 supports Python 3.12 and 3.13. If your account does not offer 3.13, choose 3.12 instead.

In the Bash console:

```bash
mkvirtualenv --python=python3.13 formuladays
cd ~/FormulaDays
pip install -r requirements.txt
```

The requirements file installs Django, `dj-database-url`, WhiteNoise, and `python-dotenv`. `gunicorn` and the PostgreSQL driver in `requirements-deploy.txt` are for the Render setup and are not required for this PythonAnywhere/SQLite deployment.

If `mkvirtualenv` is unavailable, use PythonAnywhere's documented virtualenv method or run `python3.13 -m venv ~/.virtualenvs/formuladays`, then activate it with `source ~/.virtualenvs/formuladays/bin/activate`. Use the same Python version in the Web tab and in the virtual environment.

## 3. Create a private `.env` file

Generate a unique secret key in the activated virtual environment:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Copy the output. In the PythonAnywhere **Files** page, create `/home/yourusername/FormulaDays/.env` and put this in it, replacing both placeholders:

```dotenv
DJANGO_SECRET_KEY=paste-the-generated-secret-here
DJANGO_DEBUG=false
DJANGO_ALLOWED_HOSTS=yourusername.pythonanywhere.com
DJANGO_CSRF_TRUSTED_ORIGINS=https://yourusername.pythonanywhere.com
```

Do not add `.env` to Git or share it publicly. The project's `.gitignore` already excludes it. If you use a custom domain later, add that hostname to `DJANGO_ALLOWED_HOSTS` and its full `https://` origin to `DJANGO_CSRF_TRUSTED_ORIGINS`, separated by commas.

## 4. Create the PythonAnywhere website

1. Open **Web** and click **Add a new web app**.
2. Select your `yourusername.pythonanywhere.com` domain.
3. Choose **Manual configuration**, then choose the same Python version used for your virtualenv (3.13 in these instructions). Do not choose the Django quickstart; this is an existing project.
4. In the **Virtualenv** section, enter:

   ```text
   /home/yourusername/.virtualenvs/formuladays
   ```

5. In the **Code** section, set the source code and working directory to:

   ```text
   /home/yourusername/FormulaDays
   ```

## 5. Edit the website's WSGI file

On the Web tab, click the WSGI configuration file link. This is a PythonAnywhere file under `/var/www/`; it is different from the project's `FormulaDays/wsgi.py`.

Replace the file contents with the following, changing `yourusername` to your actual PythonAnywhere username:

```python
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

project_home = "/home/yourusername/FormulaDays"
if project_home not in sys.path:
    sys.path.insert(0, project_home)

load_dotenv(Path(project_home) / ".env")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "FormulaDays.settings")

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

The `.env` load happens before Django reads `FormulaDays/settings.py`, so the live site receives the secret, host, and production settings.

## 6. Apply migrations and collect static files

In the Bash console, activate the environment and load the same `.env` values for management commands:

```bash
workon formuladays
cd ~/FormulaDays
set -a
source .env
set +a
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py check --deploy
```

If `check --deploy` reports a warning, read the warning and fix it before treating the site as production-ready. The command may show informational suggestions that depend on your domain and intended security policy.

`migrate` creates or updates the SQLite database at `/home/yourusername/FormulaDays/db.sqlite3`. The uploaded archive includes its existing SQLite file. If you want a fresh empty database instead of retaining the included development data, make a backup, remove or rename `db.sqlite3`, and then run `migrate`.

If you need a Django admin account, run:

```bash
python manage.py createsuperuser
```

## 7. Add static and uploaded-media mappings

In the Web tab's **Static files** section, add these mappings (replace `yourusername`):

| URL | Directory |
| --- | --- |
| `/static/` | `/home/yourusername/FormulaDays/staticfiles` |
| `/media/` | `/home/yourusername/FormulaDays/media` |

The first path matches `STATIC_ROOT` in `FormulaDays/settings.py`. The second serves profile photo uploads from `MEDIA_ROOT`. Keep both directories under your home folder so the files remain in your account's storage. Treat uploaded media as user data and make backups.

## 8. Reload and check the live app

1. Click **Reload** on the Web tab.
2. Open `https://yourusername.pythonanywhere.com/`.
3. Check the homepage, registration/login, profile photo upload, bookings, and T-shirt shop. Visit `/admin/` if you created a superuser.
4. If the site shows an error, open the **Error log** link on the Web tab first. Also confirm the WSGI project path, virtualenv path, `.env` spelling, hostname, and that the virtualenv uses the same Python version selected for the web app.

## Updating the site later

Upload changed files into `/home/yourusername/FormulaDays` (or pull from Git if you set up a repository). In a Bash console activate `formuladays`, run migrations when models changed, run `collectstatic --noinput` when static assets changed, and click **Reload** on the Web tab. Do not run Django's `runserver` as the public website process; PythonAnywhere serves the app through the Web tab and WSGI configuration.
