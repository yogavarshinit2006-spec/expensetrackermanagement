from datetime import date
from decimal import Decimal

from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import get_user_model
from django.db.models import Count, Sum
from django.shortcuts import render
from django.utils import timezone

from expense.models import Expense


def _monthly_spending(today):
    first_month_index = today.year * 12 + today.month - 1 - 5
    months = []
    for offset in range(6):
        year, month_index = divmod(first_month_index + offset, 12)
        month = month_index + 1
        start = date(year, month, 1)
        end = date(year + (month == 12), 1 if month == 12 else month + 1, 1)
        total = Expense.objects.filter(date__gte=start, date__lt=end).aggregate(total=Sum('amount'))['total']
        months.append({'label': start.strftime('%b'), 'total': total or Decimal('0.00')})

    max_total = max((item['total'] for item in months), default=Decimal('0.00'))
    for item in months:
        item['percent'] = int(item['total'] * 100 / max_total) if max_total else 0
    return months


@staff_member_required
def dashboard(request):
    today = timezone.localdate()
    current_month = Expense.objects.filter(date__year=today.year, date__month=today.month)
    all_expenses = Expense.objects.all()
    total_spent = all_expenses.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    month_total = current_month.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    categories = all_expenses.values('category').annotate(
        total=Sum('amount'),
        count=Count('id'),
    ).order_by('-total')
    category_labels = dict(Expense.Category.choices)
    category_totals = [
        {
            'name': category_labels.get(item['category'], item['category']),
            'total': item['total'],
            'count': item['count'],
            'percent': int(item['total'] * 100 / total_spent) if total_spent else 0,
        }
        for item in categories
    ]
    user_model = get_user_model()
    return render(request, 'adminpanel/dashboard.html', {
        'today': today,
        'expense_count': all_expenses.count(),
        'total_spent': total_spent,
        'month_total': month_total,
        'month_count': current_month.count(),
        'user_count': user_model._default_manager.count(),
        'active_user_count': user_model._default_manager.filter(is_active=True).count(),
        'category_totals': category_totals,
        'top_category': category_totals[0] if category_totals else None,
        'monthly_spending': _monthly_spending(today),
        'recent_expenses': all_expenses[:7],
    })
