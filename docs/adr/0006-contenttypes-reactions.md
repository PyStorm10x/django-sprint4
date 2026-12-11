# ADR-0006: Реакции через contenttypes / GenericForeignKey

- **Статус:** Принято
- **Дата:** 2026-12-11
- **Контекст:** модель реакций

## Контекст

Нужна возможность ставить «нравится» как на посты, так и на комментарии (и,
возможно, на будущие типы объектов). Возникает вопрос: как хранить связь
реакции с произвольным объектом.

## Решение

Использовать **фреймворк contenttypes** и `GenericForeignKey`:

```python
class Reaction(models.Model):
    user = models.ForeignKey(User, ...)
    kind = models.CharField(choices=KIND_CHOICES, default=LIKE)
    content_type = models.ForeignKey(ContentType, ...)
    object_id = models.PositiveIntegerField(...)
    content_object = GenericForeignKey('content_type', 'object_id')
```

Плюс ограничение `UniqueConstraint('user', 'content_type', 'object_id', 'kind')`.

Доступ к реакциям объекта инкапсулирован в
[`ReactionQuerySet.for_object()`](../../blogicum/interactions/models.py).

## Альтернативы

| Вариант | Плюсы | Минусы |
|---|---|---|
| **GenericForeignKey (выбран)** | Одна таблица; новые типы без миграций | Нет FK-ограничения на уровне БД; сложнее запросы |
| **Две отдельные модели** `PostReaction`/`CommentReaction` | Настоящие FK, простая фильтрация | Дублирование кода; каждый новый тип — новая модель и миграция |
| **`GenericRelation` в каждой целевой модели** | Удобный обратный доступ | Добавляет связи в целевые модели, размазывает логику |
| **Поле `post`/`comment` nullable (одно из двух)** | FK-целостность | «Мусорные» nullable-поля; плохо масштабируется на N типов |

## Последствия

**Положительные:**
- Единая схема для реакций на любой объект; новый тип — без миграции `Reaction`.
- `UniqueConstraint` защищает от дублирующих реакций.
- Обратный доступ через менеджер `Reaction.objects.for_object(obj)`.

**Отрицательные / риски:**
- **Нет ссылочной целостности** на уровне БД: `object_id` не связан FK, поэтому
  «висячие» реакции возможны (например, при удалении объекта без очистки).
- Запросы к `content_object` могут приводить к дополнительным запросам.
- Произвольность типа опасна — отсюда **whitelist** `REACTION_TARGETS` в
  [`toggle_reaction`](../../blogicum/interactions/views.py), ограничивающий
  целевые модели постами и комментариями.

**Митигация:** валидация типа в представлении; `on_delete=CASCADE` для
`content_type`.

## Ссылки

- [Справочник моделей](../reference/models.md)
- [Справочник представлений](../reference/views.md) — `toggle_reaction`
- [`blogicum/interactions/models.py`](../../blogicum/interactions/models.py)
