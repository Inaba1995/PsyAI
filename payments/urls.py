from django.urls import path
from . import views

urlpatterns = [
    path("pricing/", views.PricingView.as_view(), name="pricing"),
    path("create-checkout/", views.CreateCheckoutView.as_view(), name="create-checkout"),
    path("success/", views.SuccessView.as_view(), name="payment-success"),
    path("cancel/", views.CancelView.as_view(), name="payment-cancel"),
    path("webhook/", views.stripe_webhook, name="stripe-webhook"),
]
