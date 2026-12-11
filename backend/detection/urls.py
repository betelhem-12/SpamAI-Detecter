from django.urls import path

from .views import detect, health, model_performance, model_status

urlpatterns = [
    path("health/", health, name="health"),
    path("model/status/", model_status, name="model_status"),
    path("model/performance/", model_performance, name="model_performance"),
    path("detect/", detect, name="detect"),
]
