from django.test import TestCase
from django.urls import reverse


class AnalysisDashboardTests(TestCase):
    def test_dashboard_is_available_without_login(self):
        response = self.client.get(reverse('analysis:dashboard'))

        self.assertEqual(response.status_code, 200)

    def test_dashboard_shows_empty_states_without_financial_records(self):
        response = self.client.get(reverse('analysis:dashboard'))
        self.assertContains(response, 'No financial data yet')
        self.assertContains(response, 'Expenses, income, and budget data')
