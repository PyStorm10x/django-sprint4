# Справочник: представления

Файлы: [`blogicum/blog/views.py`](../../blogicum/blog/views.py),
[`blogicum/pages/views.py`](../../blogicum/pages/views.py),
[`blogicum/interactions/views.py`](../../blogicum/interactions/views.py).

Каждое представление описано по шаблону: **назначение → сигнатура →
поведение → почему так → связанные тесты**.

> Общее правило проекта: изменяющие состояние операции выполняются только
> по `POST`, а успешное изменение всегда завершается **redirect** (паттерн
> Post/Redirect/Get). Это защищает от повторной отправки формы.

---

## Обработчики ошибок (blog)

### `page_not_found(request, exception)`

- **Назначение:** обработчик HTTP 404.
- **Сигнатура:** `(request: HttpRequest, exception: Exception) -> HttpResponse`.
- **Поведение:** рендерит `pages/404.html` со статусом `404`.
- **Почему так:** Django вызывает этот обработчик через
  `handler404 = 'blog.views.page_not_found'` в
  [`urls.py`](../../blogicum/blogicum/urls.py); параметр `exception` —
  требование протокола handler'а.
- **Тесты:** [`test_err_pages.py`](../../tests/test_err_pages.py).

### `csrf_failure(request, reason="")`

- **Назначение:** обработчик неудачной проверки CSRF (403).
- **Поведение:** рендерит `pages/403csrf.html` со статусом `403`.
- **Почему так:** подключён как `handler403`; второй параметр `reason`
  обязателен по контракту CSRF-failure-view.
- **Тесты:** [`test_err_pages.py`](../../tests/test_err_pages.py).

### `server_error(request)`

- **Назначение:** обработчик HTTP 500.
- **Поведение:** рендерит `pages/500.html` со статусом `500`.
- **Почему так:** подключён как `handler500`; показывается только при
  `DEBUG=False`.

---

## `profile(request, username)`

- **Назначение:** страница профиля пользователя со списком его постов.
- **Сигнатура:** `(request, username: str) -> HttpResponse`.
- **Поведение:**
  1. Находит пользователя: `get_object_or_404(User, username=username)`.
  2. Берёт **все** его посты (`Post.objects.filter(author=user)`) — включая
     неопубликованные, т.к. это страница самого автора.
  3. Обогащает и сортирует: [`annotate_and_order_posts`](utils.md).
  4. Пагинирует: [`paginate_posts`](utils.md).
  5. Рендерит `blog/profile.html` с контекстом `{'profile': user, 'page_obj': page_obj}`.
- **Почему так:** в контекст кладётся `profile` (объект `User`) — тесты
  [`get_post_list_context_key`](../../tests/conftest.py) ищут в контексте
  итерируемое значение из объектов `Post`; имя ключа `page_obj` стандартно для
  пагинатора.
- **Тесты:** [`test_users.py`](../../tests/test_users.py), [`test_content.py`](../../tests/test_content.py).

---

## `index(request)`

- **Назначение:** главная страница — лента опубликованных постов.
- **Сигнатура:** `(request) -> HttpResponse`.
- **Поведение:**
  1. `get_published_posts()` → только видимые посты.
  2. `annotate_and_order_posts()` → счётчик комментариев + сортировка.
  3. `paginate_posts()` → страница пагинации.
  4. Рендер `blog/index.html` с `{'page_obj': page_obj}`.
- **Почему так:** вся выборка делегирована в слой запросов — представление
  остаётся тонким. Шаблон [`index.html`](../../blogicum/templates/blog/index.html)
  дополнительно вызывает тег `popular_posts`.
- **Тесты:** [`test_content.py`](../../tests/test_content.py).

---

## `post_detail(request, post_id)`

- **Назначение:** страница отдельного поста с комментариями.
- **Сигнатура:** `(request, post_id: int) -> HttpResponse`.
- **Поведение:**
  1. `get_object_or_404(Post, pk=post_id)`.
  2. Вычисляет `is_visible = is_published and pub_date <= now and category.is_published`.
  3. Если пост **не виден** и пользователь **не автор** → `raise Http404`.
  4. Загружает комментарии: `post.comments.select_related('author').order_by('created_at')`.
  5. Рендер `blog/detail.html` с `{'post', 'comments', 'form': CommentForm()}`.
- **Почему так:**
  - **Правило видимости — в представлении, а не в менеджере:** автор должен
    видеть свои снятые с публикации/отложенные посты, обычный посетитель — нет.
    Разное поведение для разных ролей — это логика представления.
  - **`select_related('author')`** устраняет N+1 при выводе комментариев.
  - **Пустая `CommentForm` в контексте** нужна шаблону
    [`comments.html`](../../blogicum/templates/includes/comments.html) для формы
    добавления комментария.
