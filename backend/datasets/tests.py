from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient


class DatasetsAuthTests(TestCase):
    def test_upload_requires_admin(self):
        client = APIClient()
        resp = client.post("/api/datasets/upload/")
        self.assertIn(resp.status_code, (401, 403))

    def test_list_requires_admin(self):
        client = APIClient()
        resp = client.get("/api/datasets/")
        self.assertIn(resp.status_code, (401, 403))

    def test_train_requires_admin(self):
        client = APIClient()
        resp = client.post("/api/datasets/train/", {}, format="json")
        self.assertIn(resp.status_code, (401, 403))
