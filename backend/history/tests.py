from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from .models import PredictionRecord


class HistoryTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        PredictionRecord.objects.create(
            message_text="hello world",
            label="NOT_SPAM",
            spam_probability=0.1,
            legitimate_probability=0.9,
            model_version="vtest",
        )
        PredictionRecord.objects.create(
            message_text="win free money",
            label="SPAM",
            spam_probability=0.99,
            legitimate_probability=0.01,
            model_version="vtest",
        )

    def test_list_history(self):
        resp = self.client.get("/api/history/")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("results", resp.data)

    def test_filter_by_label(self):
        resp = self.client.get("/api/history/?label=SPAM")
        self.assertEqual(resp.status_code, 200)
        for item in resp.data.get("results", []):
            self.assertEqual(item["label"], "SPAM")

    def test_delete_requires_admin(self):
        rec = PredictionRecord.objects.first()
        resp = self.client.delete(f"/api/history/{rec.id}/delete/")
        self.assertIn(resp.status_code, (401, 403))