- **Тесты:** [`test_post.py`](../../tests/test_post.py) (доступ к неопубликованным
  и отложенным постам для автора и других пользователей).

---

## `category_posts(request, category_slug)`

- **Назначение:** список постов выбранной категории.
- **Сигнатура:** `(request, category_slug: str) -> HttpResponse`.
- **Поведение:**
  1. `get_object_or_404(Category, slug=category_slug, is_published=True)` —
     категория обязательно опубликована, иначе 404.
  2. `get_published_posts().filter(category=category)` → посты категории.
  3. Обогащение, пагинация, рендер `blog/category.html` с
     `{'category', 'page_obj'}`.
- **Почему так:** фильтрация «сначала по опубликованным постам, затем по
  категории» гарантирует, что в непубличной категории не покажутся посты.
- **Тесты:** [`test_content.py`](../../tests/test_content.py).

---

## `create_post(request)`

- **Декоратор:** `@login_required`.
- **Назначение:** создание новой публикации.
- **Сигнатура:** `(request) -> HttpResponse`.
- **Поведение:**
  1. `form = PostForm(request.POST or None, request.FILES or None)`.
  2. Если форма валидна: `post = form.save(commit=False)` →
     `post.author = request.user` → `post.save()`.
  3. `messages.success(request, 'Публикация создана.')`.
  4. `redirect('blog:profile', username=request.user.username)`.
  5. Иначе — рендер `blog/create.html` с `{'form': form}`.
- **Почему так:**
  - **`commit=False`** позволяет подставить автора из сессии **до** сохранения.
    Поле `author` исключено из [`PostForm`](forms.md), поэтому подменить автора
    через форму нельзя.
  - **`request.FILES or None`** корректно обрабатывает загрузку изображения.
  - **Redirect на профиль** — требование теста
    [`_test_create_items`](../../tests/test_post.py): пользователь должен
    попасть на `profile/<username>/`.
- **Тесты:** [`test_post.py`](../../tests/test_post.py).

---

## `edit_post(request, post_id)`

- **Декоратор:** `@login_required`.
- **Назначение:** редактирование своего поста.
- **Сигнатура:** `(request, post_id: int) -> HttpResponse`.
- **Поведение:**
  1. `post = get_object_or_404(Post, pk=post_id)`.
  2. Если `request.user != post.author` → **redirect** на страницу поста
     (не 403).
  3. `form = PostForm(request.POST or None, request.FILES or None, instance=post)`.
  4. При валидности: `form.save()`, сообщение, `redirect('blog:post_detail')`.
  5. Иначе — рендер `blog/create.html` с `{'form', 'is_edit': True, 'post'}`.
- **Почему так:**
  - **Redirect вместо 403 для чужого поста** — намеренная семантика: не
    раскрываем существование объекта и мягко возвращаем пользователя.
  - **Общий шаблон `create.html`** используется и для создания, и для
    редактирования; флаг `is_edit` переключает заголовок/кнопки.
- **Тесты:** [`test_edit.py`](../../tests/test_edit.py),
  [`test_post.py`](../../tests/test_post.py).

---

## `delete_post(request, post_id)`

- **Декоратор:** `@login_required`.
- **Назначение:** удаление своего поста с подтверждением.
- **Сигнатура:** `(request, post_id: int) -> HttpResponse`.
- **Поведение:**
  1. `get_object_or_404`, проверка авторства → иначе redirect.
  2. Если `request.method == 'POST'`: `post.delete()`, сообщение,
     `redirect('blog:profile')`.
  3. Иначе (GET) — рендер `blog/detail.html` с `{'post', 'is_delete': True}`.
- **Почему так:** подтверждение удаления отдаётся **тем же** шаблоном
  `detail.html` с флагом `is_delete`, а не отдельным `*_confirm_delete.html`.
  Это диктуется тестами: [`find_edit_and_delete_urls`](../../tests/form/post/find_urls.py)
  находит ссылки редактирования/удаления на странице поста между его текстом
  и первым комментарием. Разделение GET (показать) и POST (удалить) —
  обязательное условие безопасного удаления.
- **Тесты:** [`test_post.py`](../../tests/test_post.py) (в т.ч. 404 для
  несуществующего поста).

---

## `add_comment(request, post_id)`

- **Декоратор:** `@login_required`.
- **Назначение:** добавление комментария к посту.
- **Сигнатура:** `(request, post_id: int) -> HttpResponse`.
- **Поведение:**
  1. `post = get_object_or_404(Post, pk=post_id)`.
  2. `form = CommentForm(request.POST or None)`.
  3. Если валидна: `comment = form.save(commit=False)` → `comment.post = post` →
     `comment.author = request.user` → `comment.save()`, сообщение.
  4. Всегда `redirect('blog:post_detail', post_id=post.id)`.
