from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import JobApplication


class ApplicationFilteringTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username='jobseeker')
        for company, role, status in [
            ('Acme', 'Data Intern', 'applied'),
            ('Acme Labs', 'Designer', 'interview'),
            ('Beacon', 'Python Developer', 'interview'),
        ]:
            JobApplication.objects.create(
                user=cls.user, company=company, role=role, status=status,
                applied_date=date(2026, 11, 1),
            )

    def test_dashboard_and_api_filter_the_same_results(self):
        self.client.force_login(self.user)
        cases = [
            ({}, {'Acme', 'Acme Labs', 'Beacon'}),
            ({'q': '  ACME  ', 'status': 'interview'}, {'Acme Labs'}),
            ({'q': 'python'}, {'Beacon'}),
            ({'status': 'unknown'}, {'Acme', 'Acme Labs', 'Beacon'}),
        ]
        for params, expected in cases:
            with self.subTest(params=params):
                dashboard = self.client.get(reverse('dashboard'), params)
                api = self.client.get('/api/applications/', params)
                self.assertEqual(dashboard.status_code, 200)
                self.assertEqual(api.status_code, 200)
                self.assertEqual(
                    {job.company for job in dashboard.context['applications']}, expected,
                )
                self.assertEqual(
                    {job['company'] for job in api.json()['results']}, expected,
                )
