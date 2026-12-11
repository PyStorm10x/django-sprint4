"""
Конфигурация ASGI для проекта «Блогикум».

ASGI-приложение доступно как переменная уровня модуля ``application``.
Используется асинхронными серверами (например, Uvicorn).
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'blogicum.settings')

application = get_asgi_application()
