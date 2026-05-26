import json
import stripe
from django.conf import settings
from django.shortcuts import render, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from datetime import timedelta

from .models import Transaction

stripe.api_key = settings.STRIPE_SECRET_KEY


class PricingView(View):
    template_name = "payments/pricing.html"

    def get(self, request):
        context = {
            "weekly_price": settings.SUBSCRIPTION_PRICE_WEEKLY,
            "monthly_price": settings.SUBSCRIPTION_PRICE_MONTHLY,
            "minute_price": settings.MINUTE_PRICE,
            "free_minutes": settings.FREE_SESSION_MINUTES,
            "stripe_key": settings.STRIPE_PUBLISHABLE_KEY,
        }
        return render(request, self.template_name, context)


class CreateCheckoutView(LoginRequiredMixin, View):
    def post(self, request):
        plan = request.POST.get("plan", "monthly")
        user = request.user

        if plan == "weekly":
            price = settings.SUBSCRIPTION_PRICE_WEEKLY
            minutes = 0
        elif plan == "monthly":
            price = settings.SUBSCRIPTION_PRICE_MONTHLY
            minutes = 0
        elif plan == "minutes_30":
            price = settings.MINUTE_PRICE * 30
            minutes = 30
        elif plan == "minutes_60":
            price = settings.MINUTE_PRICE * 60
            minutes = 60
        else:
            messages.error(request, "Invalid plan.")
            return redirect("pricing")

        if settings.STRIPE_SECRET_KEY and settings.STRIPE_SECRET_KEY.startswith("sk_test_"):
            try:
                checkout = stripe.checkout.Session.create(
                    payment_method_types=["card"],
                    line_items=[{
                        "price_data": {
                            "currency": "usd",
                            "product_data": {"name": f"PsyAI — {plan}"},
                            "unit_amount": price,
                        },
                        "quantity": 1,
                    }],
                    mode="subscription" if plan in ("weekly", "monthly") else "payment",
                    success_url=request.build_absolute_uri("/payments/success/") + f"?session_id={{CHECKOUT_SESSION_ID}}",
                    cancel_url=request.build_absolute_uri("/payments/cancel/"),
                    metadata={"plan": plan, "user_id": user.id},
                )

                Transaction.objects.create(
                    user=user,
                    amount=price,
                    plan=plan.replace("minutes_", "minutes"),
                    status="pending",
                    stripe_id=checkout.id,
                    minutes_added=minutes,
                )

                return redirect(checkout.url, code=303)
            except Exception as e:
                messages.error(request, f"Payment error: {e}")
                return redirect("pricing")

        # Mock mode (no Stripe configured)
        txn = Transaction.objects.create(
            user=user,
            amount=price,
            plan=plan.replace("minutes_", "minutes"),
            status="completed",
            minutes_added=minutes,
        )
        _activate_plan(user, txn)
        messages.success(request, "Payment successful! (mock mode)")
        return redirect("profile")

    @csrf_exempt
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)


def _activate_plan(user, txn):
    if txn.plan == "weekly":
        user.is_subscribed = True
        user.subscription_end = timezone.now() + timedelta(days=7)
    elif txn.plan == "monthly":
        user.is_subscribed = True
        user.subscription_end = timezone.now() + timedelta(days=30)
    elif txn.plan == "minutes":
        user.total_minutes += txn.minutes_added
    user.save()


class SuccessView(LoginRequiredMixin, View):
    def get(self, request):
        session_id = request.GET.get("session_id")
        if session_id:
            try:
                checkout = stripe.checkout.Session.retrieve(session_id)
                txn = Transaction.objects.filter(stripe_id=session_id).first()
                if txn and txn.status == "pending":
                    txn.status = "completed"
                    txn.save()
                    _activate_plan(request.user, txn)
            except Exception:
                pass
        messages.success(request, "Payment successful! Welcome to PsyAI.")
        return redirect("profile")


class CancelView(View):
    def get(self, request):
        messages.info(request, "Payment was cancelled.")
        return redirect("pricing")


@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get("HTTP_STRIPE_SIGNATURE", "")
    try:
        event = stripe.Webhook.construct_event(payload, sig_header, settings.STRIPE_WEBHOOK_SECRET)
    except (ValueError, stripe.error.SignatureVerificationError):
        return JsonResponse({"error": "Invalid signature"}, status=400)

    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        txn = Transaction.objects.filter(stripe_id=session["id"]).first()
        if txn:
            txn.status = "completed"
            txn.save()
            from accounts.models import User
            user = User.objects.get(id=session["metadata"]["user_id"])
            _activate_plan(user, txn)

    return JsonResponse({"status": "ok"})
