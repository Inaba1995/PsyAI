from django.db import models
from django.conf import settings


class Transaction(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("completed", "Completed"),
        ("failed", "Failed"),
        ("refunded", "Refunded"),
    ]
    PLAN_CHOICES = [
        ("weekly", "Weekly"),
        ("monthly", "Monthly"),
        ("minutes", "Minutes"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    amount = models.IntegerField(help_text="Amount in cents")
    currency = models.CharField(max_length=3, default="usd")
    plan = models.CharField(max_length=10, choices=PLAN_CHOICES)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")
    stripe_id = models.CharField(max_length=200, blank=True)
    minutes_added = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.plan} — {self.amount}c ({self.status})"
