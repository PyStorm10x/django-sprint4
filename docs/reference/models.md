# Справочник: модели

Файлы: [`blogicum/blog/models.py`](../../blogicum/blog/models.py),
[`blogicum/interactions/models.py`](../../blogicum/interactions/models.py).

Каждая модель описана по единому шаблону: **назначение → поля/методы →
поведение → почему так → связанные тесты**.

---

## `PublishedModel` (абстрактная)

```python
class PublishedModel(models.Model):
    is_published = models.BooleanField('Опубликовано', default=True, ...)
    created_at = models.DateTimeField('Добавлено', auto_now_add=True)

    class Meta:
        abstract = True
```

**Назначение.** Базовый класс для сущностей, которые можно «публиковать» и
«снимать с публикации», а также для которых важно время создания.

**Поля.**

| Поле | Тип | Аргументы | Смысл |
|---|---|---|---|
| `is_published` | `BooleanField` | `default=True`, `help_text=…` | Флаг видимости для пользователей |
| `created_at` | `DateTimeField` | `auto_now_add=True` | Момент создания, ставится автоматически и не редактируется |

**Поведение.** `Meta.abstract = True` означает, что Django **не** создаёт для
этой модели таблицу. Поля «копируются» в каждый дочерний класс, а их дочерние
модели получают собственные таблицы.

**Почему так.**
- **DRY.** Три модели (`Category`, `Location`, `Post`) используют одинаковую
  пару полей — вынесение в абстрактную базу убирает копипаст.
- **Единообразие.** Все «публикуемые» сущности гарантированно имеют одинаковые
  имена и семантику полей.
- **Почему абстрактная, а не proxy/multi-table:** нам нужны отдельные таблицы
  для каждой сущности, но общий набор полей. Абстрактная модель — штатный
  инструмент Django ровно для этого. См. [ADR-0004](../adr/0004-abstract-published-model.md).

---

## `Category`

**Назначение.** Рубрика, к которой относится пост.

**Поля (сверх унаследованных).**

| Поле | Тип | Аргументы | Почему |
|---|---|---|---|
| `title` | `CharField(256)` | — | Заголовок категории |
| `description` | `TextField` | — | Описание рубрики |
| `slug` | `SlugField` | `unique=True`, `help_text=…` | Идентификатор для URL |

**Метод `__str__(self)`**

```python
def __str__(self):
    return self.title[:STR_LENGTH]  # STR_LENGTH = 15
```

- **Что делает:** возвращает человекочитаемое представление объекта.
- **Зачем обрезает до 15 символов:** длинные заголовки ломают вывод в админке
  и в отладочных сообщениях; короткая строка удобнее.
- **Где используется:** админка, `related`-списки, отладка.

**`Meta`.** Задаёт человекочитаемые имена: `verbose_name='категория'`,
`verbose_name_plural='Категории'`.

**Почему `slug` уникален:** он попадает в URL
`category/<slug:category_slug>/`; неуникальный slug сделал бы маршрут
неоднозначным.

---

## `Location`

**Назначение.** Географическая привязка поста.

**Поля.** `name = CharField(256)` — название места.

**Метод `__str__`.** Как у `Category` — обрезка `name[:STR_LENGTH]`.

**`Meta`.** `verbose_name='местоположение'`, `verbose_name_plural='Местоположения'`.

**Почему отдельная модель, а не строковое поле в `Post`:** нормализация —
одно место переиспользуется многими постами, переименование выполняется в
одном месте.

---

## `Post`

**Назначение.** Основная сущность — запись в блоге.

**Поля.**

| Поле | Тип | Аргументы | Почему |
|---|---|---|---|
| `title` | `CharField(256)` | — | Заголовок |
| `text` | `TextField` | — | Тело записи |
| `pub_date` | `DateTimeField` | `help_text=…` | Дата публикации; **без** `auto_now_add`, чтобы поддерживать отложенные посты |
| `author` | `ForeignKey(User)` | `on_delete=CASCADE`, `related_name='posts'` | Автор; при удалении пользователя его посты удаляются |
| `location` | `ForeignKey(Location)` | `on_delete=SET_NULL`, `null=True`, `blank=True`, `related_name='posts'` | Необязательное место |
| `category` | `ForeignKey(Category)` | `on_delete=SET_NULL`, `null=True`, `related_name='posts'` | Необязательная категория |
| `image` | `ImageField` | `upload_to='posts_images'`, `blank=True` | Обложка |

**`Meta`.**
- `verbose_name='публикация'`, `verbose_name_plural='Публикации'`.
- `ordering = ('-pub_date',)` — сортировка по умолчанию «сначала новые».

**Метод `__str__`.** `return self.title[:STR_LENGTH]`.

**Почему так.**
- **`pub_date` без `auto_now_add`** — обязательное требование: тест
  [`test_post`](../../tests/test_post.py) проверяет, что `auto_now_add` не
  установлен, иначе отложенные публикации невозможны.
- **`SET_NULL` для `category`/`location`** — удаление справочника не должно
  уничтожать контент; пост просто останется без категории/локации.
- **`related_name`** — обеспечивает читаемые обратные запросы:
  `user.posts.all()`, `category.posts.all()`, `location.posts.all()`.

---

## `Comment`

**Назначение.** Комментарий пользователя к посту.

**Поля.**

