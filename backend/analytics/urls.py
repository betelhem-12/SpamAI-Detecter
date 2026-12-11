from django.urls import path

from .views import dashboard, trends, trends_export_csv

urlpatterns = [
    path("", dashboard, name="dashboard"),
    path("trends/", trends, name="trends"),
    path("trends/export/", trends_export_csv, name="trends_export"),
]
