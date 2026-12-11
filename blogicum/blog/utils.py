"""Слой запросов приложения blog: единые правила выборки публикаций."""
from django.core.paginator import Paginator
from django.db.models import Count
from django.utils import timezone

from .models import Post

POSTS_PER_PAGE = 10


def get_published_posts():
    """Возвращает публикации, видимые обычным посетителям.

    Публикация видна, если она опубликована, её категория опубликована,
    а дата публикации уже наступила.
    """
    return Post.objects.filter(
        is_published=True,
        category__is_published=True,
        pub_date__lte=timezone.now()
    )


def annotate_and_order_posts(queryset):
    """Добавляет количество комментариев и сортирует по дате публикации."""
    return queryset.annotate(
        comment_count=Count('comments')
    ).order_by('-pub_date')


def paginate_posts(post_list, request):
    """Выполняет пагинацию списка постов."""
    paginator = Paginator(post_list, POSTS_PER_PAGE)
    page_number = request.GET.get('page')
    return paginator.get_page(page_number)
