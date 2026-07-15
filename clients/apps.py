from django.apps import AppConfig

class ClientsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'clients'  # <-- ИМЯ ДОЛЖНО СОВПАДАТЬ С НАЗВАНИЕМ ПАПКИ
    verbose_name = 'Клиенты и заявки'

    def ready(self):
        # Импортируем сигналы здесь
        try:
            import clients.signals
        except ImportError:
            pass  # Если сигналов нет, просто игнорируем