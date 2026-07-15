from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Employee


@receiver(post_save, sender=User)
def create_employee_profile(sender, instance, created, **kwargs):
    """
    Автоматически создает профиль сотрудника при создании нового пользователя
    """
    if created:
        Employee.objects.create(
            user=instance,
            position='Сотрудник',  # Значение по умолчанию
            department='Общий отдел'  # Значение по умолчанию
        )
        print(f"[LOG] Создан профиль сотрудника для {instance.username}")


@receiver(post_save, sender=User)
def save_employee_profile(sender, instance, **kwargs):
    """
    Автоматически сохраняет профиль сотрудника при сохранении пользователя
    """
    try:
        instance.profile.save()
    except Employee.DoesNotExist:
        # Если профиль по какой-то причине не существует, создаем его
        Employee.objects.create(
            user=instance,
            position='Сотрудник',
            department='Общий отдел'
        )
        print(f"[LOG] Создан профиль сотрудника для {instance.username}")


@receiver(post_save, sender=Employee)
def log_employee_update(sender, instance, created, **kwargs):
    """
    Логирует создание или обновление профиля сотрудника
    """
    if created:
        print(f"[LOG] Создан профиль сотрудника: {instance.user.username} - {instance.position}")
    else:
        print(f"[LOG] Обновлен профиль сотрудника: {instance.user.username} - {instance.position}")