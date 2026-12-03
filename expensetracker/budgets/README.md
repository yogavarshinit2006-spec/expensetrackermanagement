# Budget application

The `budgets` Django app provides a monthly budget dashboard, category-level spending progress, and create, edit, and delete workflows. Spending is calculated from expense transactions in the `reports` app with the same category and calendar month. Budget pages are available without signing in at `/budget/`.

Apply migrations before starting the project:

```powershell
python manage.py migrate
python manage.py runserver
```

Budget categories should use the same category names as expense transactions so that actual spending is matched to its budget.
