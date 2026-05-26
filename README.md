# PsyAI — AI-Powered Psychological Counseling Platform

PsyAI is a Django web platform offering AI-driven psychological support: empathetic GPT-based chat therapy, emotional image analysis, and subscription/payment management.

## Features

- **AI Chat Therapy** — GPT-powered empathetic conversations (via ProxyAPI)
- **Real-time Chat** — WebSocket-based (Django Channels) messaging
- **Image Analysis** — Upload drawings for AI emotional analysis
- **Free Trial** — 5-min session for new users
- **Paid Plans** — Weekly/monthly subscriptions & pay-per-minute
- **Admin Panel** — Manage users, sessions, transactions

## Quick Start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # edit PROXYAPI_KEY, STRIPE keys
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

For WebSocket support, use daphne instead of runserver:
```bash
daphne config.asgi:application -p 8000
```

Open http://127.0.0.1:8000

## Project Structure

```
psyai/
├── config/           # Django settings, ASGI, WSGI, URLs
├── accounts/         # Custom User model (balance, subscription)
├── chat/             # Chat sessions, messages, WebSocket consumer
│   ├── consumers.py  # Async WebSocket handler
│   ├── gpt_service.py # ProxyAPI GPT integration
│   └── routing.py    # WebSocket routing
├── analysis/         # Image upload & AI emotional analysis
├── payments/         # Stripe integration, pricing, transactions
├── templates/        # Django templates (Bootstrap 5)
└── manage.py
```

## API / Services

| Service | Details |
|---|---|
| Chat AI | ProxyAPI GPT-4o with therapy-oriented system prompt |
| WebSocket | `ws://host/ws/chat/<session_id>/` |
| Payments | Stripe (or mock mode if no keys configured) |
| Image Analysis | Local classifier (mock for MVP) |

## License

MIT — NeuroBalance Labs
