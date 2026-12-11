"""
ASGI config for SpamGuard-AI backend.
"""
import os
from pathlib import Path

from dotenv import load_dotenv
from django.core.asgi import get_asgi_application

backend_dir = Path(__file__).resolve().parent.parent
load_dotenv(backend_dir / ".env")

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

application = get_asgi_application()
