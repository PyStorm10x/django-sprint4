# Справочник: утилиты (слой запросов)

Файл: [`blogicum/blog/utils.py`](../../blogicum/blog/utils.py).

Этот модуль — **слой запросов (query layer)**. Он централизует правила выборки
контента, чтобы они были едины во всём проекте: в представлениях, тегах
шаблонов, RSS-фиде и карте сайта.

---

## `POSTS_PER_PAGE`

```python
POSTS_PER_PAGE = 10
```

- **Назначение:** размер страницы пагинации.
- **Почему константа модуля:** значение используется в
  [`paginate_posts`](#paginate_posts) и должно совпадать с `paginate_by`
  в [`TagListView`](views.md) и с `N_PER_PAGE` в тестах.

---

## `get_published_posts()`

```python
def get_published_posts():
    return Post.objects.filter(
        is_published=True,
        category__is_published=True,
        pub_date__lte=timezone.now(),
    )
```

**Назначение.** Единое определение «опубликованного поста».

**Параметры.** Нет.

**Возвращает.** `QuerySet` постов, которые должны быть видны обычным
посетителям.

**Поведение.** Фильтрует по трём условиям одновременно:

| Условие | Смысл |
|---|---|
| `is_published=True` | Пост не снят с публикации |
| `category__is_published=True` | Категория поста опубликована |
| `pub_date__lte=timezone.now()` | Дата публикации уже наступила |

**Почему так.**
- **Единая точка правды.** Правило видимости описано **один раз** и
  переиспользуется в [`index`](views.md), [`category_posts`](views.md),
  [`TagListView`](views.md), [`LatestPostsFeed`](../reference/feeds-and-sitemaps.md)
  и [`PostSitemap`](../reference/feeds-and-sitemaps.md). Изменение правила —
  одна правка. См. [ADR-0005](../adr/0005-query-layer-utils.md).
- **`timezone.now()` вместо `datetime.now()`:** проект работает с
  `USE_TZ=True`, поэтому сравнение должно идти по «осведомлённому» времени UTC.
- **`category__is_published` (обход связи):** фильтрация по связанной таблице
  выполняется одним SQL-запросом (JOIN), без загрузки категорий в Python.

**Связанные тесты:** [`test_content.py`](../../tests/test_content.py) проверяет,
что снятые с публикации посты и посты непубличных категорий не попадают в ленту.

---

## `annotate_and_order_posts(queryset)`

```python
def annotate_and_order_posts(queryset):
    return queryset.annotate(
        comment_count=Count('comments')
    ).order_by('-pub_date')
```

**Назначение.** Обогащает список постов счётчиком комментариев и сортирует по
дате.

**Параметры.**

| Параметр | Тип | Описание |
|---|---|---|
| `queryset` | `QuerySet[Post]` | Исходная выборка (обычно из `get_published_posts`) |

**Возвращает.** `QuerySet` с дополнительным атрибутом `comment_count` и
сортировкой «сначала новые».

**Поведение.**
- `annotate(comment_count=Count('comments'))` добавляет к каждому посту число
  связанных комментариев.
- `order_by('-pub_date')` сортирует по убыванию даты публикации.

**Почему так.**
- **Один запрос вместо N+1.** Без `annotate` шаблон
  [`post_card.html`](../../blogicum/templates/includes/post_card.html) выводит
  `{{ post.comment_count }}`, а без агрегации пришлось бы считать комментарии
  отдельным запросом для каждого поста.
- **Явная сортировка** дублирует `Post.Meta.ordering`, но делает контракт
  функции самодостаточным (не зависит от настроек модели).

**Где используется:** [`profile`](views.md), [`index`](views.md),
[`category_posts`](views.md), [`TagListView`](views.md).

---

## `paginate_posts(post_list, request)`

```python
def paginate_posts(post_list, request):
    paginator = Paginator(post_list, POSTS_PER_PAGE)
    page_number = request.GET.get('page')
    return paginator.get_page(page_number)
```

**Назначение.** Пагинация списка постов на основе GET-параметра `page`.

**Параметры.**

| Параметр | Тип | Описание |
|---|---|---|
| `post_list` | `QuerySet` | Выборка для разбивки |
| `request` | `HttpRequest` | Источник номера страницы (`request.GET['page']`) |

**Возвращает.** `Page` — объект страницы с `object_list`, `has_next()`,
`has_previous()`, `number`, `paginator` и т.д.

**Поведение.**
- Создаёт `Paginator` с размером страницы `POSTS_PER_PAGE`.
- `get_page(page_number)` безопасно обрабатывает отсутствие параметра и
  некорректные значения (возвращает первую страницу), в отличие от `page()`.

**Почему так.**
- **`get_page`, а не `page`:** не выбрасывает исключение `EmptyPage`/
  `PageNotAnInteger` при некорректном вводе пользователя — важно для
  устойчивости публичной страницы.
- **Вынесено в функцию:** три представления используют пагинацию одинаково;
  функция устраняет дублирование. Для `ListView` в `interactions` вместо неё
  работает декларативный `paginate_by`.

**Где используется:** [`profile`](views.md), [`index`](views.md),
[`category_posts`](views.md).

**Связанные тесты:** пагинация проверяется в
[`test_content.py`](../../tests/test_content.py).

---

## Почему слой вынесен отдельно

```mermaid
flowchart TB
    U[utils: query layer]
    V1[index] --> U
    V2[profile] --> U
    V3[category_posts] --> U
    V4[TagListView] --> U
    T[templatetags.popular_posts] --> U
    F[LatestPostsFeed] --> U
    S[PostSitemap] --> U
```

- **Переиспользование** — шесть разных точек входа используют одни функции.
- **Тестируемость** — правило видимости можно проверить отдельно от HTTP.
- **Замена источника данных** — при переходе на кэш/иную БД правится одно
  место.

Подробнее — [ADR-0005](../adr/0005-query-layer-utils.md).

## Что читать дальше

- [Справочник моделей](models.md) — что возвращают запросы.
- [ADR-0005](../adr/0005-query-layer-utils.md) — обоснование слоя.
