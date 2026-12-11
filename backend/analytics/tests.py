from django.test import TestCase
from rest_framework.test import APIClient

from history.models import PredictionRecord


class DashboardTests(TestCase):
    def test_dashboard_empty(self):
        client = APIClient()
        resp = client.get("/api/dashboard/")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("totals", resp.data)

    def test_dashboard_with_data(self):
        PredictionRecord.objects.create(
            message_text="hi",
            label="NOT_SPAM",
            spam_probability=0.2,
            legitimate_probability=0.8,
            model_version="v1",
        )
        client = APIClient()
        resp = client.get("/api/dashboard/")
        self.assertEqual(resp.status_code, 200)
        self.assertGreaterEqual(resp.data["totals"]["total_messages"], 1)
