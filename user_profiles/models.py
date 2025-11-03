from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_image = models.ImageField(upload_to='profile_photos', blank=True, null=True)
    bio = models.TextField(blank=True)
    phone_number = models.CharField(max_length=15, blank=True)
    is_alumni = models.BooleanField(default=False)
    can_be_mentor = models.BooleanField(default=False)

    graduation_year = models.PositiveBigIntegerField(blank=True, null=True)
    enrollment_year = models.PositiveIntegerField(blank=True, null=True)
    program = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"{self.user.username}'s profile"