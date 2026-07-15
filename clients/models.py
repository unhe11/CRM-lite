from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

class Client(models.Model):
    full_name = models.CharField('ФИО' ,max_length=200)
    phone = models.CharField('Телефон', max_length=20, unique=True)
    email = models.EmailField('Email', blank=True, null=True)
    source = models.CharField('Источник', max_length=100, choices=[
        ('call', 'Звонок'), ('site', 'Сайт'), ('recomend', 'Рекомендация'), ('other', 'Другое')
    ])
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата изменения', auto_now=True)

    responsible = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Ответственный')

    def __str__(self):
        return f"{self.full_name} ({self.phone})"

    class Meta:
        verbose_name = 'Клиент'
        verbose_name_plural = 'Клиенты'

class Request(models.Model):
    STATUS_NEW = 'new'
    STATUS_IN_PROGRESS = 'in_progress'
    STATUS_REJECTED = 'rejected'
    STATUS_COMPLETED = 'completed'

    STATUS_CHOICES = [
        (STATUS_NEW, 'Новая'),
        (STATUS_IN_PROGRESS, 'В работе'),
        (STATUS_REJECTED, 'Отказ'),
        (STATUS_COMPLETED, 'Завершена'),
    ]

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='requests', verbose_name='Клиент')
    employee = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='requests', verbose_name='Менеджер')

    title = models.CharField('Тема заявки', max_length=200)
    description = models.TextField('Описание/пожелания')
    amount = models.DecimalField('Сумма', max_digits=10, decimal_places=2, default=0.00)

    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW)

    created_at = models.DateTimeField('Создана', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлена', auto_now=True)
    deadline = models.DateField('Срок выполнения', null=True, blank=True)

    def __str__(self):
        return f"Заявка #{self.id} - {self.client.full_name}"

    class Meta:
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'
        ordering = ['-created_at']

class Comment(models.Model):
    request = models.ForeignKey(Request, on_delete=models.CASCADE, related_name='comments', verbose_name='Заявка')
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Автор')
    text = models.TextField('Текст комментария')
    created_at = models.DateTimeField('Дата', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
