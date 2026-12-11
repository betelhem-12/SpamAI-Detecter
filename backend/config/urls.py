"""
URL configuration for SpamGuard-AI backend.
"""
from django.contrib import admin
from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    path("api/auth/token/", obtain_auth_token, name="api_token_auth"),
    path("api/", include("detection.urls")),
    path("api/history/", include("history.urls")),
    path("api/dashboard/", include("analytics.urls")),
    path("api/datasets/", include("datasets.urls")),
]
