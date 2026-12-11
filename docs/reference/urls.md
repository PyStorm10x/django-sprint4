# Справочник: маршруты (URL)

Файлы: [`blogicum/blogicum/urls.py`](../../blogicum/blogicum/urls.py),
[`blogicum/blog/urls.py`](../../blogicum/blog/urls.py),
[`blogicum/interactions/urls.py`](../../blogicum/interactions/urls.py),
[`blogicum/pages/urls.py`](../../blogicum/pages/urls.py).

Маршрутизация построена по принципу **модульности**: корневой `urls.py`
подключает маршруты приложений через `include`, а каждое приложение описывает
свои пути в собственном `urls.py` с `app_name` (пространством имён).

---

## Корневой URLconf — `blogicum/urls.py`

```python
urlpatterns = [
    path('', include('blog.urls', namespace='blog')),
    path('', include('interactions.urls', namespace='interactions')),
    path('pages/', include('pages.urls', namespace='pages')),
    path('admin/', admin.site.urls),
    path('auth/', include('django.contrib.auth.urls')),
    path('auth/registration/', RegistrationView.as_view(), name='registration'),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps},
         name='django.contrib.sitemaps.views.sitemap'),
    path('feeds/latest/', LatestPostsFeed(), name='latest_posts_feed'),
]
```

### Разбор

| Путь | Назначение | Почему так |
|---|---|---|
| `''` → `blog.urls` | Ядро блога | Пустой префикс — посты живут в корне (`/posts/...`) |
| `''` → `interactions.urls` | Теги и реакции | Разные префиксы внутри (`tags/`, `reactions/`), поэтому общий корень |
| `pages/` → `pages.urls` | Статические страницы | Отдельный префикс `/pages/` |
| `admin/` | Админка Django | Стандарт |
| `auth/` | Готовые auth-маршруты | `login`, `logout`, сброс пароля — «из коробки» |
| `auth/registration/` | Регистрация | Собственное представление [`RegistrationView`](views.md) |
| `sitemap.xml` | Карта сайта | `django.contrib.sitemaps` |
| `feeds/latest/` | RSS-фид | [`LatestPostsFeed`](feeds-and-sitemaps.md) |

### Обработчики ошибок

```python
handler404 = 'blog.views.page_not_found'
handler403 = 'blog.views.csrf_failure'
handler500 = 'blog.views.server_error'
```

**Почему строкой:** отложенный импорт — представления загружаются только при
первой ошибке, что ускоряет старт и разрывает циклические зависимости.

### Отдача медиафайлов

```python
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

**Почему только в `DEBUG`:** в продакшне статику и медиа отдаёт веб-сервер
(Nginx и т.п.); Django не должен заниматься этим сам.

---

## `blog/urls.py`

```python
app_name = 'blog'

urlpatterns = [
    path('', views.index, name='index'),
    path('posts/create/', views.create_post, name='create_post'),
    path('posts/<int:post_id>/', views.post_detail, name='post_detail'),
    path('posts/<int:post_id>/edit/', views.edit_post, name='edit_post'),
    path('posts/<int:post_id>/delete/', views.delete_post, name='delete_post'),
    path('posts/<int:post_id>/comment/', views.add_comment, name='add_comment'),
    path('posts/<int:post_id>/edit_comment/<int:comment_id>/',
         views.edit_comment, name='edit_comment'),
    path('posts/<int:post_id>/delete_comment/<int:comment_id>/',
         views.delete_comment, name='delete_comment'),
    path('category/<slug:category_slug>/', views.category_posts,
         name='category_posts'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/<str:username>/', views.profile, name='profile'),
]
```

| Имя | Шаблон | Конвертер | Почему такой конвертер |
|---|---|---|---|
| `index` | `` | — | Главная |
| `create_post` | `posts/create/` | — | Статический путь |
| `post_detail` | `posts/<int:post_id>/` | `int` | PK — целое |
| `edit_post` | `posts/<int:post_id>/edit/` | `int` | PK |
| `delete_post` | `posts/<int:post_id>/delete/` | `int` | PK |
| `add_comment` | `posts/<int:post_id>/comment/` | `int` | PK |
| `edit_comment` | `posts/<int:post_id>/edit_comment/<int:comment_id>/` | `int`,`int` | Два PK |
| `delete_comment` | `posts/<int:post_id>/delete_comment/<int:comment_id>/` | `int`,`int` | Два PK |
| `category_posts` | `category/<slug:category_slug>/` | `slug` | Человекочитаемый URL |
| `edit_profile` | `profile/edit/` | — | Статический путь |
| `profile` | `profile/<str:username>/` | `str` | Имя пользователя |

**Почему `edit_profile` объявлен раньше `profile`:** Django сопоставляет пути
**сверху вниз**. Если бы `profile/<str:username>/` шёл первым, он «перехватил»
бы `profile/edit/` как пользователя с именем `edit`. Порядок критичен.

**Почему `slug` для категорий, `int` для постов:** категория имеет смысловое
имя (удобно для SEO), а пост идентифицируется числом.

**Почему URL редактирования/удаления содержит `post_id` для комментариев:**
маршрут `posts/<post_id>/edit_comment/<comment_id>/` позволяет проверить, что
комментарий принадлежит именно этому посту (см. [`edit_comment`](views.md)).

---

## `interactions/urls.py`

```python
app_name = 'interactions'

urlpatterns = [
    path('tags/<slug:slug>/', views.TagListView.as_view(), name='tag'),
    path('reactions/<str:content_type>/<int:object_id>/toggle/',
         views.toggle_reaction, name='toggle_reaction'),
]
```

| Имя | Шаблон | Представление |
|---|---|---|
| `tag` | `tags/<slug:slug>/` | [`TagListView`](views.md) (CBV) |
| `toggle_reaction` | `reactions/<content_type>/<object_id>/toggle/` | [`toggle_reaction`](views.md) (FBV) |

**Почему `content_type` строкой:** это логическое имя (`'post'`, `'comment'`),
которое валидируется по whitelist `REACTION_TARGETS`, а не PK модели.

---

## `pages/urls.py`

```python
app_name = 'pages'

urlpatterns = [
    path('about/', AboutPageView.as_view(), name='about'),
    path('rules/', RulesPageView.as_view(), name='rules'),
]
```

**Почему `.as_view()`:** CBV не вызываются напрямую — фабрика `as_view()`
создаёт функцию-представление.

---

## Пространства имён (namespaces)

Каждое приложение задаёт `app_name`, поэтому в шаблонах ссылки строятся как
`{% url 'blog:post_detail' post.id %}` или
`{% url 'interactions:tag' tag.slug %}`.

**Почему namespaces:** избегают конфликтов одноимённых маршрутов в разных
приложениях (`index` может быть в нескольких приложениях) и делают ссылки
самодокументируемыми.

## Сводная карта URL

```mermaid
flowchart LR
    root["/"] --> blog["blog.urls (ns=blog)"]
    root --> inter["interactions.urls (ns=interactions)"]
    root --> pages["pages.urls (ns=pages)"]
    root --> admin["/admin/"]
    root --> auth["/auth/ (+registration)"]
    root --> seo["/sitemap.xml, /feeds/latest/"]
```

## Что читать дальше

- [Справочник представлений](views.md) — что стоит за каждым маршрутом.
- [Жизненный цикл запроса](../architecture/request-lifecycle.md).
