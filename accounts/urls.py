from django.urls import path
from . import views
from .views import (
    AlumnusProfileUpdateView,
    AlumnusProfileCreateView,
    StudentProfileUpdateView,
    StudentProfileCreateView,
    ProfileDetailView,
    MyProfileView,
    JobListView,
    JobCreateView,
    JobDetailView,
    JobApplicationCreateView,
   )



app_name = 'accounts'

urlpatterns = [
    #Authentication
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    #Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    #create-Profile views
    path('profile/create/student/', StudentProfileCreateView.as_view(), name='create_student_profile'),
    path('profile/create/alumni/', AlumnusProfileCreateView.as_view(), name='create_alumni_profile'),

    #Profile views
    path('profile/<int:pk>/', ProfileDetailView.as_view(), name='profile_detail'),
    path('my-profile/', MyProfileView.as_view(), name='my_profile'),
    
    #Update Profile views
    path('profile/edit/student/', StudentProfileUpdateView.as_view(), name='edit_student_profile'),
    path('profile/edit/alumni/', AlumnusProfileUpdateView.as_view(), name='edit_alumni_profile'),

    #Job board routes
    path('jobs/', JobListView.as_view(), name='job_list'),
    path('jobs/new/', JobCreateView.as_view(), name='job_create'),
    path('jobs/new/', JobCreateView.as_view(), name='job_post'),   # ← alias
    path('jobs/<int:pk>/', JobDetailView.as_view(), name='job_detail'),
    path('jobs/<int:pk>/apply/', JobApplicationCreateView.as_view(), name='job_apply'),
]