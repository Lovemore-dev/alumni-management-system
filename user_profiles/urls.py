from django.urls import path
from . import views

app_name = "user_profiles"

urlpatterns = [
    path("",views.profile_dashboard, name="dashboard"),
    path("<int:user_id>", views.profile_detail, name="detail"),
]
