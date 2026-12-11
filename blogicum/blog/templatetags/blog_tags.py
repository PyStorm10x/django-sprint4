"""Кастомные теги и фильтры шаблонов приложения blog."""
from django import template
from django.db.models import Count

from blog.models import Category
from blog.utils import get_published_posts

register = template.Library()


@register.filter
def shorten(value, length=15):
    """Обрезает строку до `length` символов, добавляя многоточие."""
    try:
        length = int(length)
    except (TypeError, ValueError):
        length = 15
    text = str(value)
    if len(text) <= length:
        return text
    return f'{text[:length]}…'


@register.filter
def pluralize_ru(number, forms):
    """Русское склонение: {{ n|pluralize_ru:"пост,поста,постов" }}."""
    word_forms = [form.strip() for form in str(forms).split(',')]
    if len(word_forms) != 3:
        return forms
    try:
        number = abs(int(number))
    except (TypeError, ValueError):
        return word_forms[2]
    if number % 10 == 1 and number % 100 != 11:
        return word_forms[0]
    if 2 <= number % 10 <= 4 and not 12 <= number % 100 <= 14:
        return word_forms[1]
    return word_forms[2]


@register.simple_tag
def reaction_count(obj, kind='like'):
    """Количество реакций заданного типа для любого объекта (contenttypes)."""
    from interactions.models import Reaction
    return Reaction.objects.for_object(obj).filter(kind=kind).count()


@register.simple_tag(takes_context=True)
def user_reacted(context, obj, kind='like'):
    """Отметил ли текущий пользователь объект реакцией."""
    from interactions.models import Reaction
    user = context['request'].user
    if not user.is_authenticated:
        return False
    return Reaction.objects.for_object(obj).filter(
        user=user,
        kind=kind,
    ).exists()


@register.inclusion_tag('includes/categories.html')
def get_categories():
    """Список опубликованных категорий для навигации."""
    return {
        'categories': Category.objects.filter(
            is_published=True
        ).order_by('title'),
    }


@register.inclusion_tag('includes/popular_posts.html')
def popular_posts(limit=5):
    """Популярные посты по числу комментариев (текстовый виджет)."""
    posts = (
        get_published_posts()
        .annotate(comments_count=Count('comments'))
        .order_by('-comments_count', '-pub_date')[:int(limit)]
    )
    return {'popular_posts': posts}
