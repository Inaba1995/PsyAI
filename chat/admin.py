from django.contrib import admin
from .models import Session, Message


class MessageInline(admin.TabularInline):
    model = Message
    extra = 0


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "is_free", "message_count", "is_active", "started_at"]
    inlines = [MessageInline]
