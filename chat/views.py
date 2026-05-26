from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.contrib import messages as msg
from django.utils import timezone

from .models import Session
from accounts.models import User


class StartSessionView(LoginRequiredMixin, View):
    def get(self, request):
        user = request.user
        if not user.can_chat:
            msg.error(request, "You've used your free session. Please subscribe to continue.")
            return redirect("profile")

        is_free = not user.free_session_used
        if is_free:
            user.use_free_session()

        session = Session.objects.create(user=user, is_free=is_free)
        return redirect("chat-room", session_id=session.id)


class ChatRoomView(LoginRequiredMixin, View):
    template_name = "chat/room.html"

    def get(self, request, session_id):
        session = get_object_or_404(Session, id=session_id, user=request.user)
        return render(request, self.template_name, {
            "session": session,
            "user": request.user,
        })


class HistoryView(LoginRequiredMixin, View):
    template_name = "chat/history.html"

    def get(self, request):
        sessions = Session.objects.filter(user=request.user)[:20]
        return render(request, self.template_name, {"sessions": sessions})
