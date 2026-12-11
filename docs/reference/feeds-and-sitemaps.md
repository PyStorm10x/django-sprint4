# Справочник: RSS-фиды и карты сайта

Файлы: [`blogicum/blog/feeds.py`](../../blogicum/blog/feeds.py),
[`blogicum/blog/sitemaps.py`](../../blogicum/blog/sitemaps.py).

Эти модули обеспечивают **SEO-инфраструктуру**: подписку на блог (RSS) и карту
сайта для поисковых систем.

---

## RSS-фид — `LatestPostsFeed`

```python
class LatestPostsFeed(Feed):
    title = 'Блогикум — последние записи'
    link = '/'
    description = 'Последние опубликованные записи блога «Блогикум».'

    def items(self):
        return get_published_posts()[:20]

    def item_title(self, item):
        return item.title

    def item_description(self, item):
        return item.text[:200]

    def item_link(self, item):
        return reverse('blog:post_detail', args=[item.pk])

    def item_pubdate(self, item):
        return item.pub_date

    def item_author_name(self, item):
        return item.author.get_username()
```

### Разбор атрибутов и методов

| Элемент | Назначение | Почему так |
|---|---|---|
| `title`, `link`, `description` | Метаданные канала | Обязательны для валидного RSS |
| `items(self)` | Список объектов фида | Берёт **опубликованные** посты (единое правило видимости) и ограничивает 20 последними |
| `item_title(self, item)` | Заголовок записи | Возвращает `item.title` |
| `item_description(self, item)` | Краткое описание | Обрезает текст до 200 символов, чтобы фид был компактным |
| `item_link(self, item)` | Ссылка на пост | `reverse` строит абсолютный путь по имени маршрута — не хардкодит URL |
| `item_pubdate(self, item)` | Дата публикации | Даёт читалкам корректную сортировку |
| `item_author_name(self, item)` | Имя автора | `get_username()` — стандартный метод `User` |

**Почему наследуется от `Feed`:** это готовый механизм `django.contrib.syndication`,
который сам формирует XML. Достаточно описать «что» (методы `item_*`), а не «как».

**Маршрут:** `feeds/latest/` → `LatestPostsFeed()` в
[`urls.py`](../../blogicum/blogicum/urls.py).

---

## Карты сайта — `PostSitemap` и `CategorySitemap`

```python
class PostSitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0.8

    def items(self):
        return get_published_posts()

    def location(self, obj):
        return reverse('blog:post_detail', args=[obj.pk])

    def lastmod(self, obj):
        return obj.pub_date


class CategorySitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0.5

    def items(self):
        return Category.objects.filter(is_published=True).order_by('slug')

    def location(self, obj):
        return reverse('blog:category_posts', args=[obj.slug])
```

### `PostSitemap`

| Метод | Назначение | Почему так |
|---|---|---|
| `items(self)` | Набор URL | Только опубликованные посты |
| `location(self, obj)` | Адрес страницы | `reverse` по имени маршрута |
| `lastmod(self, obj)` | Дата последнего изменения | Использует `pub_date` |

**Атрибуты:** `changefreq='weekly'` (частота обновления), `priority=0.8`
(приоритет постов выше среднего).

### `CategorySitemap`

| Метод | Назначение |
|---|---|
| `items(self)` | Опубликованные категории, отсортированные по `slug` |
| `location(self, obj)` | URL категории |

**`priority=0.5`** — категории менее приоритетны, чем сами посты.

**Почему у категорий нет `lastmod`:** у категории нет «даты изменения» в модели,
а `created_at` для карты сайта не показателен.

### Регистрация карт

```python
sitemaps = {
    'posts': PostSitemap,
    'categories': CategorySitemap,
}
...
path('sitemap.xml', sitemap, {'sitemaps': sitemaps},
     name='django.contrib.sitemaps.views.sitemap'),
```

- **Почему словарь классов:** стандартный контракт представления `sitemap`;
  ключи становятся разделами `sitemap.xml`.

---

## Как это связано с остальным кодом

```mermaid
flowchart LR
    U["utils.get_published_posts"] --> F[LatestPostsFeed]
    U --> PS[PostSitemap]
    Cat["Category.objects.filter(is_published)"] --> CS[CategorySitemap]
    F --> R["/feeds/latest/"]
    PS --> S["/sitemap.xml"]
    CS --> S
```

**Ключевая идея:** и фид, и карта сайта используют **тот же** слой запросов,
что и представления. Правило «что считать опубликованным» не дублируется —
это прямое следствие [ADR-0005](../adr/0005-query-layer-utils.md).

## Что читать дальше

- [Справочник утилит](utils.md) — источник данных.
- [ADR-0005](../adr/0005-query-layer-utils.md).
