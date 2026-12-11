from django.urls import path

from .views import dataset_detail, dataset_list, dataset_upload, model_train

urlpatterns = [
    path("upload/", dataset_upload, name="dataset_upload"),
    path("", dataset_list, name="dataset_list"),
    path("<int:pk>/", dataset_detail, name="dataset_detail"),
    path("train/", model_train, name="dataset_train"),
]
