# Справочник: теги и фильтры шаблонов

Файл: [`blogicum/blog/templatetags/blog_tags.py`](../../blogicum/blog/templatetags/blog_tags.py).

Модуль добавляет в язык шаблонов Django пользовательские фильтры и теги, чтобы
шаблоны оставались декларативными и не содержали логику.

Подключение в шаблоне:

```django
{% load blog_tags %}
```

---

## `shorten` (фильтр)

```python
@register.filter
def shorten(value, length=15):
    ...
```

- **Назначение:** обрезает строку до `length` символов, добавляя «…».
- **Сигнатура:** `shorten(value, length=15)`.
- **Параметры:** `value` — исходное значение (приводится к `str`); `length` —
  максимальная длина (по умолчанию 15).
- **Возвращает:** обрезанную строку или исходную, если она короче.
- **Поведение:** некорректный `length` (не число) откатывается к 15.
- **Почему так:** обрезка «с многоточием» встречается в нескольких местах;
  фильтр даёт единый формат и защищает от невалидного аргумента.
- **Пример:** `{{ post.title|shorten:20 }}`.

---

## `pluralize_ru` (фильтр)

```python
@register.filter
def pluralize_ru(number, forms):
    ...
```

- **Назначение:** русское склонение существительных по числу.
- **Сигнатура:** `pluralize_ru(number, forms)`, где `forms` — строка из трёх
  форм через запятую: `"пост,поста,постов"`.
- **Возвращает:** нужную форму.
- **Поведение:** реализует правила русского языка:
  - оканчивается на 1, но не на 11 → первая форма;
  - оканчивается на 2–4, но не на 12–14 → вторая форма;
  - иначе → третья форма.
- **Почему свой фильтр, а не встроенный `pluralize`:** встроенный рассчитан на
  английскую логику (singular/plural), в русском три формы. Штатный механизм
  `pluralize` не подходит.
- **Пример:** `{{ count|pluralize_ru:"пост,поста,постов" }}`.

---

## `reaction_count` (простой тег)

```python
@register.simple_tag
def reaction_count(obj, kind='like'):
    from interactions.models import Reaction
    return Reaction.objects.for_object(obj).filter(kind=kind).count()
```

- **Назначение:** количество реакций заданного типа для объекта.
- **Сигнатура:** `reaction_count(obj, kind='like')`.
- **Возвращает:** число (int).
- **Поведение:** использует менеджер [`ReactionQuerySet.for_object`](models.md).
- **Почему импорт `Reaction` внутри функции:** разрывает циклическую
  зависимость `blog ↔ interactions` на этапе загрузки модулей.
- **Пример:** `{% reaction_count post %}`.

---

## `user_reacted` (тег с контекстом)

```python
@register.simple_tag(takes_context=True)
def user_reacted(context, obj, kind='like'):
    ...
```

- **Назначение:** отметил ли текущий пользователь объект реакцией.
- **Сигнатура:** `user_reacted(context, obj, kind='like')`.
- **Возвращает:** `bool`.
- **Поведение:** берёт `context['request'].user`; для анонимного возвращает
  `False`; иначе проверяет наличие реакции через `.exists()`.
- **Почему `takes_context=True`:** нужен доступ к `request.user` из контекста.
- **Почему `.exists()`, а не `.count()`:** достаточно факта наличия — это
  дешевле по SQL.
- **Пример:** `{% user_reacted post as reacted %}`.

---

## `get_categories` (inclusion-тег)

```python
@register.inclusion_tag('includes/categories.html')
def get_categories():
    return {
        'categories': Category.objects.filter(is_published=True).order_by('title'),
    }
```

- **Назначение:** список опубликованных категорий для навигации.
- **Возвращает:** словарь контекста для шаблона
  [`includes/categories.html`](../../blogicum/templates/includes/categories.html).
- **Почему inclusion-тег:** логика выборки и её разметка инкапсулированы;
  шаблон подключает виджет одной строкой `{% get_categories %}`.

---

## `popular_posts` (inclusion-тег)

```python
@register.inclusion_tag('includes/popular_posts.html')
def popular_posts(limit=5):
    posts = (
        get_published_posts()
        .annotate(comments_count=Count('comments'))
        .order_by('-comments_count', '-pub_date')[:int(limit)]
    )
    return {'popular_posts': posts}
```

- **Назначение:** «популярные» посты — по числу комментариев.
- **Сигнатура:** `popular_posts(limit=5)`.
- **Поведение:** берёт опубликованные посты, считает комментарии, сортирует по
  убыванию их числа (при равенстве — по дате) и берёт первые `limit`.
- **Почему через `get_published_posts()`:** переиспользует единое правило
  видимости ([ADR-0005](../adr/0005-query-layer-utils.md)).
- **Почему `int(limit)`:** аргумент может прийти строкой из шаблона.
- **Пример:** `{% popular_posts 5 %}`.

---

## Почему логика вынесена в теги

```mermaid
flowchart LR
    T[blog_tags.py] --> M[Модели / ORM]
    T --> U[utils: query layer]
    Tmpl[Шаблоны] -->|"{% load blog_tags %}"| T
```

- **Шаблоны остаются «тонкими»:** нет запросов к БД прямо в шаблоне.
- **Переиспользование:** виджет подключается одной строкой.
- **Тестируемость:** фильтры и теги — обычные Python-функции.

## Что читать дальше

- [Справочник утилит](utils.md), [Справочник моделей](models.md).
- [Справочник представлений](views.md) — где эти теги используются в шаблонах.
