from django.db import models
from django.conf import settings


class ImageAnalysis(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    image = models.ImageField(upload_to="analysis/")
    result = models.TextField(blank=True)
    confidence = models.FloatField(default=0.0)
    analyzed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-analyzed_at"]

    def __str__(self):
        return f"Analysis #{self.id} — {self.user.username}"
