from django.urls import path
from . import views

app_name = 'mentors'

urlpatterns = [
    path('', views.index, name='index'), #smart landing
    path('register/', views.become_mentor, name='register'),
    path('directory/', views.mentor_directory, name='mentor_directory'),
    path('dashboard/', views.mentor_dashboard, name='mentor_dashboard'),
    path('request/<int:mentor_id>/', views.request_mentorship, name='mentor_request'),
    path('request/<int:request_id>/update/', views.update_request_status, name='update_request_status'),
    path('mentorship/', views.mentorship_page, name='mentorship_page'),
    path("add-expertise/", views.add_expertise, name="add_expertise"),
    path("toggle-availability/", views.toggle_availability, name="toggle_availability"),

]
