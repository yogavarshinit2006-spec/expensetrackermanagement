from datetime import date
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Transaction


class ReportViewsTests(TestCase):
    def setUp(self):
        today = timezone.localdate()
        self.income = Transaction.objects.create(
            kind=Transaction.Kind.INCOME,
            description='Monthly pay',
            category='Salary',
            amount=Decimal('3000.00'),
            date=date(today.year, today.month, 1),
        )
        self.expense = Transaction.objects.create(
            kind=Transaction.Kind.EXPENSE,
            description='Weekly groceries',
            category='Food',
            amount=Decimal('125.50'),
            date=today,
        )

    def test_dashboard_summarizes_transactions_without_login(self):
        response = self.client.get(reverse('reports:dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '$3,000.00')
        self.assertContains(response, '$125.50')
        self.assertContains(response, 'Weekly groceries')

    def test_transaction_list_can_filter_by_kind(self):
        response = self.client.get(
            reverse('reports:transactions'), {'kind': 'expense', 'period': 'all'}
        )

        self.assertContains(response, 'Weekly groceries')
        self.assertNotContains(response, 'Monthly pay')

    def test_csv_export_uses_active_filters_and_has_download_header(self):
        response = self.client.get(
            reverse('reports:export_csv'), {'kind': 'income', 'period': 'all'}
        )

        self.assertEqual(response['Content-Type'], 'text/csv; charset=utf-8')
        self.assertIn('attachment;', response['Content-Disposition'])
        self.assertContains(response, 'Monthly pay')
        self.assertNotContains(response, 'Weekly groceries')

    def test_transactions_can_be_created_and_deleted(self):
        response = self.client.post(reverse('reports:transaction_create'), {
            'kind': 'expense',
            'description': 'Bus pass',
            'category': 'Transport',
            'amount': '45.00',
            'date': timezone.localdate().isoformat(),
        })

        created = Transaction.objects.get(description='Bus pass')
        self.assertRedirects(response, reverse('reports:transactions'))
        response = self.client.post(
            reverse('reports:transaction_delete', args=[created.pk])
        )
        self.assertRedirects(response, reverse('reports:transactions'))
        self.assertFalse(Transaction.objects.filter(pk=created.pk).exists())

    def test_reversed_date_range_is_reported_as_invalid(self):
        response = self.client.get(reverse('reports:dashboard'), {
            'period': 'custom',
            'date_from': '2026-12-10',
            'date_to': '2026-12-01',
        })

        self.assertContains(response, 'end date must be on or after the start date')
