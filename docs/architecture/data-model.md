# Модель данных

## ER-диаграмма

```mermaid
erDiagram
    USER ||--o{ POST : "автор"
    USER ||--o{ COMMENT : "автор"
    USER ||--|| PROFILE : "профиль (1:1)"
    USER ||--o{ REACTION : "ставит"
    CATEGORY ||--o{ POST : "содержит"
    LOCATION ||--o{ POST : "место"
    POST ||--o{ COMMENT : "имеет"
    POST }o--o{ TAG : "помечен"
    POST ||--o{ REACTION : "generic"
    COMMENT ||--o{ REACTION : "generic"

    USER {
        int id PK
        string username
        string password
    }
    PROFILE {
        int id PK
        int user_id FK "OneToOne"
        text bio
        url website
        image avatar
    }
    CATEGORY {
        int id PK
        string title
        text description
        slug slug UK
        bool is_published
        datetime created_at
    }
    LOCATION {
        int id PK
        string name
        bool is_published
        datetime created_at
    }
    POST {
        int id PK
        string title
        text text
        datetime pub_date
        int author_id FK
        int location_id FK "nullable"
        int category_id FK "nullable"
        image image
        bool is_published
        datetime created_at
    }
    COMMENT {
        int id PK
        int post_id FK
        int author_id FK
        text text
        datetime created_at
    }
    TAG {
        int id PK
        string title UK
        slug slug UK
        datetime created_at
    }
    REACTION {
        int id PK
        int user_id FK
        string kind
        int content_type_id FK
        int object_id
        datetime created_at
    }
```

## Сущности

### `PublishedModel` (абстрактная)

Базовая абстрактная модель, объединяющая поля, общие для публикуемых сущностей.

| Поле | Тип | Назначение |
|---|---|---|
| `is_published` | `BooleanField` | Флаг публикации, по умолчанию `True` |
| `created_at` | `DateTimeField(auto_now_add=True)` | Момент создания записи |

**Почему:** `Category`, `Location` и `Post` имеют одинаковую пару полей.
Абстрактная модель убирает дублирование и гарантирует единообразие. Она не
создаёт собственной таблицы (`Meta.abstract = True`). См.
[ADR-0004](../adr/0004-abstract-published-model.md).

### `Category`

Рубрика постов. Поле `slug` (`SlugField`, `unique=True`) используется в URL,
поэтому оно должно быть уникальным и человекочитаемым.

### `Location`

Место, к которому привязан пост. Имеет только название и унаследованные поля.

### `Post`

Центральная сущность.

| Поле | Тип | Особенности |
|---|---|---|
| `title` | `CharField(256)` | Заголовок |
| `text` | `TextField` | Тело поста |
| `pub_date` | `DateTimeField` | **Без** `auto_now_add` — чтобы поддерживать отложенные публикации |
| `author` | `FK(User, CASCADE)` | `related_name='posts'` |
| `location` | `FK(Location, SET_NULL, null=True)` | Необязательное место |
| `category` | `FK(Category, SET_NULL, null=True)` | Необязательная категория |
| `image` | `ImageField(upload_to='posts_images')` | Обложка |

`Meta.ordering = ('-pub_date',)` задаёт сортировку по умолчанию — новые сверху.

**Почему `pub_date` без `auto_now_add`:** это прямо проверяется тестом
[`test_post`](../../tests/test_post.py). Если бы дата ставилась автоматически,
были бы невозможны отложенные посты и публикация «задним числом».

**Почему `SET_NULL`, а не `CASCADE`:** удаление категории или локации не должно
удалять сами посты — они лишь теряют привязку.

### `Comment`

Комментарий к посту.

| Поле | Тип | Особенности |
|---|---|---|
| `post` | `FK(Post, CASCADE)` | `related_name='comments'` |
| `author` | `FK(User, CASCADE)` | `related_name='comments'` |
| `text` | `TextField` | Содержимое |
| `created_at` | `DateTimeField(auto_now_add=True)` | Дата создания |

