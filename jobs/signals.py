# jobs/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import EmployerProfile, ApplicantProfile

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        # Create both profiles initially, the registration form will delete the unwanted one
        if not hasattr(instance, 'employerprofile'):
            EmployerProfile.objects.get_or_create(user=instance, defaults={
                'company_name': f"Company of {instance.username}"
            })
        if not hasattr(instance, 'applicantprofile'):
            ApplicantProfile.objects.get_or_create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'employerprofile'):
        instance.employerprofile.save()
    if hasattr(instance, 'applicantprofile'):
        instance.applicantprofile.save()