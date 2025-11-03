from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import CustomUser
from user_profiles.models import UserProfile
@receiver(post_save, sender=CustomUser)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        is_alumni = instance.role.lower() == 'alumni'
        UserProfile.objects.get_or_create(
            user=instance,
            defaults={
                'is_alumni': is_alumni,
                'can_be_mentor': is_alumni
            }
        )
