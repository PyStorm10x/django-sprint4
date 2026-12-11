"""RSS-фид последних записей блога (django.contrib.syndication)."""
from django.contrib.syndication.views import Feed
from django.urls import reverse

from blog.utils import get_published_posts


class LatestPostsFeed(Feed):
    """Лента последних опубликованных записей."""

    title = 'Блогикум — последние записи'
    link = '/'
    description = 'Последние опубликованные записи блога «Блогикум».'

    def items(self):
        """Возвращает 20 последних опубликованных записей."""
        return get_published_posts()[:20]

    def item_title(self, item):
        """Возвращает заголовок записи."""
        return item.title

    def item_description(self, item):
        """Возвращает краткое описание записи."""
        return item.text[:200]

    def item_link(self, item):
        """Возвращает ссылку на страницу записи."""
        return reverse('blog:post_detail', args=[item.pk])

    def item_pubdate(self, item):
        """Возвращает дату публикации записи."""
        return item.pub_date

    def item_author_name(self, item):
        """Возвращает имя автора записи."""
        return item.author.get_username()
