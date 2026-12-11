# Справочник: формы

Файл: [`blogicum/blog/forms.py`](../../blogicum/blog/forms.py).

Формы отвечают за **валидацию пользовательского ввода** и преобразование его
в объекты моделей. Каждая форма описана по шаблону: **назначение → поля →
поведение → почему так → связанные тесты**.

---

## `PostForm`

```python
class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        exclude = ('author', 'created_at', 'is_published')
```

**Назначение.** Форма создания и редактирования поста.

**Поля.** Все поля модели `Post`, **кроме** исключённых:

| Поле | Тип виджета | Примечание |
|---|---|---|
| `title` | текстовое | заголовок |
| `text` | многострочное | тело поста |
| `pub_date` | дата/время | поддерживает отложенную публикацию |
| `location` | выпадающий список | необязательно |
| `category` | выпадающий список | необязательно |
| `image` | загрузка файла | обложка |

**Исключённые поля и почему:**

| Поле | Почему исключено |
|---|---|
| `author` | Проставляется на сервере из `request.user`; иначе можно подделать автора |
| `created_at` | Заполняется автоматически (`auto_now_add`), редактировать нельзя |
| `is_published` | Управляется через админку, а не автором из формы |

**Поведение.** Это `ModelForm`: при вызове `form.save()` (или
`form.save(commit=False)`) она создаёт/обновляет объект `Post`.

**Почему так.**
- **`ModelForm`, а не `Form`:** поля и их валидация уже описаны в модели —
  дублировать их не нужно (DRY).
- **`exclude` вместо `fields`:** перечислять разрешённые поля через `fields`
  безопаснее, но здесь состав формы совпадает с «всё, что не служебное»,
  поэтому исключение трёх служебных полей нагляднее и соответствует контракту
  тестов.

**Где используется:** [`create_post`](views.md), [`edit_post`](views.md).

**Тесты:** [`tests/form/post/`](../../tests/form/post) — `create_form_tester`,
`edit_form_tester`.

---

## `CommentForm`

```python
class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('text',)
```

**Назначение.** Форма добавления и редактирования комментария.

**Поля.**

| Поле | Тип | Примечание |
|---|---|---|
| `text` | многострочное | единственное редактируемое поле |

**Почему только `text`:** поля `post`, `author`, `created_at` не должны
задаваться пользователем — они проставляются в представлении
([`add_comment`](views.md)). Это защита от подмены привязок.

**Почему `fields`, а не `exclude`:** здесь проще и безопаснее явно перечислить
единственное разрешённое поле — форма «белый список».

**Где используется:** [`post_detail`](views.md) (пустая форма),
[`add_comment`](views.md), [`edit_comment`](views.md).

**Тесты:** [`tests/form/comment/`](../../tests/form/comment).

---

## `UserEditForm`

```python
class UserEditForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User
        fields = ('first_name', 'last_name', 'username', 'email')
```

**Назначение.** Редактирование профиля пользователя.

**Поля.**

| Поле | Тип |
|---|---|
| `first_name` | текстовое |
| `last_name` | текстовое |
| `username` | текстовое (уникальное) |
| `email` | email |

**Почему наследуется от `UserChangeForm`:** это готовая форма Django для
изменения пользователя; она корректно обрабатывает уникальность `username` и
другие правила модели `User`.

**Почему `Meta(UserChangeForm.Meta)`:** наследует метаданные базовой формы и
переопределяет только `fields` — снова DRY.

**Почему нет поля пароля:** смена пароля — отдельный сценарий
(`django.contrib.auth.urls`, шаблоны `registration/password_change_*`). Смешивать
его с редактированием профиля не стоит.

**Где используется:** [`edit_profile`](views.md) с `instance=request.user`.

**Тесты:** [`test_users.py`](../../tests/test_users.py),
[`tests/form/user/edit_form_tester.py`](../../tests/form/user/edit_form_tester.py).

---

## Как формы интегрированы с представлениями

```mermaid
flowchart LR
    F["request.POST / request.FILES"] --> Form
    Form -->|"is_valid()?"| V[View]
    V -->|да| Save["form.save() / save(commit=False)"]
    V -->|нет| Render["render(template, {'form': form})"]
    Save --> Redirect["redirect()"]
```

- Формы **не** содержат логики доступа и редиректов — только валидацию.
- Привязка к пользователю/посту выполняется в представлении.
- `django-bootstrap5` автоматически отрисовывает поля формы в шаблонах
  (`{% bootstrap_form form %}`).

## Что читать дальше

- [Справочник представлений](views.md) — где формы используются.
- [Справочник моделей](models.md) — какие поля валидируются.
