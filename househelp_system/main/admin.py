from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import (
    UserProfile, EmployerProfile, ManagerProfile, HouseHelpProfile,
    JobPosting, JobApplication, Review, Notification, IDVerification
)

class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'
    fk_name = 'user'
    readonly_fields = ('id_verified',)
    fieldsets = (
        (None, {'fields': ('user_type', 'phone', 'address')}),
        ('ID Verification', {
            'fields': ('id_number', 'id_document', 'id_verified'),
            'description': 'User identification information'
        }),
    )

class CustomUserAdmin(UserAdmin):
    inlines = (UserProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_user_type', 'is_staff')
    list_select_related = ('userprofile',)

    def get_user_type(self, instance):
        return instance.userprofile.get_user_type_display()
    get_user_type.short_description = 'User Type'

    def get_inline_instances(self, request, obj=None):
        if not obj:
            return list()
        return super().get_inline_instances(request, obj)

admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

@admin.register(EmployerProfile)
class EmployerProfileAdmin(admin.ModelAdmin):
    list_display = ('user_profile', 'company_name')
    search_fields = ('user_profile__user__username', 'company_name')
    raw_id_fields = ('user_profile',)

@admin.register(ManagerProfile)
class ManagerProfileAdmin(admin.ModelAdmin):
    list_display = ('user_profile', 'company_name')
    search_fields = ('user_profile__user__username', 'company_name')
    raw_id_fields = ('user_profile',)

@admin.register(HouseHelpProfile)
class HouseHelpProfileAdmin(admin.ModelAdmin):
    list_display = ('user_profile', 'experience', 'availability', 'expected_salary')
    list_filter = ('availability',)
    search_fields = ('user_profile__user__username', 'skills')
    raw_id_fields = ('user_profile',)

@admin.register(JobPosting)
class JobPostingAdmin(admin.ModelAdmin):
    list_display = ('employer', 'location', 'offered_salary', 'posted_at', 'is_approved')
    list_filter = ('is_approved', 'posted_at')
    search_fields = ('employer__user__username', 'job_description')
    raw_id_fields = ('employer', 'approved_by')
    actions = ['approve_jobs']

    def approve_jobs(self, request, queryset):
        updated = queryset.update(is_approved=True)
        self.message_user(request, f"{updated} job postings were approved.")
    approve_jobs.short_description = "Approve selected jobs"

@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ('job', 'househelp', 'status', 'applied_at', 'seen')
    list_filter = ('status', 'seen', 'applied_at')
    search_fields = ('job__job_description', 'househelp__user__username')
    raw_id_fields = ('job', 'househelp')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('employer', 'househelp', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('employer__user__username', 'househelp__user__username')
    raw_id_fields = ('employer', 'househelp')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'message', 'seen', 'created_at')
    list_filter = ('seen', 'created_at')
    search_fields = ('user__username', 'message')
    raw_id_fields = ('user',)

@admin.register(IDVerification)
class IDVerificationAdmin(admin.ModelAdmin):
    list_display = ('user_profile', 'status', 'verified_by', 'verified_at')
    list_filter = ('status', 'verified_at')
    search_fields = ('user_profile__user__username',)
    raw_id_fields = ('user_profile', 'verified_by')
    readonly_fields = ('verified_at', 'updated_at')
    actions = ['approve_verifications', 'reject_verifications']

    def approve_verifications(self, request, queryset):
        for verification in queryset:
            verification.status = 'approved'
            verification.verified_by = request.user
            verification.user_profile.id_verified = True
            verification.user_profile.save()
            verification.save()
        self.message_user(request, f"{queryset.count()} ID verifications approved.")
    approve_verifications.short_description = "Approve selected verifications"

    def reject_verifications(self, request, queryset):
        for verification in queryset:
            verification.status = 'rejected'
            verification.verified_by = request.user
            verification.user_profile.id_verified = False
            verification.user_profile.save()
            verification.save()
        self.message_user(request, f"{queryset.count()} ID verifications rejected.")
    reject_verifications.short_description = "Reject selected verifications"

    def save_model(self, request, obj, form, change):
        if 'status' in form.changed_data:
            obj.verified_by = request.user
            obj.user_profile.id_verified = obj.status == 'approved'
            obj.user_profile.save()
        super().save_model(request, obj, form, change)