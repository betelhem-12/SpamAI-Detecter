import os
import tempfile
from pathlib import Path

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from ml_engine.train import train_from_uci_path


class HealthTests(TestCase):
    def test_health(self):
        client = APIClient()
        resp = client.get("/api/health/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data.get("status"), "ok")


class DetectTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_detect_missing_message(self):
        resp = self.client.post("/api/detect/", {}, format="json")
        self.assertEqual(resp.status_code, 400)

    def test_detect_empty_message(self):
        resp = self.client.post("/api/detect/", {"message": "   "}, format="json")
        self.assertEqual(resp.status_code, 400)

    @override_settings(MODEL_ARTIFACT_DIR=tempfile.mkdtemp())
    def test_detect_no_model_returns_503(self):
        resp = self.client.post("/api/detect/", {"message": "hello"}, format="json")
        self.assertEqual(resp.status_code, 503)
        self.assertEqual(resp.data.get("code"), "MODEL_UNAVAILABLE")

    def test_detect_with_trained_model(self):
        # Create a tiny UCI-like dataset
        content = "ham\tHi how are you\nham\tSee you tomorrow\nham\tLet's meet for lunch\nspam\tFree prize claim now\nspam\tWin cash now click here\nspam\tCongratulations you won money\n"
        with tempfile.TemporaryDirectory() as td:
            data_path = Path(td) / "tiny.tsv"
            data_path.write_text(content, encoding="latin-1")
            models_dir = Path(td) / "models"
            models_dir.mkdir()
            with override_settings(MODEL_ARTIFACT_DIR=str(models_dir)):
                train_from_uci_path(str(data_path))
                resp = self.client.post("/api/detect/", {"message": "free prize now"}, format="json")
                self.assertEqual(resp.status_code, 200)
                self.assertIn(resp.data.get("label"), ("SPAM", "NOT_SPAM"))
                self.assertIn("spam_probability", resp.data)
                self.assertIn("legitimate_probability", resp.data)



class ModelStatusTests(TestCase):
    def test_model_status_no_model(self):
        client = APIClient()
        with tempfile.TemporaryDirectory() as td:
            with override_settings(MODEL_ARTIFACT_DIR=td):
                resp = client.get("/api/model/status/")
                self.assertEqual(resp.status_code, 200)
                self.assertFalse(resp.data.get("available"))


class AuthTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username="admin1", password="pass12345", is_staff=True, is_superuser=True)

    def test_token_auth(self):
        client = APIClient()
        resp = client.post("/api/auth/token/", {"username": "admin1", "password": "pass12345"}, format="json")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("token", resp.data)
        self.assertTrue(len(resp.data["token"]) > 0)
