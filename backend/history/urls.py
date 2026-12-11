from django.urls import path

from .views import history_clear, history_delete, history_detail, history_list

urlpatterns = [
    path("", history_list, name="history_list"),
    path("clear/", history_clear, name="history_clear"),
    path("<int:pk>/", history_detail, name="history_detail"),
    path("<int:pk>/delete/", history_delete, name="history_delete"),
]
