# Справочник: админка

Файлы: [`blogicum/blog/admin.py`](../../blogicum/blog/admin.py),
[`blogicum/interactions/admin.py`](../../blogicum/interactions/admin.py).

Админка — это готовый интерфейс управления данными. Здесь описано, как
настроен каждый `ModelAdmin` и почему выбраны те или иные параметры.

---

## Общие настройки

```python
admin.site.empty_value_display = 'Не задано'
```

- **Что делает:** задаёт текст для пустых значений во всей админке.
- **Почему:** пустая ячейка неинформативна; «Не задано» явно сообщает, что
  значение отсутствует.

---

## `CategoryAdmin`

| Параметр | Значение | Почему |
|---|---|---|
| `list_display` | `title`, `slug`, `is_published`, `created_at` | Ключевые поля в списке |
| `list_editable` | `is_published` | Быстрое переключение публикации прямо из списка |
| `search_fields` | `title` | Поиск по названию |
| `list_filter` | `is_published`, `created_at` | Фильтры по статусу и дате |
| `list_display_links` | `title` | Кликабельный заголовок ведёт на карточку |

**Почему `list_editable` только для `is_published`:** это частная операция
«скрыть/показать»; остальные поля лучше редактировать в форме.

---

## `LocationAdmin`

Настроен симметрично `CategoryAdmin`: `list_display = (name, is_published,
created_at)`, `list_editable = (is_published,)`, поиск по `name`.

**Почему так же:** единообразие интерфейса для схожих справочников.

---

## `CommentInline`

```python
class CommentInline(admin.TabularInline):
    model = Comment
    extra = 1
    fields = ('author', 'text', 'created_at')
    readonly_fields = ('created_at',)
```

- **Назначение:** редактирование комментариев прямо со страницы поста.
- **`TabularInline`** — компактный табличный вид (против «стопки» у `StackedInline`).
- **`extra = 1`** — по умолчанию показывается одна пустая строка для нового
  комментария.
- **`readonly_fields = ('created_at',)`** — дату создания менять нельзя.

**Почему inline:** комментарии логически принадлежат посту; редактировать их в
контексте поста удобнее.

---

## `PostAdmin`

| Параметр | Значение | Почему |
|---|---|---|
| `list_display` | `title`, `author`, `category`, `location`, `pub_date`, `is_published` | Полная картина поста |
| `list_editable` | `is_published`, `category`, `location` | Массовая правка из списка |
| `search_fields` | `title`, `text` | Поиск по заголовку и тексту |
| `list_filter` | `is_published`, `category`, `location`, `pub_date` | Многомерная фильтрация |
| `list_display_links` | `title` | Переход в карточку |
| `date_hierarchy` | `pub_date` | Навигация по датам сверху |
| `autocomplete_fields` | `author` | Поле-автокомплит для пользователя |
| `readonly_fields` | `created_at` | Дата создания неизменяема |
| `inlines` | `CommentInline` | Комментарии прямо в посте |
| `actions` | `make_published`, `make_unpublished` | Массовые операции |

**Почему `autocomplete_fields = ('author',)`:** при большом числе пользователей
обычный `<select>` неудобен; автокомплит ищет по мере ввода. Требует
`search_fields` у `UserAdmin` (стандартный есть).

### Действия (actions)

```python
@admin.action(description='Опубликовать выбранные записи')
def make_published(self, request, queryset):
    updated = queryset.update(is_published=True)
    self.message_user(request, f'Опубликовано записей: {updated}.')

@admin.action(description='Снять с публикации выбранные записи')
def make_unpublished(self, request, queryset):
    updated = queryset.update(is_published=False)
    self.message_user(request, f'Снято с публикации: {updated}.')
```

- **Назначение:** массово публиковать/снимать с публикации выбранные посты.
- **Почему `queryset.update(...)`:** один SQL-`UPDATE` вместо сохранения каждого
  объекта — быстрее и атомарнее.
- **Почему `message_user`:** пользователь получает обратную связь о числе
  затронутых записей.
- **Декоратор `@admin.action(description=...)`:** задаёт подпись действия в
  выпадающем меню.

---

## `interactions/admin.py`

### `TagAdmin`

```python
@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'created_at')
    search_fields = ('title',)
    list_filter = ('created_at',)
    filter_horizontal = ('posts',)
```

- **`filter_horizontal = ('posts',)`** — удобный «двойной список» для выбора
  связанных постов (M2M).

### `ReactionAdmin`

```python
@admin.register(Reaction)
class ReactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'kind', 'content_type', 'object_id', 'created_at')
    list_filter = ('kind', 'content_type', 'created_at')
    search_fields = ('user__username',)
    date_hierarchy = 'created_at'
    autocomplete_fields = ('user',)
    readonly_fields = ('created_at',)
```

- **Почему `search_fields = ('user__username',)`:** поиск по связанному полю
  (обход связи `__`) — можно искать реакции конкретного пользователя.
- **Почему `date_hierarchy = 'created_at'`:** реакции часто анализируют по дате.

### `ProfileAdmin`

```python
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'website')
    search_fields = ('user__username',)
```

**Почему регистрация через декоратор `@admin.register`:** это современный и
более краткий способ по сравнению с `admin.site.register(...)`.

---

## Почему админка вообще настроена так подробно

Админка — основной инструмент модерации контента. Продуманные `list_display`,
`list_filter`, `search_fields` и `actions` **сокращают число кликов** при
рутинных операциях (публикация, поиск, фильтрация). Это не «косметика», а
инструмент эффективности редактора.

## Что читать дальше

- [Справочник моделей](models.md) — что именно редактируется.
- [Справочник сигналов](signals.md) — как создаётся `Profile`.
