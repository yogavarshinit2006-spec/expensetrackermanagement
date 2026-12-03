# Expense tracker

The `expense` Django app provides an open, shared expense dashboard, transaction CRUD, category/month/search filters, pagination, and CSV export.

## Run locally

From `expensetracker`:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `/` directly; no sign-in is required for the expense tracker. All expenses are shared with anyone who can access the app, so use it only on a trusted local or private network. The staff-only administration dashboard is at `/admin-panel/`; sign in with a staff account created using `createsuperuser`. Django's built-in administration at `/admin/` provides user and expense management.

SQLite is used by default for local development. For MySQL, create a database with `utf8mb4`, set `DB_ENGINE=mysql` and configure `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_HOST`, and `MYSQL_PORT`, then run migrations. `mysqlclient` is included in `requirements.txt`.
