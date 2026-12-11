"""Контекст-процессоры проекта."""
from django.conf import settings


def site_context(request):
    """Общие данные сайта, доступные во всех шаблонах."""
    return {
        'SITE_TITLE': 'Блогикум',
        'SITE_DESCRIPTION': (
            'Социальная сеть для публикации личных дневников.'
        ),
        'DEBUG_MODE': settings.DEBUG,
    }
