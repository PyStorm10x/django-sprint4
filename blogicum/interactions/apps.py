"""Конфигурация приложения interactions."""
from django.apps import AppConfig


class InteractionsConfig(AppConfig):
    """Конфигурация приложения «Взаимодействия»."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'interactions'
    verbose_name = 'Взаимодействия'

    def ready(self):
        """Подключает обработчики сигналов."""
        from interactions import signals  # noqa: F401
