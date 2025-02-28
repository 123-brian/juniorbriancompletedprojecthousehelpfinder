from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import (
    UserProfile, EmployerProfile, ManagerProfile, HouseHelpProfile,
    JobPosting, JobApplication, Review
)

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'user_type')
    search_fields = ('user__username', 'phone', 'user_type')

@admin.register(EmployerProfile)
class EmployerProfileAdmin(admin.ModelAdmin):
    list_display = ('user_profile', 'company_name')
    search_fields = ('user_profile__user__username', 'company_name')

@admin.register(ManagerProfile)
class ManagerProfileAdmin(admin.ModelAdmin):
    list_display = ('user_profile', 'company_name')
    search_fields = ('user_profile__user__username', 'company_name')

@admin.register(HouseHelpProfile)
class HouseHelpProfileAdmin(admin.ModelAdmin):
    list_display = ('user_profile', 'experience', 'availability', 'expected_salary')
    search_fields = ('user_profile__user__username',)
    list_filter = ('availability',)

@admin.register(JobPosting)
class JobPostingAdmin(admin.ModelAdmin):
    list_display = ('employer', 'job_description', 'offered_salary', 'is_approved', 'posted_at')
    search_fields = ('employer__user__username', 'job_description')
    list_filter = ('is_approved', 'posted_at')
    actions = ['approve_jobs']

    def approve_jobs(self, request, queryset):
        queryset.update(is_approved=True)
    approve_jobs.short_description = "Approve selected job postings"

@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ('job', 'househelp', 'status', 'applied_at', 'seen')
    search_fields = ('job__job_description', 'househelp__user_profile__user__username')
    list_filter = ('status', 'seen')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('employer', 'househelp', 'rating', 'created_at')
    search_fields = ('employer__user__username', 'househelp__user__username')
    list_filter = ('rating',)

