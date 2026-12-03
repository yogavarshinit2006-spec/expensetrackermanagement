from calendar import monthrange
from datetime import date
from decimal import Decimal

from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from reports.models import Transaction

from .forms import BudgetForm, BudgetMonthFilterForm
from .models import Budget


def _dashboard_month_form(request):
    today = timezone.localdate()
    initial_month = date(today.year, today.month, 1)
    data = request.GET.copy()
    if not data:
        data['month'] = initial_month.strftime('%Y-%m')
    form = BudgetMonthFilterForm(data)
    if form.is_valid():
        return form, form.cleaned_data['month']
    return form, initial_month


def dashboard(request):
    month_form, month = _dashboard_month_form(request)
    month_end = date(month.year, month.month, monthrange(month.year, month.month)[1])
    budgets = list(Budget.objects.filter(month=month))
    spending = Transaction.objects.filter(
        kind=Transaction.Kind.EXPENSE,
        date__gte=month,
        date__lte=month_end,
        category__in=[budget.category for budget in budgets],
    ).values('category').annotate(total=Sum('amount'))
    spending_by_category = {
        row['category']: row['total'] for row in spending
    }

    for budget in budgets:
        budget.spent = spending_by_category.get(budget.category, Decimal('0.00'))
        budget.remaining = budget.amount - budget.spent
        budget.progress = budget.spent / budget.amount * 100
        budget.progress_width = min(Decimal('100'), budget.progress)
        if budget.spent > budget.amount:
            budget.status = 'Over budget'
            budget.status_class = 'over'
        elif budget.progress >= 80:
            budget.status = 'Near limit'
            budget.status_class = 'near'
        else:
            budget.status = 'On track'
            budget.status_class = 'on-track'

    total_budget = sum((budget.amount for budget in budgets), Decimal('0.00'))
    total_spent = sum((budget.spent for budget in budgets), Decimal('0.00'))
    return render(request, 'budgets/dashboard.html', {
        'month_form': month_form,
        'month': month,
        'budgets': budgets,
        'total_budget': total_budget,
        'total_spent': total_spent,
        'total_remaining': total_budget - total_spent,
        'over_budget_count': sum(budget.spent > budget.amount for budget in budgets),
    })


def budget_create(request):
    form = BudgetForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        budget = form.save()
        return redirect(f"{reverse('budgets:dashboard')}?month={budget.month:%Y-%m}")
    return render(request, 'budgets/budget_form.html', {
        'form': form,
        'page_title': 'Create a budget',
        'submit_label': 'Save budget',
    })


def budget_update(request, pk):
    budget = get_object_or_404(Budget, pk=pk)
    form = BudgetForm(request.POST or None, instance=budget)
    if request.method == 'POST' and form.is_valid():
        budget = form.save()
        return redirect(f"{reverse('budgets:dashboard')}?month={budget.month:%Y-%m}")
    return render(request, 'budgets/budget_form.html', {
        'form': form,
        'page_title': 'Edit budget',
        'submit_label': 'Save changes',
    })


def budget_delete(request, pk):
    budget = get_object_or_404(Budget, pk=pk)
    if request.method == 'POST':
        month = budget.month
        budget.delete()
        return redirect(f"{reverse('budgets:dashboard')}?month={month:%Y-%m}")
    return render(request, 'budgets/confirm_delete.html', {'budget': budget})
