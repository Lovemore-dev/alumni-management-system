from django.contrib import admin
from .models import MentorProfile, ExpertiseArea, MentorRequest

@admin.register(ExpertiseArea)
class ExpertiseAreaAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(MentorProfile)
class MentorProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'available', 'created_at')
    list_filter = ('available', 'created_at')
    search_fields = ('user__username', 'user__email', 'bio')
    raw_id_fields = ('user',)
    filter_horizontal = ('expertise',)

@admin.register(MentorRequest)
class MentorRequestAdmin(admin.ModelAdmin):
    def mentor_user(self, obj):
        return obj.mentor.user.username
    mentor_user.short_description = "Mentor"

    list_display = ('student', 'mentor_user', 'status', 'submitted_at')
    list_filter = ('status',)
    search_fields = ('user__username',)

