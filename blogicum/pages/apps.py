"""Конфигурация приложения pages."""
from django.apps import AppConfig


class PagesConfig(AppConfig):
    """Конфигурация приложения «Статические страницы»."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'pages'
