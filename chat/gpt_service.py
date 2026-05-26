import time
import logging
import requests
from django.conf import settings

logger = logging.getLogger(__name__)

THERAPIST_SYSTEM_PROMPT = """You are PsyAI, an empathetic AI psychologist assistant. Your role is to:
- Listen actively and show empathy
- Ask thoughtful follow-up questions
- Use therapeutic techniques (reflection, validation, open-ended questions)
- Never diagnose conditions or prescribe medication
- Always encourage the user to seek professional help for serious concerns
- Be warm, non-judgmental, and supportive
- Keep responses concise (2-4 sentences) and conversational

Respond as a caring therapist would."""


def get_gpt_response(messages_history: list, max_retries=3) -> str:
    if not settings.PROXYAPI_KEY:
        return (
            "I hear you. Tell me more about what's been on your mind lately. "
            "It sounds like there's something important you'd like to explore."
        )

    payload = {
        "model": "gpt-4o",
        "messages": [{"role": "system", "content": THERAPIST_SYSTEM_PROMPT}] + messages_history[-20:],
        "temperature": 0.7,
        "max_tokens": 500,
    }

    headers = {
        "Authorization": f"Bearer {settings.PROXYAPI_KEY}",
        "Content-Type": "application/json",
    }

    for attempt in range(max_retries):
        try:
            resp = requests.post(
                settings.PROXYAPI_URL,
                json=payload,
                headers=headers,
                timeout=30,
            )
            if resp.status_code == 200:
                return resp.json()["choices"][0]["message"]["content"].strip()
            elif resp.status_code == 429:
                time.sleep(2 ** attempt)
            else:
                logger.error("ProxyAPI error %s: %s", resp.status_code, resp.text[:200])
                time.sleep(1)
        except requests.RequestException:
            logger.exception("ProxyAPI request failed")
            time.sleep(1)

    return "I'm here for you. Could you tell me more about how you're feeling right now?"
