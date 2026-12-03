# Reports application

The reports app provides an unauthenticated finance dashboard, date/type/category filters, transaction management, and CSV export. It currently stores income and expense rows in the app's `Transaction` model so it is usable before the other project modules are available. When those modules are ready, replace the report queries with adapters to their models or a shared transaction service.

## Run locally

From the `expensetracker` directory:

```powershell
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. Add transactions from the dashboard or manage them at `/admin/`.

SQLite is used by default. To use MySQL, set `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`, and optionally `MYSQL_HOST`/`MYSQL_PORT` before running Django, and install `mysqlclient` in the environment. The reports app does not create authentication or login pages.
