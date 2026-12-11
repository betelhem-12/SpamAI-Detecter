from django.contrib import admin

from .models import PredictionRecord


@admin.register(PredictionRecord)
class PredictionRecordAdmin(admin.ModelAdmin):
    list_display = ("id", "label", "spam_probability", "model_version", "created_at")
    list_filter = ("label", "channel")
    search_fields = ("message_text",)
