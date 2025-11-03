from django.contrib import admin
from django.utils import timezone
from .models import SuccessStory, Testimonial, ModerationStatus


@admin.action(description='Approve selected success stories')
def approve_success_stories(modeladmin, request, queryset):
    for obj in queryset:
        obj.approve(request.user)

@admin.action(description='Reject selected success stories')
def reject_success_stories(modeladmin, request, queryset):
    for obj in queryset:
        obj.reject(request.user)

@admin.register(SuccessStory)
class SuccessStoryAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'status', 'featured', 'submitted_at', 'published_at')
    list_filter = ('status', 'featured', 'submitted_at', 'published_at')
    search_fields = ('title', 'summary', 'body', 'user__username', 'user__first_name', 'user__last_name')
    actions = [approve_success_stories, reject_success_stories]
    readonly_fields = ('submitted_at', 'reviewed_by', 'reviewed_at', 'published_at')

@admin.action(description='Approve selected testimonials')
def approve_testimonials(modeladmin, request, queryset):
    for obj in queryset:
        obj.approve(request.user)

@admin.action(description='Reject selected testimonials')
def reject_testimonials(modeladmin, request, queryset):
    for obj in queryset:
        obj.reject(request.user)

@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ('author_name', 'affiliation', 'status', 'featured', 'submitted_at', 'published_at')
    list_filter = ('status', 'featured', 'submitted_at', 'published_at')
    search_fields = ('author_name', 'affiliation', 'quote')
    actions = [approve_testimonials, reject_testimonials]
    readonly_fields = ('submitted_at', 'reviewed_by', 'reviewed_at', 'published_at')
