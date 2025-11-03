from django.contrib import admin
from .models import Message

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'recipient', 'short_content', 'timestamp', 'read')
    list_filter = ('read', 'timestamp')
    search_fields = ('content', 'sender__username', 'recipient__username')
    ordering = ('-timestamp',)

    def short_content(self, obj):
        return (obj.content[:50] + "...") if len(obj.content) > 50 else obj.content
    short_content.short_description = "Message"
