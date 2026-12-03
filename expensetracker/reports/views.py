import csv
from datetime import date, timedelta
from decimal import Decimal

from django.db.models import Count, Sum
from django.db.models.functions import TruncMonth
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import ReportFilterForm, TransactionForm
from .models import Transaction


def _filtered_transactions(request):
    today = timezone.localdate()
    categories = Transaction.objects.order_by('category').values_list(
        'category', flat=True
    ).distinct()
    data = request.GET.copy()
    if not data:
        data['period'] = 'this_month'
    form = ReportFilterForm(
        data,
        categories=categories,
        initial={'period': 'this_month'},
    )
    transactions = Transaction.objects.all()

    if form.is_valid():
        filters = form.cleaned_data
        period = filters.get('period') or 'this_month'
        date_from = filters.get('date_from')
        date_to = filters.get('date_to')

        if period == 'this_month':
            date_from = date(today.year, today.month, 1)
            date_to = today
        elif period == 'last_month':
            last_month_end = date(today.year, today.month, 1) - timedelta(days=1)
            date_from = date(last_month_end.year, last_month_end.month, 1)
            date_to = last_month_end
        elif period == 'this_year':
            date_from = date(today.year, 1, 1)
            date_to = today
        elif period == 'all':
            date_from = date_to = None

        if date_from:
            transactions = transactions.filter(date__gte=date_from)
        if date_to:
            transactions = transactions.filter(date__lte=date_to)
        if filters.get('kind'):
            transactions = transactions.filter(kind=filters['kind'])
        if filters.get('category'):
            transactions = transactions.filter(category=filters['category'])
    else:
        date_from = date_to = None
        transactions = transactions.none()

    return form, transactions, date_from, date_to


def dashboard(request):
    form, transactions, date_from, date_to = _filtered_transactions(request)
    summary = transactions.aggregate(count=Count('id'))
    income = transactions.filter(kind=Transaction.Kind.INCOME).aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')
    expenses = transactions.filter(kind=Transaction.Kind.EXPENSE).aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')
    net = income - expenses
    savings_rate = (net / income * 100) if income else Decimal('0')

    monthly_rows = transactions.annotate(month=TruncMonth('date')).values(
        'month', 'kind'
    ).annotate(total=Sum('amount')).order_by('month')
    monthly = {}
    for row in monthly_rows:
        month = row['month']
        monthly.setdefault(month, {'income': Decimal('0'), 'expense': Decimal('0')})
        monthly[month][row['kind']] = row['total']
    chart_maximum = max(
        (
            max(values['income'], values['expense'])
            for values in monthly.values()
        ),
        default=Decimal('1'),
    )
    if chart_maximum < 1:
        chart_maximum = Decimal('1')

    categories = transactions.values('category', 'kind').annotate(
        total=Sum('amount')
    ).order_by('-total')
    expenses_by_category = [
        row for row in categories if row['kind'] == Transaction.Kind.EXPENSE
    ][:5]
    largest_category = max(
        (row['total'] for row in expenses_by_category), default=Decimal('0')
    )

    context = {
        'filter_form': form,
        'income': income,
        'expenses': expenses,
        'net': net,
        'savings_rate': savings_rate,
        'savings_progress': min(Decimal('100'), max(Decimal('0'), savings_rate)),
        'transaction_count': summary['count'],
        'monthly': [
            {
                'label': month.strftime('%b'),
                'income': values['income'],
                'expense': values['expense'],
                'income_height': values['income'] / chart_maximum * 100,
                'expense_height': values['expense'] / chart_maximum * 100,
            }
            for month, values in monthly.items()
        ],
        'expense_categories': [
            {
                **row,
                'width': (
                    row['total'] / largest_category * 100
                    if largest_category else 0
                ),
            }
            for row in expenses_by_category
        ],
        'recent_transactions': transactions[:7],
        'date_from': date_from,
        'date_to': date_to,
    }
    return render(request, 'reports/dashboard.html', context)


def transaction_list(request):
    form, transactions, date_from, date_to = _filtered_transactions(request)
    return render(request, 'reports/transactions.html', {
        'filter_form': form,
        'transactions': transactions,
        'date_from': date_from,
        'date_to': date_to,
    })


def transaction_create(request):
    form = TransactionForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('reports:transactions')
    return render(request, 'reports/entry_form.html', {
        'form': form,
        'page_title': 'Add a transaction',
        'submit_label': 'Save transaction',
    })


def transaction_update(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk)
    form = TransactionForm(request.POST or None, instance=transaction)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('reports:transactions')
    return render(request, 'reports/entry_form.html', {
        'form': form,
        'page_title': 'Edit transaction',
        'submit_label': 'Save changes',
    })


def transaction_delete(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk)
    if request.method == 'POST':
        transaction.delete()
        return redirect('reports:transactions')
    return render(request, 'reports/confirm_delete.html', {
        'transaction': transaction,
    })


def export_csv(request):
    _, transactions, _, _ = _filtered_transactions(request)
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="expense-report.csv"'
    response.write('\ufeff')
    writer = csv.writer(response)
    writer.writerow(('Date', 'Type', 'Description', 'Category', 'Amount'))
    for transaction in transactions:
        writer.writerow((
            transaction.date.isoformat(),
            transaction.get_kind_display(),
            transaction.description,
            transaction.category,
            transaction.amount,
        ))
    return response
