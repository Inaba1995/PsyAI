from django.urls import path
from . import views

urlpatterns = [
    path("start/", views.StartSessionView.as_view(), name="chat-start"),
    path("<int:session_id>/", views.ChatRoomView.as_view(), name="chat-room"),
    path("history/", views.HistoryView.as_view(), name="chat-history"),
]
