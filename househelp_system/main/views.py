
from django.shortcuts import render, redirect, get_object_or_404

from django.contrib.auth import logout
from django.contrib.auth.models import User
from django.contrib import messages
from .models import ManagerProfile, UserProfile, HouseHelpProfile, EmployerProfile, JobPosting, JobApplication, Review

from django.contrib import messages
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from .models import UserProfile, HouseHelpProfile, EmployerProfile, ManagerProfile
import re

def register(request, user_type):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']
        phone = request.POST['phone']
        address = request.POST['address']

        # Validate password match
        if password != confirm_password:
            messages.error(request, "❌ Passwords do not match!", extra_tags="danger")
            return redirect('register', user_type=user_type)

        # Check if username is taken
        if User.objects.filter(username=username).exists():
            messages.warning(request, "⚠️ Username is already taken. Try another one.", extra_tags="warning")
            return redirect('register', user_type=user_type)

        # Check if email is already registered
        if User.objects.filter(email=email).exists():
            messages.error(request, "📧 Email is already registered.", extra_tags="danger")
            return redirect('register', user_type=user_type)

        # Validate phone number format (07xxxxxxxx or 254xxxxxxxxx)
        phone_pattern = re.compile(r'^(?:254\d{9}|07\d{8})$')
        if not phone_pattern.match(phone):
            messages.warning(request, "📞 Invalid phone number! Use 07xxxxxxxx (10 digits) or 254xxxxxxxxx (12 digits).", extra_tags="warning")
            return redirect('register', user_type=user_type)

        # Enforce strong password
        if len(password) < 8 or not re.search(r'[A-Z]', password) or not re.search(r'\d', password):
            messages.error(request, "🔒 Password must be at least 8 characters long, include a number, and an uppercase letter.", extra_tags="danger")
            return redirect('register', user_type=user_type)

        # Create the user
        user = User.objects.create_user(username=username, email=email, password=password)
        profile = UserProfile.objects.create(user=user, phone=phone, address=address, user_type=user_type)

        # Handle different user types
        if user_type == 'househelp':
            HouseHelpProfile.objects.create(
                user_profile=profile,
                skills=request.POST['skills'],
                experience=int(request.POST['experience']),
                availability=request.POST['availability'],
                expected_salary=float(request.POST['expected_salary'])
            )
        elif user_type == 'employer':
            EmployerProfile.objects.create(user_profile=profile)
        elif user_type == 'manager':
            ManagerProfile.objects.create(user_profile=profile)

        messages.success(request, "✅ Registration successful! You can now log in.", extra_tags="success")
        return redirect('login')

    return render(request, 'main/register.html', {'user_type': user_type})


def about(request):
    return render(request, 'main/about.html')

def testimonials(request):
    return render(request, 'main/testimonials.html')



def home(request):
    return render(request, 'main/home.html')

def register_choice(request):
    return render(request, 'main/register_choice.html')


from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import JobPosting, UserProfile

@login_required
def post_job(request):
    if request.method == 'POST':
        try:
            user_profile = UserProfile.objects.get(user=request.user)

            # Validate required fields
            required_fields = ['location', 'contact', 'job_description', 'offered_salary']
            for field in required_fields:
                if not request.POST.get(field):
                    messages.error(request, f"❌ {field.replace('_', ' ').title()} is required!", extra_tags="danger")
                    return redirect('post_job')

            # Create job posting
            JobPosting.objects.create(
                employer=user_profile,
                location=request.POST['location'],
                contact=request.POST['contact'],
                job_description=request.POST['job_description'],
                offered_salary=request.POST['offered_salary']
            )

            messages.success(request, "✅ Job posted successfully!", extra_tags="success")


            return redirect('dashboard')

        except UserProfile.DoesNotExist:
            messages.error(request, "❌ You must have a valid employer profile to post a job.", extra_tags="danger")
            return redirect('post_job')

    return render(request, 'main/post_job.html')


