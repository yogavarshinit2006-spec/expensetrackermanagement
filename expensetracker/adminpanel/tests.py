from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from expense.models import Expense


class AdminDashboardTests(TestCase):
    def setUp(self):
        self.user_model = get_user_model()
        self.staff = self.user_model.objects.create_superuser(
            username='site-admin',
            email='admin@example.com',
            password='test-password',
        )
        self.client.force_login(self.staff)

    def test_staff_dashboard_shows_administration_metrics(self):
        Expense.objects.create(
            title='Office supplies',
            amount=Decimal('120.00'),
            category=Expense.Category.OTHER,
            date=date.today(),
        )
        response = self.client.get(reverse('adminpanel:dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['expense_count'], 1)
        self.assertEqual(response.context['total_spent'], Decimal('120.00'))
        self.assertEqual(response.context['user_count'], 1)
        self.assertContains(response, 'Monthly spending')

    def test_dashboard_redirects_anonymous_visitors_to_admin_login(self):
        self.client.logout()
        response = self.client.get(reverse('adminpanel:dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/admin/login/', response['Location'])

    def test_dashboard_rejects_non_staff_users(self):
        regular_user = self.user_model.objects.create_user(
            username='regular',
            password='test-password',
        )
        self.client.force_login(regular_user)
        response = self.client.get(reverse('adminpanel:dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/admin/login/', response['Location'])
