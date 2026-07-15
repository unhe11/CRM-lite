from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Request
from django.contrib.auth.models import User

@receiver(post_save, sender=Request)
def assign_default_manager(sender, instance, created, **kwargs):
    if created and instance.employee is None:
        default_user = User.objects.filter(is_superuser=True).first()
        if default_user:
            instance.employee = default_user
            instance.save()