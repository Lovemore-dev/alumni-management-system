from django.urls import path
from . import views
from .views import EnterPhoneNumberView, EventDetailView

app_name = "events"

urlpatterns = [
    path('', views.EventListView.as_view(), name='list'),
    path('create/', views.EventCreateView.as_view(), name='create'),
    path('<int:pk>/', EventDetailView.as_view(), name='detail'),   # 👈 NEW detail route
    path('<int:pk>/join/', views.JoinEventView.as_view(), name='join'),
    path("<int:pk>/download/", views.download_ticket, name="download_ticket"),
    path('ticket/<int:ticket_id>/phone/', EnterPhoneNumberView.as_view(), name='enter_phone'),
    path("payments/status/<str:reference_id>/", views.payment_status, name="payment_status"),

]
