"""Представления приложения pages: статические и ошибочные страницы."""
from django.views.generic import TemplateView


class AboutPageView(TemplateView):
    """Страница «О проекте»."""

    template_name = 'pages/about.html'


class RulesPageView(TemplateView):
    """Страница «Правила»."""

    template_name = 'pages/rules.html'


class Error404View(TemplateView):
    """Страница ошибки 404."""

    template_name = 'pages/404.html'


class Error403View(TemplateView):
    """Страница ошибки 403 при сбое проверки CSRF."""

    template_name = 'pages/403csrf.html'


class Error500View(TemplateView):
    """Страница ошибки 500."""

    template_name = 'pages/500.html'
