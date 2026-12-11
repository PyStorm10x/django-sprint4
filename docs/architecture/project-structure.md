# Структура проекта

Ниже — полное дерево репозитория с назначением каждого элемента. Пути даны
относительно корня проекта `django-sprint4/`.

```text
django-sprint4/
├── blogicum/                     # Каталог проекта Django
│   ├── manage.py                 # Точка входа CLI (runserver, migrate, test…)
│   ├── db.json                   # Дамп демо-данных (fixture)
│   ├── blogicum/                 # Пакет конфигурации проекта
│   │   ├── settings.py           # Настройки
│   │   ├── urls.py               # Корневая маршрутизация + handler'ы ошибок
│   │   ├── wsgi.py               # WSGI-точка входа (синхронный сервер)
│   │   └── asgi.py               # ASGI-точка входа (асинхронный сервер)
│   ├── blog/                     # Приложение «Блог»
│   │   ├── models.py             # Category, Location, Post, Comment
│   │   ├── views.py              # Представления блога
│   │   ├── forms.py              # PostForm, CommentForm, UserEditForm
│   │   ├── urls.py               # Маршруты приложения (namespace='blog')
│   │   ├── utils.py              # Слой запросов (query layer)
│   │   ├── admin.py              # Конфигурация админки
│   │   ├── apps.py               # BlogConfig
│   │   ├── feeds.py              # RSS-фид последних записей
│   │   ├── sitemaps.py           # Карты сайта
│   │   ├── context_processors.py # Общие данные шаблонов
│   │   ├── templatetags/
│   │   │   └── blog_tags.py      # Кастомные фильтры и теги
│   │   ├── management/commands/
│   │   │   └── seed_demo.py      # Команда наполнения демо-контентом
│   │   └── migrations/           # Миграции схемы БД
│   ├── interactions/             # Приложение «Взаимодействия»
│   │   ├── models.py             # Tag, Reaction, Profile
│   │   ├── views.py              # TagListView, toggle_reaction
│   │   ├── urls.py               # Маршруты (namespace='interactions')
│   │   ├── admin.py              # Админка тегов/реакций/профилей
│   │   ├── signals.py            # Автосоздание профиля
│   │   ├── apps.py               # InteractionsConfig (подключает сигналы)
│   │   └── migrations/
│   ├── pages/                    # Приложение «Статические страницы»
│   │   ├── views.py              # TemplateView: about, rules, ошибки
│   │   ├── urls.py               # Маршруты (namespace='pages')
│   │   ├── apps.py               # PagesConfig
│   │   └── migrations/
│   ├── templates/                # HTML-шаблоны
│   │   ├── base.html             # Базовый каркас страницы
│   │   ├── blog/                 # index, detail, category, create, comment…
│   │   ├── includes/             # Переиспользуемые фрагменты
│   │   ├── interactions/         # tag_list.html
│   │   ├── pages/                # about, rules, 403/404/500
│   │   └── registration/         # Шаблоны входа/регистрации/сброса пароля
│   └── static_dev/               # Исходная статика (CSS, favicon, лого)
├── tests/                        # Тесты (pytest)
├── docs/                         # ← эта документация
├── requirements.txt              # Зависимости
├── setup.cfg                     # Конфигурация flake8
├── pytest.ini                    # Конфигурация pytest
└── README.md                     # Корневой README со ссылкой на docs/
```

## Разбор ключевых модулей

### Конфигурация проекта — `blogicum/blogicum/`

| Файл | Назначение | Подробности |
|---|---|---|
| [`settings.py`](../../blogicum/blogicum/settings.py) | Все настройки | Разбор — в [Справочнике настроек](../reference/settings.md) |
| [`urls.py`](../../blogicum/blogicum/urls.py) | Корневая маршрутизация | Подключает приложения, sitemap, фид, handler'ы ошибок |
| [`wsgi.py`](../../blogicum/blogicum/wsgi.py) | Синхронная точка входа | Используется `runserver` и продакшн-серверами |
| [`asgi.py`](../../blogicum/blogicum/asgi.py) | Асинхронная точка входа | Для ASGI-серверов (Daphne/Uvicorn) |

### Приложение `blog` — ядро

| Файл | Отвечает за |
|---|---|
| [`models.py`](../../blogicum/blog/models.py) | Структуру контента |
| [`views.py`](../../blogicum/blog/views.py) | Логику отображения и изменения контента |
| [`utils.py`](../../blogicum/blog/utils.py) | Переиспользуемые запросы и пагинацию |
| [`forms.py`](../../blogicum/blog/forms.py) | Валидацию пользовательского ввода |
| [`admin.py`](../../blogicum/blog/admin.py) | Управление контентом из админки |
| [`feeds.py`](../../blogicum/blog/feeds.py), [`sitemaps.py`](../../blogicum/blog/sitemaps.py) | SEO-инфраструктуру |
| [`templatetags/blog_tags.py`](../../blogicum/blog/templatetags/blog_tags.py) | Помощники для шаблонов |
| [`management/commands/seed_demo.py`](../../blogicum/blog/management/commands/seed_demo.py) | Демо-данные одной командой |

### Приложение `interactions`

| Файл | Отвечает за |
|---|---|
| [`models.py`](../../blogicum/interactions/models.py) | Теги, реакции, профили |
| [`views.py`](../../blogicum/interactions/views.py) | Список постов по тегу, переключение реакции |
| [`signals.py`](../../blogicum/interactions/signals.py) | Создание профиля при регистрации |
| [`admin.py`](../../blogicum/interactions/admin.py) | Админку новых сущностей |

### Приложение `pages`

Содержит только [`views.py`](../../blogicum/pages/views.py) и
[`urls.py`](../../blogicum/pages/urls.py). Все представления — наследники
`TemplateView`, поэтому отдельные модели и формы не нужны.

### Каталог шаблонов — `templates/`

Шаблоны организованы по принципу «один подкаталог на приложение»:

| Каталог | Содержимое |
|---|---|
| `blog/` | Страницы блога: `index.html`, `detail.html`, `category.html`, `create.html`, `comment.html`, `profile.html`, `user.html` |
| `includes/` | Фрагменты, подключаемые через `{% include %}`: карточка поста, комментарии, пагинатор, шапка/подвал, категории, популярные посты |
| `pages/` | Статические страницы и страницы ошибок |
| `registration/` | Стандартные страницы `django.contrib.auth` |
| `interactions/` | `tag_list.html` |

Базовый каркас [`base.html`](../../blogicum/templates/base.html) определяет блоки
`title` и `content`, подключает Bootstrap и выводит flash-сообщения.

## Что читать дальше

- [Жизненный цикл запроса](request-lifecycle.md) — как модули взаимодействуют
  во время обработки запроса.
- [Модель данных](data-model.md) — связи между сущностями.
