from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    CustomUser, 
    AlumnusProfile, 
    StudentProfile, 
    WorkHistory,
    Job,
    JobApplication,
    Category,
)
from django.http import HttpResponse
import csv

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'first_name', 'last_name', 'email', 'role', 'get_program', 'get_year')
    list_filter = ('role', 'alumnus_profile__program', 'alumnus_profile__graduation_year',
                   'student_profile__program', 'student_profile__enrollment_year')
    search_fields = ('username', 'first_name', 'last_name', 'email')
    actions = ['export_as_csv']

    def get_program(self, obj):
        if obj.is_alumni() and hasattr(obj, 'alumnus_profile'):
            return obj.alumnus_profile.program
        elif obj.is_student() and hasattr(obj, 'student_profile'):
            return obj.student_profile.program
        return "-"
    get_program.short_description = 'Program'

    def get_year(self, obj):
        if obj.is_alumni() and hasattr(obj, 'alumnus_profile'):
            return obj.alumnus_profile.graduation_year
        elif obj.is_student() and hasattr(obj, 'student_profile'):
            return obj.student_profile.enrollment_year
        return "-"
    get_year.short_description = 'Year'

    def export_as_csv(self, request, queryset):
        """Export selected users to CSV."""
        field_names = ['username', 'first_name', 'last_name', 'email', 'role', 'program', 'year']

        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename=users.csv'
        writer = csv.writer(response)
        writer.writerow(field_names)

        for obj in queryset:
            writer.writerow([
                obj.username,
                obj.first_name,
                obj.last_name,
                obj.email,
                obj.role,
                self.get_program(obj),
                self.get_year(obj)
            ])
        return response

    export_as_csv.short_description = "Export Selected to CSV"

@admin.register(AlumnusProfile)
class AlumnusProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'graduation_year', 'program')
    search_fields = ('user__username', 'program')
    list_filter = ('graduation_year',)

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'enrollment_year', 'program')
    search_fields = ('user__username', 'program')
    list_filter = ('enrollment_year',)

@admin.register(WorkHistory)
class WorkHistoryAdmin(admin.ModelAdmin):
    list_display = ('alumnus', 'company_name', 'position', 'start_date', 'end_date')
    search_fields = ('alumnus__user__username', 'company_name', 'position')
    list_filter = ('alumnus__graduation_year', 'start_date', 'end_date')
    raw_id_fields = ('alumnus',)

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'company',
        'location',
        'status',
        'application_deadline',
        'created_at',
        'created_by',
    )
    search_fields = ('title', 'company')
    list_filter = ('status', 'created_at', 'category')

@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ('job', 
                    'applicant', 
                    'status',
                    'applied_at'
                    )
    #wrap in a list or tuple (note trailing comma for a 1-element tuple)
    list_filter = ('status',)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
    
