from django.db import models
from django.contrib.auth.models import User
from django.core.validators import FileExtensionValidator

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    user_type = models.CharField(max_length=10, choices=[('employer', 'Employer'), ('househelp', 'House Help')])
    id_number = models.CharField(max_length=20, unique=True, null=True, blank=True)
    id_document = models.FileField(
        upload_to='id_documents/',
        validators=[
            FileExtensionValidator(allowed_extensions=['pdf', 'jpg', 'jpeg', 'png'])
        ],
        null=True,
        blank=True
    )
    id_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} - {self.user_type}"

    class Meta:
        permissions = [
            ("can_verify_ids", "Can verify user identification documents"),
        ]


class EmployerProfile(models.Model):
    user_profile = models.OneToOneField(UserProfile, on_delete=models.CASCADE)
    company_name = models.CharField(max_length=255, blank=True, null=True)
    
    def __str__(self):
        return f"{self.user_profile.user.username}'s Employer Profile"


class ManagerProfile(models.Model):
    user_profile = models.OneToOneField(UserProfile, on_delete=models.CASCADE)
    company_name = models.CharField(max_length=255, blank=True, null=True)
    
    def __str__(self):
        return f"{self.user_profile.user.username}'s Manager Profile"    


class HouseHelpProfile(models.Model):
    user_profile = models.OneToOneField(UserProfile, on_delete=models.CASCADE, related_name="househelpprofile")
    skills = models.TextField()
    experience = models.IntegerField(default=0)
    coverletter = models.FileField(upload_to='coverletter/', null=True, blank=True)
    resume = models.FileField(upload_to='resumes/', null=True, blank=True)
    availability = models.CharField(max_length=20, choices=[
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time')
    ])
    expected_salary = models.DecimalField(max_digits=10, decimal_places=2)
    
    def __str__(self):
        return f"{self.user_profile.user.username}'s House Help Profile"


class JobPosting(models.Model):
    employer = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name="job_postings")
    location = models.TextField()
    contact = models.CharField(max_length=15)
    job_description = models.TextField()
    offered_salary = models.DecimalField(max_digits=10, decimal_places=2)
    posted_at = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=False)
    approved_by = models.ForeignKey(ManagerProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name="approved_jobs")

    def __str__(self):
        return f"Job by {self.employer.user.username} - {self.job_description[:30]}"


class JobApplication(models.Model):
    job = models.ForeignKey(JobPosting, on_delete=models.CASCADE, related_name="applications")
    househelp = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name="applications")
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected')
    ], default='pending')
    coverletter = models.FileField(upload_to='coverletter/', null=True, blank=True)
    resume = models.FileField(upload_to='resumes/', null=True, blank=True)
    applied_at = models.DateTimeField(auto_now_add=True)
    seen = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.househelp.user.username} applied for {self.job.job_description[:30]}"


class Review(models.Model):
    employer = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name="reviews_given")
    househelp = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name="reviews_received")
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    review_text = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.employer.user.username} rated {self.househelp.user.username}"


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    seen = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)


class IDVerification(models.Model):
    VERIFICATION_STATUS = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ]
    
    user_profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='verifications')
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=10, choices=VERIFICATION_STATUS, default='pending')
    comments = models.TextField(blank=True)
    verified_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"ID Verification for {self.user_profile.user.username} - {self.status}"