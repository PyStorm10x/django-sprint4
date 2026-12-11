# Жизненный цикл запроса

Этот документ прослеживает путь HTTP-запроса через проект на двух сквозных
примерах: **чтение страницы поста** (`GET /posts/<id>/`) и **создание поста**
(`POST /posts/create/`). Такой разбор помогает понять, как взаимодействуют
слои архитектуры.

## Общая схема

```mermaid
sequenceDiagram
    participant C as Клиент
    participant M as Middleware
    participant R as URL resolver
    participant V as View
    participant O as ORM / БД
    participant T as Template
    C->>M: HTTP-запрос
    M->>R: request
    R->>V: вызов представления (args, kwargs)
    V->>O: QuerySet (ORM)
    O-->>V: объекты моделей
    V->>T: render(context)
    T-->>V: HTML
    V-->>C: HttpResponse (+ статус)
```

### Шаги маршрутизации

1. **Middleware-цепочка** ([`settings.MIDDLEWARE`](../../blogicum/blogicum/settings.py)):
   сессии → CSRF → аутентификация → сообщения → защита от clickjacking.
   На этом этапе в `request` появляется `request.user` и `request.session`.

2. **Разрешение URL.** Django идёт по [`blogicum/urls.py`](../../blogicum/blogicum/urls.py),
   находит `include('blog.urls', namespace='blog')`, затем сопоставляет путь
   в [`blog/urls.py`](../../blogicum/blog/urls.py) и извлекает именованные
   параметры (например, `post_id`).

3. **Вызов представления** — функции или метода класса.

4. **Формирование ответа** — рендер шаблона и возврат `HttpResponse`.

---

## Пример 1: просмотр поста — `GET /posts/42/`

Маршрут: `posts/<int:post_id>/` → [`post_detail`](../../blogicum/blog/views.py).

```mermaid
flowchart TD
    A[GET /posts/42/] --> B[Middleware: AuthenticationMiddleware<br/>request.user]
    B --> C[URL resolver: post_id=42]
    C --> D[post_detail]
    D --> E["get_object_or_404(Post, pk=42)"]
    E --> F{"post.is_published<br/>AND pub_date <= now<br/>AND category.is_published"}
    F -- нет --> G{"request.user == post.author?"}
    G -- нет --> H[raise Http404 → handler404]
    G -- да --> I[continue]
    F -- да --> I
    I --> J["post.comments.select_related('author').order_by('created_at')"]
    J --> K["render('blog/detail.html', {post, comments, form})"]
    K --> L["HttpResponse 200"]
```

Разбор по шагам:

1. [`get_object_or_404`](../../blogicum/blog/views.py) превращает «не найдено»
   в корректный `Http404`, который подхватывает
   [`handler404`](../../blogicum/blogicum/urls.py) → [`page_not_found`](../../blogicum/blog/views.py).
2. Проверка видимости реализована **в представлении**, а не в менеджере модели,
   потому что для автора правило мягче: он видит и снятые с публикации посты.
   Подробнее — [ADR-0003](../adr/0003-fbv-vs-cbv.md).
3. Комментарии выбираются с `select_related('author')`, чтобы отрисовать список
   без N+1-запросов.
4. В контекст кладётся пустая [`CommentForm`](../../blogicum/blog/forms.py) —
   шаблон [`includes/comments.html`](../../blogicum/templates/includes/comments.html)
   отрисует её для авторизованных пользователей.

---

## Пример 2: создание поста — `POST /posts/create/`

Маршрут: `posts/create/` → [`create_post`](../../blogicum/blog/views.py),
защищён декоратором `@login_required`.

```mermaid
flowchart TD
    A[POST /posts/create/] --> B[Middleware]
    B --> C{"request.user.is_authenticated?"}
    C -- нет --> D[redirect на LOGIN_URL с ?next=]
    C -- да --> E["PostForm(request.POST, request.FILES)"]
    E --> F{"form.is_valid()?"}
    F -- нет --> G["render('blog/create.html', {form}) — 200 с ошибками"]
    F -- да --> H["post = form.save(commit=False)"]
    H --> I["post.author = request.user"]
    I --> J["post.save()"]
    J --> K["messages.success(...)"]
    K --> L["redirect('blog:profile', username=...)"]
```

Ключевые детали:

1. `@login_required` использует `settings.LOGIN_URL = '/auth/login/'` и
   добавляет параметр `?next=`, чтобы вернуть пользователя назад после входа.
2. `form.save(commit=False)` позволяет **до** записи в БД присвоить автора из
   `request.user` — это защищает от подмены автора через поля формы
   (поле `author` исключено из [`PostForm`](../../blogicum/blog/forms.py)).
3. После успеха выполняется **redirect**, а не прямой рендер. Это реализует
   паттерн Post/Redirect/Get и защищает от повторной отправки формы по F5.
   Тест [`_test_create_items`](../../tests/test_post.py) проверяет, что редирект
   ведёт на `profile/<username>/`.

---

## Где выполняется бизнес-логика

| Тип логики | Где размещена | Пример |
|---|---|---|
| Что считается «опубликованным» | Слой запросов [`utils.py`](../../blogicum/blog/utils.py) | `get_published_posts` |
| Кто имеет доступ к объекту | Представление | `post_detail`, `edit_post` |
| Валидация входных данных | Форма [`forms.py`](../../blogicum/blog/forms.py) | `PostForm`, `CommentForm` |
| Целостность данных | Модель / БД | `UniqueConstraint` в `Reaction`, `ForeignKey` |
| Побочные эффекты при создании | Сигнал [`signals.py`](../../blogicum/interactions/signals.py) | Автосоздание `Profile` |

## Обработка ошибок

Пользовательские обработчики подключены в
[`urls.py`](../../blogicum/blogicum/urls.py):

| Ошибка | Handler | Шаблон |
|---|---|---|
| 404 | [`page_not_found`](../../blogicum/blog/views.py) | `pages/404.html` |
| 403 (CSRF) | [`csrf_failure`](../../blogicum/blog/views.py) | `pages/403csrf.html` |
| 500 | [`server_error`](../../blogicum/blog/views.py) | `pages/500.html` |

> Важно: собственные `handler500` показываются только при `DEBUG=False`,
> поэтому тесты принудительно выставляют `DEBUG=False` (фикстура
> [`enable_debug_false`](../../tests/conftest.py)).

## Что читать дальше

- [Модель данных](data-model.md) — что именно за объекты возвращает ORM.
- [Справочник представлений](../reference/views.md) — поштучный разбор каждого
  представления.
