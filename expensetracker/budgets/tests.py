from datetime import date, timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from reports.models import Transaction

from .models import Budget


class BudgetViewsTests(TestCase):
    def setUp(self):
        today = timezone.localdate()
        self.month = date(today.year, today.month, 1)
        self.budget = Budget.objects.create(
            category='Food',
            month=self.month,
            amount=Decimal('300.00'),
        )
        Transaction.objects.create(
            kind=Transaction.Kind.EXPENSE,
            description='Groceries',
            category='Food',
            amount=Decimal('125.50'),
            date=today,
        )
        Transaction.objects.create(
            kind=Transaction.Kind.INCOME,
            description='Refund',
            category='Food',
            amount=Decimal('20.00'),
            date=today,
        )
        Transaction.objects.create(
            kind=Transaction.Kind.EXPENSE,
            description='Last month groceries',
            category='Food',
            amount=Decimal('50.00'),
            date=self.month - timedelta(days=1),
        )

    def test_dashboard_counts_only_matching_month_expenses_without_login(self):
        response = self.client.get(reverse('budgets:dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '$125.50')
        self.assertContains(response, '$174.50')
        self.assertContains(response, 'On track')

    def test_budget_can_be_created_with_month_normalized_and_edited(self):
        response = self.client.post(reverse('budgets:budget_create'), {
            'category': 'Transport',
            'month': self.month.strftime('%Y-%m'),
            'amount': '90.00',
        })

        created = Budget.objects.get(category='Transport')
        self.assertEqual(created.month.day, 1)
        self.assertRedirects(
            response,
            f"{reverse('budgets:dashboard')}?month={self.month:%Y-%m}",
        )
        response = self.client.post(
            reverse('budgets:budget_update', args=[created.pk]),
            {'category': 'Travel', 'month': self.month.strftime('%Y-%m'), 'amount': '100.00'},
        )
        self.assertRedirects(
            response,
            f"{reverse('budgets:dashboard')}?month={self.month:%Y-%m}",
        )
        created.refresh_from_db()
        self.assertEqual(created.category, 'Travel')
        self.assertEqual(created.amount, Decimal('100.00'))

    def test_same_category_cannot_have_duplicate_budget_for_month(self):
        response = self.client.post(reverse('budgets:budget_create'), {
            'category': 'Food',
            'month': self.month.strftime('%Y-%m'),
            'amount': '400.00',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'already exists')
        self.assertEqual(Budget.objects.filter(category='Food', month=self.month).count(), 1)

    def test_dashboard_marks_an_overspent_category(self):
        self.budget.amount = Decimal('100.00')
        self.budget.save()

        response = self.client.get(reverse('budgets:dashboard'))

        self.assertContains(response, 'Over budget')
        self.assertContains(response, 'over')

    def test_budget_can_be_deleted(self):
        response = self.client.post(
            reverse('budgets:budget_delete', args=[self.budget.pk])
        )

        self.assertRedirects(
            response,
            f"{reverse('budgets:dashboard')}?month={self.month:%Y-%m}",
        )
        self.assertFalse(Budget.objects.filter(pk=self.budget.pk).exists())