| Поле | Тип | Аргументы | Почему |
|---|---|---|---|
| `post` | `ForeignKey(Post)` | `on_delete=CASCADE`, `related_name='comments'` | Комментарий без поста бессмыслен |
| `author` | `ForeignKey(User)` | `on_delete=CASCADE`, `related_name='comments'` | Автор комментария |
| `text` | `TextField` | — | Содержимое |
| `created_at` | `DateTimeField` | `auto_now_add=True` | Дата создания |

**`Meta`.** `ordering = ('created_at',)` — комментарии выводятся в порядке
добавления.

**Метод `__str__`.** `return self.text[:STR_LENGTH]`.

**Почему `CASCADE` от `post`:** при удалении поста связанные комментарии теряют
смысл и удаляются вместе с ним.

---

## `Tag` (приложение `interactions`)

**Назначение.** Метка, объединяющая посты по теме.

**Поля.**

| Поле | Тип | Аргументы |
|---|---|---|
| `title` | `CharField(64)` | `unique=True` |
| `slug` | `SlugField(64)` | `unique=True` |
| `created_at` | `DateTimeField` | `auto_now_add=True` |
| `posts` | `ManyToManyField(Post)` | `related_name='tags'`, `blank=True` |

**`Meta`.** `ordering = ('title',)` — теги сортируются по алфавиту.

**Метод `__str__`.** `return self.title`.

**Почему M2M:** один пост может иметь несколько тегов, и один тег — относиться
к множеству постов. `related_name='tags'` даёт доступ `post.tags.all()`.

---

## `ReactionQuerySet` (менеджер)

```python
class ReactionQuerySet(models.QuerySet):
    def for_object(self, obj):
        return self.filter(
            content_type=ContentType.objects.get_for_model(obj),
            object_id=obj.pk,
        )
```

**Назначение.** Кастомный `QuerySet`, инкапсулирующий типовую выборку реакций,
привязанных к конкретному объекту.

**Метод `for_object(self, obj)`**
- **Параметры:** `obj` — любой объект модели, имеющий `pk`.
- **Возвращает:** `QuerySet` реакций, где `content_type` соответствует типу
  `obj`, а `object_id` — его первичному ключу.
- **Почему метод на QuerySet, а не на менеджере:** методы `QuerySet` можно
  **цепочкой** дополнять (`.filter(kind='like').count()`), что и делается в
  [`blog_tags.py`](../../blogicum/blog/templatetags/blog_tags.py).

**Подключение.** `objects = ReactionQuerySet.as_manager()` делает метод доступным
как `Reaction.objects.for_object(obj)`.

---

## `Reaction` (приложение `interactions`)

**Назначение.** Реакция («нравится» / «не нравится») пользователя на **любой**
объект через generic-связь.

**Константы и choices.**

```python
LIKE = 'like'
DISLIKE = 'dislike'
KIND_CHOICES = ((LIKE, 'Нравится'), (DISLIKE, 'Не нравится'))
```

**Поля.**

| Поле | Тип | Почему |
|---|---|---|
| `user` | `ForeignKey(User)` | Кто поставил реакцию |
| `kind` | `CharField(10, choices=…)` | Тип реакции, по умолчанию `like` |
| `content_type` | `ForeignKey(ContentType)` | Тип целевого объекта |
| `object_id` | `PositiveIntegerField` | PK целевого объекта |
| `content_object` | `GenericForeignKey` | Удобный доступ к самому объекту |
| `created_at` | `DateTimeField(auto_now_add=True)` | Когда поставлена |

**`Meta`.**
- `ordering = ('-created_at',)`.
- `constraints = [UniqueConstraint(fields=('user', 'content_type', 'object_id', 'kind'), name='unique_user_reaction_per_object')]`
  — запрещает дубликаты одной реакции на один объект.

**Метод `__str__`.** `f'{self.user} → {self.content_object} ({self.kind})'`.

**Почему contenttypes:** схема `Reaction` не меняется при добавлении новых
целевых типов — можно реагировать на посты, комментарии и будущие сущности.
См. [ADR-0006](../adr/0006-contenttypes-reactions.md).

---

## `Profile` (приложение `interactions`)

**Назначение.** Хранит дополнительную информацию о пользователе, не влезающую
в стандартную модель `User`.

**Поля.**

| Поле | Тип | Аргументы |
|---|---|---|
| `user` | `OneToOneField(User)` | `on_delete=CASCADE`, `related_name='profile'` |
| `bio` | `TextField` | `blank=True` |
| `website` | `URLField` | `blank=True` |
| `avatar` | `ImageField` | `upload_to='avatars'`, `blank=True` |

**Метод `__str__`.** `f'Профиль {self.user}'`.

**Почему OneToOne, а не расширение `User`:** менять `AUTH_USER_MODEL` в уже
работающем проекте рискованно; связь 1:1 добавляет данные без миграции на
кастомного пользователя. `related_name='profile'` даёт доступ `user.profile`.

**Автосоздание.** Профиль создаётся сигналом при первом сохранении
пользователя — см. [Справочник сигналов](signals.md).

---

## Общие константы

```python
MAX_LENGTH = 256   # длина CharField-полей
STR_LENGTH = 15    # длина строки в __str__
```

**Почему константы, а не «магические числа»:** единая точка изменения,
читаемость, соответствие правилу DRY. Значение 256 попадает в тесты
(адаптеры моделей).

## Что читать дальше

- [Модель данных](../architecture/data-model.md) — ER-диаграмма и связи.
- [ADR-0004](../adr/0004-abstract-published-model.md),
  [ADR-0006](../adr/0006-contenttypes-reactions.md).