- **Почему так:** привязки `post` и `author` проставляются на сервере, а не
  берутся из формы — так исключена подделка. Безусловный редирект (даже при
  ошибке валидации) упрощает UX: пользователь остаётся на странице поста.
- **Тесты:** [`test_comment.py`](../../tests/test_comment.py).

---

## `edit_comment(request, post_id, comment_id)`

- **Декоратор:** `@login_required`.
- **Назначение:** редактирование своего комментария.
- **Сигнатура:** `(request, post_id: int, comment_id: int) -> HttpResponse`.
- **Поведение:**
  1. `get_object_or_404(Comment, pk=comment_id, post_id=post_id)` — составной
     фильтр гарантирует, что комментарий принадлежит указанному посту.
  2. Если `comment.author != request.user` → redirect на пост.
  3. `form = CommentForm(request.POST or None, instance=comment)`.
  4. При валидности: `form.save()`, сообщение, redirect на пост.
  5. Иначе — рендер `blog/comment.html` с `{'form', 'comment'}`.
- **Почему так:** фильтр по `post_id` в `get_object_or_404` не даёт
  редактировать комментарий «чужого» поста по прямому URL.
- **Тесты:** [`test_comment.py`](../../tests/test_comment.py).

---

## `delete_comment(request, post_id, comment_id)`

- **Декоратор:** `@login_required`.
- **Назначение:** удаление своего комментария.
- **Сигнатура:** `(request, post_id: int, comment_id: int) -> HttpResponse`.
- **Поведение:**
  1. `get_object_or_404(Comment, pk=comment_id, post_id=post_id)`, проверка автора.
  2. Если `POST`: `comment.delete()`, сообщение, redirect на пост.
  3. Иначе — рендер `blog/comment.html` с `{'comment', 'is_delete': True}`.
- **Почему так:** как и у поста, подтверждение удаления использует общий
  шаблон `comment.html` с флагом `is_delete`.
- **Тесты:** [`test_comment.py`](../../tests/test_comment.py).

---

## `edit_profile(request)`

- **Декоратор:** `@login_required`.
- **Назначение:** редактирование профиля текущего пользователя.
- **Сигнатура:** `(request) -> HttpResponse`.
- **Поведение:**
  1. `form = UserEditForm(request.POST or None, instance=request.user)`.
  2. Если `POST` и форма валидна: `form.save()`, сообщение, redirect на профиль.
  3. Иначе — рендер `blog/user.html` с `{'form': form}`.
- **Почему так:** `instance=request.user` гарантирует, что пользователь
  редактирует **только себя** — нет параметра-идентификатора, который можно
  подделать.
- **Тесты:** [`test_users.py`](../../tests/test_users.py).

---

## `RegistrationView(FormView)`

```python
class RegistrationView(FormView):
    template_name = 'registration/registration_form.html'
    form_class = UserCreationForm
    success_url = reverse_lazy('login')

    def form_valid(self, form):
        form.save()
        return super().form_valid(form)
```

- **Назначение:** регистрация нового пользователя (**CBV**).
- **Почему CBV:** сценарий полностью типовой — «показать форму → валидировать →
  сохранить → редирект». Дженерик `FormView` закрывает всё это без ручного
  кода. Подробнее — [ADR-0003](../adr/0003-fbv-vs-cbv.md).
- **Метод `form_valid(self, form)`**
  - **Параметры:** `form` — валидированная форма.
  - **Возвращает:** результат `super().form_valid(form)` (redirect на `success_url`).
  - **Поведение:** сначала сохраняет пользователя (`form.save()`), затем
    делегирует редирект базовому классу.
  - **Почему переопределён:** `FormView` по умолчанию **не** сохраняет объект
    (в отличие от `CreateView`); сохранение нужно сделать явно.
  - **Почему `reverse_lazy`:** URL-конфигурация ещё не готова на момент импорта
    модуля, поэтому используется «ленивый» reverse.
- **Маршрут:** `auth/registration/` в [`urls.py`](../../blogicum/blogicum/urls.py).
- **Тесты:** [`test_users.py`](../../tests/test_users.py).

---

## Приложение `pages` (CBV)

[`blogicum/pages/views.py`](../../blogicum/pages/views.py) содержит пять
наследников `TemplateView`:

