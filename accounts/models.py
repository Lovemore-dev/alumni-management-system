from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.urls import reverse
from PIL import Image

class CustomUser(AbstractUser):
    STUDENT = 'student'
    ALUMNI = 'alumni'
    ADMIN = 'admin'

    ROLE_CHOICES = [
        (STUDENT, 'Student'),
        (ALUMNI, 'Alumni'),
        (ADMIN, 'Admin'),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=STUDENT,
        help_text='Designates the role of the user.'
    )

    def is_student(self):
        return self.role == self.STUDENT
    
    def is_alumni(self):
        return self.role == self.ALUMNI
    
    def is_admin(self):
        return self.role == self.ADMIN
    
   
class AlumnusProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,related_name='alumnus_profile')
    graduation_year = models.PositiveIntegerField()
    program = models.CharField(max_length=100)
    profile_image = models.ImageField(upload_to='profiles/alumni/', blank=True, null=True)

    #target dimensions for profile image
    MAX_WIDTH = 300
    MAX_HEIGHT = 300

    def save(self, *args, **kwargs):
        #First, save the original image
        super().save(*args, **kwargs)

        #If there is a profile image, resize it
        if self.profile_image:
            img_path = self.profile_image.path
            img = Image.open(img_path)

            #Choose the LANCZOS filter (high-quality downsampling)
            try:
                resample = Image.Resampling.LANCZOS
            except AttributeError:
                resample = Image.LANCZOS

            #Resize the image while maintaining aspect ratio
            img.thumbnail((self.MAX_WIDTH, self.MAX_HEIGHT), resample=resample)

            #Save the resized image
            img.save(img_path)
            
    def __str__(self):
        return f"{self.user.username} (Alumni)"
    
class StudentProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='student_profile')
    enrollment_year = models.PositiveIntegerField()
    program = models.CharField(max_length=100)
    profile_image = models.ImageField(upload_to='profiles/students/', blank=True, null=True)

    #target dimensions for profile image
    MAX_WIDTH = 300
    MAX_HEIGHT = 300

    def save(self, *args, **kwargs):
        #First, save the original image
        super().save(*args, **kwargs)

        #If there is a profile image, resize it
        if not self.profile_image:
            return
        
        img_path = self.profile_image.path
        img = Image.open(img_path)

        #Choose the LANCZOS filter (high-quality downsampling)
        try:
            resample = Image.Resampling.LANCZOS
        except AttributeError:
            resample = Image.LANCZOS

        #Resize the image while maintaining aspect ratio
        img.thumbnail((self.MAX_WIDTH, self.MAX_HEIGHT), resample=resample)

        #Save the resized image
        img.save(img_path)

    def __str__(self):
        return f"{self.user.username} (Student)"
    
    def get_absolute_url(self):
        return reverse("accounts:profile_detail", kwargs={"pk": self.pk})
    
    
class WorkHistory(models.Model):
    alumnus = models.ForeignKey(AlumnusProfile, on_delete=models.CASCADE, related_name='work_histories')
    company_name = models.CharField(max_length=255)
    position = models.CharField(max_length=255)
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.company_name} - {self.position} ({self.start_date} to {self.end_date if self.end_date else 'Present'})"

class Category(models.Model):
    name = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.name
    
class Job(models.Model):
    DRAFT = 'draft'
    PUBLISHED = 'published'
    CLOSED = 'closed'

    STATUS_CHOICES = [
        (DRAFT, 'Draft'),
        (PUBLISHED, 'Published'),
        (CLOSED, 'Closed'),
    ]
    INTERNAL = 'internal'
    EXTERNAL = 'external'
    JOB_TYPE_CHOICES = [
        (INTERNAL, 'Within Kumi University'),
        (EXTERNAL, 'Outside Kumi University'),
    ]

    title = models.CharField(max_length=255)
    description = models.TextField()
    company = models.CharField(max_length=255)
    location = models.CharField(max_length=255, blank=True)
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default=DRAFT
    )
    job_type = models.CharField(
        max_length=10,
        choices=JOB_TYPE_CHOICES,
        default=INTERNAL
    )
    external_url = models.URLField(blank=True, null=True, help_text='Link to external job posting if applicable.')
    application_deadline = models.DateField(blank=True, null=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='jobs_created',
        on_delete=models.CASCADE
    )
    created_at = models.DateTimeField(auto_now_add=True)

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='jobs'
    )

    is_approved = models.BooleanField(
        default=False,
        help_text='Mark true to publish this job.'
    )

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['application_deadline']),
        ]

    def __str__(self):
        return f"{self.title} at {self.company}"
    
    def get_application_url(self):
        if self.job_type == self.INTERNAL:
            return reverse('accounts:job_apply', args=[self.id])
        elif self.job_type == self.EXTERNAL and self.external_url:
            return self.external_url
        return '#'

class JobApplication(models.Model):
    APPLIED ='applied'
    REVIEWED = 'reviewed'
    REJECTED = 'rejected'
    OFFERED = 'offered'
    HIRED = 'hired'

    APPLICATION_STATUS = [
        (APPLIED, 'Applied'),
        (REVIEWED, 'Reviewed'),
        (REJECTED, 'Rejected'),
        (OFFERED, 'Offered'),
        (HIRED, 'Hired'),
    ]

    job = models.ForeignKey(Job, related_name='applications', on_delete=models.CASCADE)
    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='job_applications', on_delete=models.CASCADE)
    resume = models.FileField(upload_to='resumes/%Y/%m/%d/')
    cover_letter = models.TextField(blank=True)
    applied_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=10,
        choices=APPLICATION_STATUS,
        default=APPLIED
    )
    feedback = models.TextField(blank=True)

    class Meta:
        unique_together = ('job', 'applicant')
        ordering = ['-applied_at']
        indexes = [
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.applicant} → {self.job.title}"


    