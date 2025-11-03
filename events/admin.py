from django.contrib import admin
from .models import Event, Ticket

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display =('title', 'start_time', 'end_time', 'location','capacity','created_by')
    list_filter =('start_time', 'location')
    search_fields =('title', 'description')

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display =('event', 'user', 'joined_at')
    list_filter =('joined_at',)
    search_fields =('event_title', 'user_username')
