from django.urls import path
from . import views

app_name = 'stories'
urlpatterns = [
    path('submit/', views.submit_success_story, name='submit_success_story'),
    path('thanks/', views.success_story_thanks, name='success_story_thanks'),
    path('', views.success_story_list, name='success_story_list'),
    path('<int:pk>/',views.story_detail, name= 'story_detail'),
]
