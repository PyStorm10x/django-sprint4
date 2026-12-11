"""
Конфигурация WSGI для проекта «Блогикум».

WSGI-приложение доступно как переменная уровня модуля ``application``.
Используется синхронными серверами (например, Gunicorn).
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'blogicum.settings')

application = get_wsgi_application()
