# payments/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("donate/", views.donate_view, name="donate"),
    path("buy-ticket/", views.buy_ticket_view, name="buy_ticket"),
    path("status/<uuid:pk>/", views.payment_status_view, name="payment_status"),
]
