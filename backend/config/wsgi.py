"""
WSGI config for SpamGuard-AI backend.
"""
import os
from pathlib import Path

from dotenv import load_dotenv
from django.core.wsgi import get_wsgi_application

backend_dir = Path(__file__).resolve().parent.parent
load_dotenv(backend_dir / ".env")

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

application = get_wsgi_application()