| Класс | `template_name` | Маршрут |
|---|---|---|
| `AboutPageView` | `pages/about.html` | `pages/about/` |
| `RulesPageView` | `pages/rules.html` | `pages/rules/` |
| `Error404View` | `pages/404.html` | (зарезервировано) |
| `Error403View` | `pages/403csrf.html` | (зарезервировано) |
| `Error500View` | `pages/500.html` | (зарезервировано) |

- **Назначение:** отдать статический HTML без бизнес-логики.
- **Почему `TemplateView`:** это буквально «класс, который рендерит шаблон» —
  идеальный кейс для CBV.
- **Тесты:** [`test_static_pages.py`](../../tests/test_static_pages.py),
  [`test_err_pages.py`](../../tests/test_err_pages.py).

---

## Приложение `interactions`

### `TagListView(ListView)`

```python
class TagListView(ListView):
    template_name = 'interactions/tag_list.html'
    context_object_name = 'post_list'
    paginate_by = 10

    def get_queryset(self):
        self.tag = get_object_or_404(Tag, slug=self.kwargs['slug'])
        return annotate_and_order_posts(
            get_published_posts().filter(tags=self.tag)
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tag'] = self.tag
        return context
```

- **Назначение:** список постов, помеченных заданным тегом (**CBV**).
- **Почему `ListView`:** типовой «список с пагинацией» — классический случай
  дженерика. `paginate_by = 10` заменяет ручной вызов `paginate_posts`.
- **Метод `get_queryset(self)`**
  - **Возвращает:** `QuerySet` опубликованных постов с тегом.
  - **Поведение:** находит тег по `slug` из URL (или 404) и запоминает его в
    `self.tag`; фильтрует опубликованные посты по связи `tags`.
  - **Почему `get_object_or_404`:** несуществующий тег должен давать 404, а не
    пустой список.
- **Метод `get_context_data(self, **kwargs)`**
  - **Возвращает:** словарь контекста.
  - **Поведение:** добавляет найденный `self.tag`, чтобы шаблон показал
    заголовок «Записи с тегом …».
  - **Почему через `super()`:** сохраняем стандартный контекст `ListView`
    (`post_list`, `page_obj`, `paginator`).
- **Маршрут:** `tags/<slug:slug>/`.
- **Тесты:** [`test_content.py`](../../tests/test_content.py).

### `toggle_reaction(request, content_type, object_id)`

- **Декоратор:** `@login_required`.
- **Назначение:** поставить или снять реакцию «нравится» на пост/комментарий.
- **Сигнатура:** `(request, content_type: str, object_id: int) -> HttpResponse`.
- **Поведение:**
  1. Если метод не `POST` → `raise Http404` (изменение только по POST).
  2. По `REACTION_TARGETS` находит пару `(app_label, model_name)`; неизвестный
     тип → 404.
  3. Загружает объект через `apps.get_model` и `get_object_or_404`.
  4. Ищет существующую реакцию пользователя; если есть — удаляет, иначе создаёт.
  5. Redirect: для комментария — на его пост, для поста — на сам пост.
- **Почему так:**
  - **Whitelist `REACTION_TARGETS`** защищает от реакции на произвольную модель
    по пользовательскому вводу.
  - **`toggle`** в одном действии — идемпотентная кнопка «нравится».
  - **GET запрещён** — реакция меняет состояние, поэтому должна идти через POST
    (в шаблоне [`detail.html`](../../blogicum/templates/blog/detail.html) это
    форма с `{% csrf_token %}`).
- **Маршрут:** `reactions/<str:content_type>/<int:object_id>/toggle/`.
- **Тесты:** [`test_comment.py`](../../tests/test_comment.py).

---

## Сводная таблица представлений

| Представление | Тип | Методы HTTP | Доступ |
|---|---|---|---|
| `index` | FBV | GET | все |
| `post_detail` | FBV | GET | все (видимость) |
| `category_posts` | FBV | GET | все |
| `profile` | FBV | GET | все |
| `create_post` | FBV | GET/POST | авторизованные |
| `edit_post` | FBV | GET/POST | автор |
| `delete_post` | FBV | GET/POST | автор |
| `add_comment` | FBV | POST | авторизованные |
| `edit_comment` | FBV | GET/POST | автор комментария |
| `delete_comment` | FBV | GET/POST | автор комментария |
| `edit_profile` | FBV | GET/POST | авторизованные |
| `RegistrationView` | CBV `FormView` | GET/POST | все |
| `AboutPageView`/`RulesPageView` | CBV `TemplateView` | GET | все |
| `TagListView` | CBV `ListView` | GET | все |
| `toggle_reaction` | FBV | POST | авторизованные |

## Что читать дальше

- [Справочник форм](forms.md), [Справочник утилит](utils.md).
- [ADR-0003: FBV vs CBV](../adr/0003-fbv-vs-cbv.md).
