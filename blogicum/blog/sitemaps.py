"""Карты сайта для приложения blog (django.contrib.sitemaps)."""
from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from blog.models import Category
from blog.utils import get_published_posts


class PostSitemap(Sitemap):
    """Карта сайта опубликованных постов."""

    changefreq = 'weekly'
    priority = 0.8

    def items(self):
        """Возвращает опубликованные посты для карты сайта."""
        return get_published_posts()

    def location(self, obj):
        """Возвращает URL страницы поста."""
        return reverse('blog:post_detail', args=[obj.pk])

    def lastmod(self, obj):
        """Возвращает дату последнего изменения поста."""
        return obj.pub_date


class CategorySitemap(Sitemap):
    """Карта сайта опубликованных категорий."""

    changefreq = 'weekly'
    priority = 0.5

    def items(self):
        """Возвращает опубликованные категории для карты сайта."""
        return Category.objects.filter(is_published=True).order_by('slug')

    def location(self, obj):
        """Возвращает URL страницы категории."""
        return reverse('blog:category_posts', args=[obj.slug])
