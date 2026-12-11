from django.db import models


class PredictionRecord(models.Model):
    LABEL_CHOICES = [
        ("SPAM", "SPAM"),
        ("NOT_SPAM", "NOT_SPAM"),
    ]

    message_text = models.TextField()
    label = models.CharField(max_length=16, choices=LABEL_CHOICES)
    spam_probability = models.FloatField()
    legitimate_probability = models.FloatField()
    model_version = models.CharField(max_length=128, blank=True, default="")
    channel = models.CharField(max_length=32, default="text")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.label} ({self.created_at.isoformat()})"
