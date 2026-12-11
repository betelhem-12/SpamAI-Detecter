from django.db import models


class DatasetUpload(models.Model):
    original_filename = models.CharField(max_length=255)
    stored_path = models.CharField(max_length=500)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    row_count = models.IntegerField(default=0)
    spam_count = models.IntegerField(default=0)
    legit_count = models.IntegerField(default=0)
    validation_ok = models.BooleanField(default=False)
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return self.original_filename
