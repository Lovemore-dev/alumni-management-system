from django.conf import settings
from django.db import models
from django.utils import timezone


class ModerationStatus(models.TextChoices):
    SUBMITTED = 'submitted', 'Submitted'
    APPROVED = 'approved', 'Approved'
    REJECTED = 'rejected', 'Rejected'


class SuccessStory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='success_stories')
    title = models.CharField(max_length=200)
    summary = models.CharField(max_length=280, blank=True)
    body = models.TextField()
    image_url = models.URLField(blank=True)  # keeps today simple (no Pillow/media setup)
    status = models.CharField(max_length=20, choices=ModerationStatus.choices, default=ModerationStatus.SUBMITTED)
    featured = models.BooleanField(default=False)

    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='reviewed_success_stories'
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-published_at', '-submitted_at']

    def __str__(self):
        return self.title

    def approve(self, reviewer):
        self.status = ModerationStatus.APPROVED
        self.reviewed_by = reviewer
        self.reviewed_at = timezone.now()
        if not self.published_at:
            self.published_at = timezone.now()
        self.save(update_fields=['status', 'reviewed_by', 'reviewed_at', 'published_at'])

    def reject(self, reviewer):
        self.status = ModerationStatus.REJECTED
        self.reviewed_by = reviewer
        self.reviewed_at = timezone.now()
        self.save(update_fields=['status', 'reviewed_by', 'reviewed_at'])


class Testimonial(models.Model):
    # Public-facing attribution (can be used even if the submitter is not logged in)
    author_name = models.CharField(max_length=120)
    affiliation = models.CharField(max_length=160, blank=True)  # e.g., Class of 2020, Company, Role
    quote = models.TextField()
    status = models.CharField(max_length=20, choices=ModerationStatus.choices, default=ModerationStatus.SUBMITTED)
    featured = models.BooleanField(default=False)

    # Optional: link to who submitted from within the app
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='testimonials_submitted'
    )
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='reviewed_testimonials'
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-published_at', '-submitted_at']

    def __str__(self):
        return f'{self.author_name}: {self.quote[:40]}...'

    def approve(self, reviewer):
        self.status = ModerationStatus.APPROVED
        self.reviewed_by = reviewer
        self.reviewed_at = timezone.now()
        if not self.published_at:
            self.published_at = timezone.now()
        self.save(update_fields=['status', 'reviewed_by', 'reviewed_at', 'published_at'])

    def reject(self, reviewer):
        self.status = ModerationStatus.REJECTED
        self.reviewed_by = reviewer
        self.reviewed_at = timezone.now()
        self.save(update_fields=['status', 'reviewed_by', 'reviewed_at'])
