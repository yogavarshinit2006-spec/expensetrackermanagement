from datetime import date
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from .models import Expense


class ExpenseViewsTests(TestCase):
    def create_expense(self, **values):
        defaults = {
            'title': 'Lunch',
            'amount': Decimal('18.50'),
            'category': Expense.Category.FOOD,
            'date': date.today(),
        }
        defaults.update(values)
        return Expense.objects.create(**defaults)

    def test_dashboard_is_open_without_sign_in(self):
        response = self.client.get(reverse('expense:dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_dashboard_shows_current_month_totals(self):
        self.create_expense(amount=Decimal('18.50'))
        response = self.client.get(reverse('expense:dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['month_total'], Decimal('18.50'))
        self.assertContains(response, 'Spending by category')

    def test_create_does_not_require_sign_in(self):
        response = self.client.post(reverse('expense:create'), {
            'title': 'Train ticket',
            'amount': '42.00',
            'category': Expense.Category.TRANSPORT,
            'date': '2026-03-14',
            'merchant': 'Metro',
            'payment_method': Expense.PaymentMethod.CARD,
            'notes': '',
        })
        self.assertRedirects(response, reverse('expense:list'))
        self.assertTrue(Expense.objects.filter(title='Train ticket').exists())

    def test_expense_can_be_edited_and_deleted_without_sign_in(self):
        expense = self.create_expense(title='Shared')
        self.assertEqual(self.client.get(reverse('expense:update', args=[expense.pk])).status_code, 200)
        response = self.client.post(reverse('expense:delete', args=[expense.pk]))
        self.assertRedirects(response, reverse('expense:list'))
        self.assertFalse(Expense.objects.filter(pk=expense.pk).exists())

    def test_search_filter_and_csv_export(self):
        self.create_expense(title='Coffee', merchant='Corner cafe')
        self.create_expense(title='Train', category=Expense.Category.TRANSPORT)
        response = self.client.get(reverse('expense:list'), {'q': 'cafe', 'category': Expense.Category.FOOD})
        self.assertEqual(response.context['count'], 1)
        csv_response = self.client.get(reverse('expense:export'), {'q': 'cafe'})
        self.assertEqual(csv_response['Content-Type'], 'text/csv; charset=utf-8')
        self.assertIn(b'Coffee', csv_response.content)
        self.assertNotIn(b'Train', csv_response.content)

    def test_csv_export_escapes_spreadsheet_formulas(self):
        self.create_expense(title='=1+1')
        response = self.client.get(reverse('expense:export'))
        self.assertIn(b"'=1+1", response.content)
