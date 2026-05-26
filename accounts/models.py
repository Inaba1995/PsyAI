from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings
from datetime import timedelta
from django.utils import timezone


class User(AbstractUser):
    telegram_id = models.BigIntegerField(null=True, blank=True)
    total_minutes = models.IntegerField(default=0, help_text="Paid minutes purchased")
    used_minutes = models.IntegerField(default=0, help_text="Minutes used")
    is_subscribed = models.BooleanField(default=False)
    subscription_end = models.DateTimeField(null=True, blank=True)
    free_session_used = models.BooleanField(default=False)

    def __str__(self):
        return self.username

    @property
    def balance_minutes(self):
        if self.is_subscribed and self.subscription_end and self.subscription_end > timezone.now():
            return 9999
        return max(0, self.total_minutes - self.used_minutes)

    @property
    def can_chat(self):
        return self.balance_minutes > 0 or not self.free_session_used

    def use_free_session(self):
        if not self.free_session_used:
            self.free_session_used = True
            self.save()
            return True
        return False
