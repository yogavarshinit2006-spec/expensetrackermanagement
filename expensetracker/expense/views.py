import csv
from datetime import date
from decimal import Decimal

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import ExpenseForm
from .models import Expense


def _safe_csv_cell(value):
    value = str(value)
    return "'" + value if value.startswith(('=', '+', '-', '@', '\t', '\r')) else value


def _filtered_expenses(request):
    expenses = Expense.objects.all()
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '')
    month = request.GET.get('month', '')
    if query:
        expenses = expenses.filter(title__icontains=query) | expenses.filter(merchant__icontains=query)
    valid_categories = {value for value, _ in Expense.Category.choices}
    if category in valid_categories:
        expenses = expenses.filter(category=category)
    if month:
        try:
            parsed_month = date.fromisoformat(f'{month}-01')
        except ValueError:
            pass
        else:
            expenses = expenses.filter(date__year=parsed_month.year, date__month=parsed_month.month)
    return expenses, query, category, month


def dashboard(request):
    today = timezone.localdate()
    current_month = Expense.objects.filter(
        date__year=today.year,
        date__month=today.month,
    )
    month_total = current_month.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    total_spent = Expense.objects.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    categories = current_month.values('category').annotate(total=Sum('amount')).order_by('-total')
    category_labels = dict(Expense.Category.choices)
    category_totals = [
        {
            'name': category_labels.get(item['category'], item['category']),
            'total': item['total'],
            'percent': int(item['total'] * 100 / month_total) if month_total else 0,
        }
        for item in categories
    ]
    recent_expenses = Expense.objects.all()[:6]
    return render(request, 'expense/dashboard.html', {
        'month_total': month_total,
        'total_spent': total_spent,
        'month_count': current_month.count(),
        'category_totals': category_totals,
        'top_category': category_totals[0] if category_totals else None,
        'recent_expenses': recent_expenses,
        'today': today,
    })


def expense_list(request):
    expenses, query, category, month = _filtered_expenses(request)
    totals = expenses.aggregate(total=Sum('amount'), count=Count('id'))
    page_obj = Paginator(expenses, 10).get_page(request.GET.get('page'))
    return render(request, 'expense/expense_list.html', {
        'expenses': page_obj,
        'page_obj': page_obj,
        'total': totals['total'] or Decimal('0.00'),
        'count': totals['count'],
        'query': query,
        'selected_category': category,
        'selected_month': month,
        'categories': Expense.Category.choices,
    })


def expense_create(request):
    form = ExpenseForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Expense added successfully.')
        return redirect('expense:list')
    return render(request, 'expense/expense_form.html', {'form': form, 'page_title': 'Add an expense'})


def expense_update(request, pk):
    expense = get_object_or_404(Expense, pk=pk)
    form = ExpenseForm(request.POST or None, instance=expense)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Expense updated successfully.')
        return redirect('expense:list')
    return render(request, 'expense/expense_form.html', {
        'form': form,
        'expense': expense,
        'page_title': 'Edit expense',
    })


@require_POST
def expense_delete(request, pk):
    expense = get_object_or_404(Expense, pk=pk)
    expense.delete()
    messages.success(request, 'Expense deleted.')
    return redirect('expense:list')


def expense_export(request):
    expenses, _, _, _ = _filtered_expenses(request)
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="expenses.csv"'
    writer = csv.writer(response)
    writer.writerow(['Date', 'Title', 'Category', 'Merchant', 'Payment method', 'Amount', 'Notes'])
    for expense in expenses:
        writer.writerow([
            expense.date.isoformat(),
            _safe_csv_cell(expense.title),
            _safe_csv_cell(expense.get_category_display()),
            _safe_csv_cell(expense.merchant),
            _safe_csv_cell(expense.get_payment_method_display()),
            expense.amount,
            _safe_csv_cell(expense.notes),
        ])
    return response