@login_required
def apply_job(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    user_profile = UserProfile.objects.get(user=request.user)

    if user_profile.user_type != 'househelp':
        messages.error(request, "Only househelps can apply for jobs.")
        return redirect('dashboard')

    JobApplication.objects.create(job=job, househelp=user_profile)
    messages.success(request, "Job application submitted!")
    return redirect('dashboard')

@login_required
def manage_application(request, application_id, action):
    application = get_object_or_404(JobApplication, id=application_id)
    
    if action == 'accept':
        application.status = 'accepted'
    elif action == 'reject':
        application.status = 'rejected'
    
    application.save()
    return redirect('dashboard')



from django.contrib.auth import logout
from django.shortcuts import redirect

def user_logout(request):
    logout(request)
    return redirect('home')  # Redirect to home page after logout


@login_required
def view_applicants_list(request):
    user_profile = UserProfile.objects.get(user=request.user)

    if user_profile.user_type != 'employer':
        return redirect('dashboard')

    applications = JobApplication.objects.filter(job__employer=user_profile, status='pending')

    return render(request, 'main/applicants_list.html', {'applications': applications})


@login_required
def view_applicants(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    user_profile = UserProfile.objects.get(user=request.user)

    if job.employer != user_profile:
        messages.error(request, "You can only view applicants for your own jobs.")
        return redirect('dashboard')

    applications = JobApplication.objects.filter(job=job)

    return render(request, 'main/view_applicants.html', {'job': job, 'applications': applications})

@login_required
def view_application_status(request, application_id):
    application = get_object_or_404(JobApplication, id=application_id, househelp__user=request.user)
    
    # Mark the notification as seen
    if not application.seen:
        application.seen = True
        application.save()

    return render(request, 'main/application_status.html', {'application': application})


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import JobApplication, UserProfile, JobPosting

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from .models import JobApplication, UserProfile

@login_required
def view_applications(request):
    user_profile = get_object_or_404(UserProfile, user=request.user)

    if user_profile.user_type == 'employer':
        applications = JobApplication.objects.filter(job__employer=user_profile, status='accepted')
        return render(request, 'main/view_applicants.html', {'applications': applications})

    elif user_profile.user_type == 'househelp':
        applications = JobApplication.objects.filter(househelp=user_profile)
        return render(request, 'main/application_status.html', {'applications': applications})

    elif user_profile.user_type == 'manager':
        applications = JobApplication.objects.filter(status='pending')  # Manager sees only pending ones
        return render(request, 'main/manager_applications.html', {'applications': applications})

    return redirect('dashboard')



@login_required
def update_application_status(request, application_id, status):
    """
    Allows an employer to accept or reject a job application.
    """
    application = get_object_or_404(JobApplication, id=application_id)

    # Ensure that only the employer who posted the job can update it
    if application.job.employer.user != request.user:
        messages.error(request, "You are not authorized to update this application.")
        return redirect('dashboard')

    # Update status
    application.status = status
    application.save()
    
    messages.success(request, f"Application status updated to {status.capitalize()}!")
    return redirect('view_applications')


from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import UserProfile, JobPosting, JobApplication

@login_required
def dashboard(request):
    user_profile = get_object_or_404(UserProfile, user=request.user)

    # ✅ Employer Dashboard
    if user_profile.user_type == 'employer':
        job_postings = JobPosting.objects.filter(employer=user_profile)
        
        # Only count verified applications
        verified_applications = JobApplication.objects.filter(job__in=job_postings, status="verified")

        # Count verified applications for notification bell
        verified_applications_count = verified_applications.count()
        
        return render(request, 'main/employer_dashboard.html', {
            'job_postings': job_postings,    
            'verified_applications': verified_applications,  # ✅ Only verified applications
            'verified_applications_count': verified_applications_count,  # Pass count for UI updates

        })

    # ✅ Househelp Dashboard
    elif user_profile.user_type == 'househelp':
        approved_job_postings = JobPosting.objects.filter(is_approved=True)
        applications = JobApplication.objects.filter(househelp=user_profile)
        unseen_notifications = applications.filter(status='pending', seen=False).count()

        return render(request, 'main/househelp_dashboard.html', {
            'approved_job_postings': approved_job_postings,
            'applications': applications,
            'unseen_notifications': unseen_notifications,
        })

    elif user_profile.user_type == 'manager':
        pending_job_postings = JobPosting.objects.filter(is_approved=False)
        total_jobs = JobPosting.objects.count()
        total_applications = JobApplication.objects.count()
        
        # Filter applications by pending status
        pending_applications = JobApplication.objects.filter(status='pending')
        verified_applications = JobApplication.objects.filter(status='verified')

        return render(request, 'main/manager_dashboard.html', {
            'pending_job_postings': pending_job_postings,
            'total_jobs': total_jobs,
            'pending_approvals': pending_job_postings.count(),
            'total_applications': total_applications,
            'pending_applications': pending_applications,
            'verified_applications': verified_applications,  # ✅ Managers see all verified applications
        })

    # ✅ Default Fallback (if user type is unknown)
    return render(request, 'main/dashboard.html')  



@login_required
def verify_application(request, application_id):
    """ Manager verifies application, making it visible to employer """
    application = get_object_or_404(JobApplication, id=application_id)
    application.status = "verified"
    application.save()
    messages.success(request, "Application verified and sent to the employer.")
    return redirect("dashboard") 

@login_required
def reject_application(request, application_id):
    """ Manager rejects application, preventing it from reaching employer """
    application = get_object_or_404(JobApplication, id=application_id)
    application.status = "rejected"
    application.save()
    messages.error(request, "Application rejected.")
    return redirect("dashboard")


    


from django.shortcuts import render

def custom_404(request, exception):
    return render(request, '404.html', status=404)

from django.shortcuts import get_object_or_404
from django.contrib import messages

@login_required
def delete_job(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id, employer__user=request.user)

    if request.method == "POST":
        job.delete()
        messages.success(request, "Job posting deleted successfully.")
        return redirect('dashboard')

    return render(request, 'main/confirm_delete_job.html', {'job': job})


from django.shortcuts import get_object_or_404, redirect
from .models import JobPosting

def approve_job(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    job.is_approved = True  # Ensure 'is_approved' exists in JobPosting model
    job.save()
    return redirect('dashboard')



@login_required
def reject_job(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    job.delete()  # Remove the job posting if rejected
    messages.error(request, "Job has been rejected.")
    return redirect('dashboard')





from django.shortcuts import redirect
from django.contrib import messages
from .models import JobApplication

@login_required
def approve_application(request, application_id):
    application = get_object_or_404(JobApplication, id=application_id)
    
    if request.user.userprofile.user_type == 'manager':
        application.status = 'accepted'
        application.save()
        messages.success(request, "Application approved and sent to the employer.")
    
    return redirect('main/view_applications')

@login_required
def reject_application(request, application_id):
    application = get_object_or_404(JobApplication, id=application_id)
    
    if request.user.userprofile.user_type == 'manager':
        application.status = 'rejected'
        application.save()
        messages.error(request, "Application rejected.")
    
    return redirect('view_applications')


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import JobPosting, JobApplication, UserProfile, HouseHelpProfile

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import JobPosting, JobApplication, UserProfile

def apply_for_job(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    user_profile = get_object_or_404(UserProfile, user=request.user, user_type='househelp')  # ✅ Ensure only househelps apply

    # ✅ Prevent duplicate applications, checking against UserProfile
    if JobApplication.objects.filter(job=job, househelp=user_profile).exists():
        messages.warning(request, "You have already applied for this job.")
        return redirect("dashboard")

    if request.method == "POST":
        resume = request.FILES.get("resume")
        coverletter = request.FILES.get("coverletter")

        # ✅ Validate required file uploads
        if not resume or not coverletter:
            messages.error(request, "Both Resume and Cover Letter are required.")
            return redirect("apply_job", job_id=job_id)

        # ✅ Enforce PDF format
        allowed_extensions = ['.pdf']
        if not (resume.name.endswith(tuple(allowed_extensions)) and coverletter.name.endswith(tuple(allowed_extensions))):
            messages.error(request, "Only PDF files are allowed.")
            return redirect("apply_job", job_id=job_id)

        # ✅ Save the application with "pending" status for manager verification
        JobApplication.objects.create(
            job=job,
            househelp=user_profile,  # ✅ Stores UserProfile reference
            resume=resume,
            coverletter=coverletter,
            status='pending'  # ✅ Manager will review before forwarding to employer
        )

        messages.success(request, f"Application for '{job.job_description}' submitted successfully. Awaiting manager verification.")
        return redirect("dashboard")

    return render(request, "main/apply_job.html", {"job": job})



from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import JobPosting, JobApplication

@login_required
def view_verified_applicants(request, job_id):
    """Employers can only see applications marked as verified."""
    
    job = get_object_or_404(JobPosting, id=job_id)

    # ✅ Ensure only the employer who posted the job can view applicants
    if request.user.userprofile.user_type != 'employer' or job.employer != request.user.userprofile:
        messages.error(request, "You are not authorized to view this page.")
        return redirect("dashboard")

    # ✅ Get only "verified" applications with application details
    verified_applications = JobApplication.objects.filter(job=job, status="verified").select_related('househelp')

    return render(request, 'main/view_verified_applicants.html', {
        'job': job,
        'verified_applications': verified_applications
    })


from django.shortcuts import render, get_object_or_404
from .models import JobPosting

def job_detail(request, job_id):
    job = get_object_or_404(JobPosting, id=job_id)
    return render(request, 'main/job_detail.html', {'job': job})

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages

def login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, "Login successful!")
            return redirect("dashboard")  # Redirect to dashboard or home page
        else:
             messages.error(request, "Invalid username or password. Please try again.")
            
    return render(request, "main/login.html")












