from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static  # Import this for serving media files

urlpatterns = [
    path('', views.home, name='home'),
    path('register-choice/', views.register_choice, name='register_choice'),
    path('register/<str:user_type>/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='main/login.html'), name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('approve_job/<int:job_id>/', views.approve_job, name='approve_job'),
    path('delete-job/<int:job_id>/', views.delete_job, name='delete_job'),
    path('post-job/', views.post_job, name='post_job'),  # Added job posting functionality
    path('apply-job/<int:job_id>/', views.apply_for_job, name='apply_job'),
    path('view-applicants/<int:job_id>/', views.view_applicants, name='view_applicants'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('view-verified-applicants/<int:job_id>/', views.view_verified_applicants, name='view_verified_applicants'),
    path('job/<int:job_id>/', views.job_detail, name='job_detail'),
    path('about/', views.about, name='about'),
    path('testimonials/', views.testimonials, name='testimonials'),

    
    
    path('apply-job/<int:job_id>/', views.apply_job, name='apply_job'),
    path('reject-job/<int:job_id>/', views.reject_job, name='reject_job'),
    path('verify-application/<int:application_id>/', views.verify_application, name='verify_application'),
    path('reject-application/<int:application_id>/', views.reject_application, name='reject_application'),
    path('update-application/<int:application_id>/<str:status>/', views.update_application_status, name='update_application_status'),
    path('view-applications/', views.view_applications, name='view_applications'),
    path('application_status/<int:application_id>/', views.view_application_status, name='application_status'),
    path('view-applicants/', views.view_applicants_list, name='view_applicants_list'),
    path('manage-application/<int:application_id>/<str:action>/', views.manage_application, name='manage_application'),

   
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)