`Meta.ordering = ('created_at',)` — комментарии отображаются хронологически.

### `Tag` (приложение `interactions`)

| Поле | Тип | Особенности |
|---|---|---|
| `title` | `CharField(64, unique=True)` | Название |
| `slug` | `SlugField(64, unique=True)` | Для URL |
| `posts` | `ManyToManyField(Post)` | `related_name='tags'` |

Связь **многие-ко-многим** демонстрирует возможность помечать один пост
несколькими тегами. Обратный доступ — `post.tags.all()`.

### `Reaction` (приложение `interactions`)

Реакция пользователя на произвольный объект через **generic relation**.

| Поле | Тип | Особенности |
|---|---|---|
| `user` | `FK(User)` | Автор реакции |
| `kind` | `CharField(choices)` | `like` / `dislike` |
| `content_type` | `FK(ContentType)` | Тип целевого объекта |
| `object_id` | `PositiveIntegerField` | ID целевого объекта |
| `content_object` | `GenericForeignKey` | Виртуальное поле-ссылка |

Ограничение `UniqueConstraint(user, content_type, object_id, kind)` не даёт
пользователю поставить одну и ту же реакцию дважды на один объект.

**Почему contenttypes:** это позволяет добавлять реакции к новым типам объектов
(посты, комментарии и любые будущие модели) **без изменения схемы** `Reaction`.
См. [ADR-0006](../adr/0006-contenttypes-reactions.md).

### `Profile` (приложение `interactions`)

Дополнительные данные пользователя, связь **один-к-одному** с `User`.

| Поле | Тип |
|---|---|
| `user` | `OneToOneField(User)` — `related_name='profile'` |
| `bio` | `TextField(blank=True)` |
| `website` | `URLField(blank=True)` |
| `avatar` | `ImageField(upload_to='avatars')` |

Профиль создаётся автоматически сигналом при регистрации — см.
[Справочник сигналов](../reference/signals.md).

## Связи и кардинальности

| Связь | Тип | `on_delete` | Комментарий |
|---|---|---|---|
| `Post.author → User` | M:1 | `CASCADE` | Удаление пользователя удаляет его посты |
| `Post.category → Category` | M:1 | `SET_NULL` | Пост сохраняется без категории |
| `Post.location → Location` | M:1 | `SET_NULL` | Пост сохраняется без локации |
| `Comment.post → Post` | M:1 | `CASCADE` | Удаление поста удаляет комментарии |
| `Tag.posts → Post` | M:N | — | Пост в нескольких тегах |
| `Profile.user → User` | 1:1 | `CASCADE` | Профиль без пользователя бессмыслен |
| `Reaction → (ContentType, object_id)` | M:1 (generic) | `CASCADE` | Реакция на любой объект |

## Ограничения целостности

1. **Уникальность slug** категорий и тегов (`unique=True`).
2. **Уникальность реакции**: `UniqueConstraint('user', 'content_type', 'object_id', 'kind')`.
3. **NOT NULL** для обязательных полей; `null=True` только для необязательных
   внешних ключей (`location`, `category`).

## Индексы и производительность

- `Post.Meta.ordering` и частые фильтры по `pub_date` — естественный кандидат
  на индекс по дате.
- `annotate(Count('comments'))` в [`annotate_and_order_posts`](../../blogicum/blog/utils.py)
  заменяет запрос на каждый пост одним агрегирующим запросом.
- `select_related('author')` в [`post_detail`](../../blogicum/blog/views.py)
  устраняет N+1 при выводе комментариев.

## Что читать дальше

- [Справочник моделей](../reference/models.md) — поштучное описание полей.
- [ADR-0004](../adr/0004-abstract-published-model.md),
  [ADR-0006](../adr/0006-contenttypes-reactions.md) — обоснования решений.
