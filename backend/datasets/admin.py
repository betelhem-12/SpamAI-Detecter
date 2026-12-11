from django.contrib import admin

from .models import DatasetUpload


@admin.register(DatasetUpload)
class DatasetUploadAdmin(admin.ModelAdmin):
    list_display = ("id", "original_filename", "row_count", "spam_count", "legit_count", "validation_ok", "uploaded_at")
    list_filter = ("validation_ok",)
