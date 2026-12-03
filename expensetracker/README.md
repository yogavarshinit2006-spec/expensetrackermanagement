# Expense Tracker — User application

The `users` Django app provides account registration, sign-out, a protected dashboard, editable personal profiles, password changes, and password reset emails. Sign-in is handled by the shared authentication app at `/accounts/login/`.

## Setup

Install dependencies and apply migrations:

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

By default, the project uses the included SQLite database for local development and tests. To use MySQL, set `DB_ENGINE=mysql` and configure `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT` in the environment before running Django commands. The MySQL database must exist before applying migrations.

Password reset emails use Django's console email backend by default, so reset links appear in the development server output. Configure `EMAIL_BACKEND` and the standard `EMAIL_*` settings for a production mail service.

Visit `/register/` to create an account. Sign in through `/accounts/login/`; `/` is the authenticated dashboard, and `/admin/` remains available for staff administration.