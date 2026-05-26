import json
import logging
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.utils import timezone

from .models import Session, Message
from .gpt_service import get_gpt_response

logger = logging.getLogger(__name__)


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]
        if not self.user.is_authenticated:
            await self.close()
            return

        self.session_id = self.scope["url_route"]["kwargs"]["session_id"]

        try:
            self.session = await database_sync_to_async(Session.objects.get)(
                id=self.session_id, user=self.user, is_active=True
            )
        except Session.DoesNotExist:
            await self.close()
            return

        await self.accept()

    async def disconnect(self, close_code):
        pass

    async def receive(self, text_data):
        data = json.loads(text_data)
        content = data.get("content", "").strip()
        if not content:
            return

        session = await database_sync_to_async(Session.objects.get)(id=self.session_id)

        # Check limits
        if session.is_free:
            max_msgs = __import__("django.conf").settings.FREE_SESSION_MESSAGES
            if session.message_count >= max_msgs:
                await self.send(text_data=json.dumps({
                    "type": "limit_reached",
                    "message": "You've reached the free session limit. Please subscribe to continue.",
                }))
                return

        # Save user message
        await database_sync_to_async(Message.objects.create)(
            session=session, role="user", content=content
        )

        # Get history for GPT
        messages_qs = await database_sync_to_async(list)(
            Message.objects.filter(session=session).order_by("created_at")
        )
        history = [{"role": m.role, "content": m.content} for m in messages_qs]

        # Get AI response
        reply = await database_sync_to_async(get_gpt_response)(history)

        # Save AI response
        await database_sync_to_async(Message.objects.create)(
            session=session, role="assistant", content=reply
        )

        # Update message count
        session.message_count = await database_sync_to_async(
            Message.objects.filter(session=session).count
        )()
        await database_sync_to_async(session.save)(update_fields=["message_count"])

        # Send response
        await self.send(text_data=json.dumps({
            "type": "message",
            "role": "assistant",
            "content": reply,
        }))
