from django.urls import path
from . import views

app_name = "messaging"

urlpatterns = [
    path('new/', views.new_conversation, name='new_conversation'),
    path('', views.inbox, name="inbox"),
    path('mentorship/<int:request_id>/', views.mentorship_chat, name='mentorship_chat'),
    path('chat/<int:user_id>/', views.chat_history, name="chat_history"),
    path('send/<int:user_id>/', views.send_message, name="send_message"),
    path("mentorship/<int:req_id>/messages/", views.fetch_messages, name="fetch_messages"),
]
