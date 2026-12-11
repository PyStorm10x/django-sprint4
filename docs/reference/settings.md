# Справочник: настройки

Файл: [`blogicum/blogicum/settings.py`](../../blogicum/blogicum/settings.py).

Настройки разобраны по смысловым блокам: что задано, зачем и какие есть
замечания для продакшна.

---

## Базовые пути и режим

```python
BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = 'django-insecure-...'
DEBUG = True
```

- **`BASE_DIR`** — корень проекта; от него строятся пути к БД, статике, медиа.
- **`SECRET_KEY`** — ключ для криптоподписи (сессии, токены).
  ⚠️ В продакшне должен быть вынесен в переменную окружения и **не** храниться в
  репозитории.
- **`DEBUG = True`** — режим разработки: подробные ошибки и отдача медиа.
  ⚠️ В продакшне обязательно `False` (иначе утечка конфигурации).

**Почему в учебном проекте так:** код рассчитан на локальный запуск; тесты
принудительно ставят `DEBUG=False` фикстурой
[`enable_debug_false`](../../tests/conftest.py).

---

## `ALLOWED_HOSTS`

```python
ALLOWED_HOSTS = [
    'www.pystorm10x.pythonanywhere.com',
    'pystorm10x.pythonanywhere.com',
    'localhost', '127.0.0.1', 'testserver',
]
```

- **Назначение:** список хостов, которые Django готов обслуживать (защита от
  Host-заголовочных атак).
- **Почему есть `testserver`:** тестовый клиент Django использует этот хост.

---

## `INSTALLED_APPS`

```python
INSTALLED_APPS = [
    'django.contrib.admin', 'django.contrib.auth',
    'django.contrib.contenttypes', 'django.contrib.sessions',
    'django.contrib.messages', 'django.contrib.staticfiles',
    'django.contrib.sites', 'django.contrib.sitemaps',
    'blog.apps.BlogConfig',
    'pages.apps.PagesConfig',
    'interactions.apps.InteractionsConfig',
    'django_bootstrap5',
]
```

- **Стандартные приложения** дают админку, аутентификацию, сессии, сообщения,
  статику, фреймворк contenttypes, карты сайта.
- **`django.contrib.sites` + `sitemaps`** — инфраструктура карт сайта.
- **Свои приложения** подключены через классы `*Config` (а не строками) —
  это позволяет использовать `verbose_name` и хук `ready()`
  (см. [`InteractionsConfig`](signals.md)).
- **`django_bootstrap5`** — отрисовка форм и вёрстка.
- **`SITE_ID = 1`** — идентификатор сайта для фреймворка `sites`.

---

## `MIDDLEWARE`

```python
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]
```

Порядок **важен** — middleware обрабатывает запрос сверху вниз:

| Middleware | Роль |
|---|---|
| `SecurityMiddleware` | HTTP-заголовки безопасности |
| `SessionMiddleware` | Доступ к `request.session` |
| `CommonMiddleware` | Обработка URL (APPEND_SLASH и т.п.) |
| `CsrfMiddleware` | Защита от CSRF |
| `AuthenticationMiddleware` | Добавляет `request.user` |
| `MessageMiddleware` | Поддержка `messages` |
| `XFrameOptionsMiddleware` | Защита от clickjacking |

**Почему `AuthenticationMiddleware` после `SessionMiddleware`:** пользователь
восстанавливается из сессии, поэтому сессии должны быть доступны раньше.

---

## Шаблоны

```python
TEMPLATES_DIR = BASE_DIR / 'templates'

TEMPLATES = [{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [TEMPLATES_DIR],
    'APP_DIRS': True,
    'OPTIONS': {
        'context_processors': [
            ...стандартные...,
            'blog.context_processors.site_context',
        ],
    },
}]
```

- **`DIRS`** — глобальный каталог шаблонов проекта.
- **`APP_DIRS = True`** — поиск шаблонов внутри приложений.
- **Собственный контекст-процессор `site_context`** добавляет в каждый шаблон
  `SITE_TITLE`, `SITE_DESCRIPTION`, `DEBUG_MODE`.

---

## База данных

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

**Почему SQLite:** учебный проект — не требует отдельного сервера. Для
продакшна обычно используют PostgreSQL.

---

## Валидация паролей

```python
AUTH_PASSWORD_VALIDATORS = [
    UserAttributeSimilarityValidator,
    MinimumLengthValidator,
    CommonPasswordValidator,
    NumericPasswordValidator,
]
```

**Почему стандартный набор:** защищает от слабых и слишком простых паролей
без собственного кода.

---

## Интернационализация

```python
LANGUAGE_CODE = 'ru-RU'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True
```

- **`ru-RU`** — русскоязычный интерфейс и форматы дат.
- **`USE_TZ = True`** — работа с «осведомлённым» временем. Поэтому во всех
  сравнениях дат используется `django.utils.timezone.now()`
  (см. [`utils.py`](utils.md)).

---

## Статика и медиа

```python
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static_dev']

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'
```

- **`static_dev`** — исходная статика (CSS, favicon, лого).
- **`MEDIA_*`** — загружаемые пользователем файлы (обложки постов, аватары).
- **Отдача медиа** подключена только при `DEBUG=True` в
  [`urls.py`](../../blogicum/blogicum/urls.py).

---

## Почта

```python
EMAIL_BACKEND = 'django.core.mail.backends.filebased.EmailBackend'
EMAIL_FILE_PATH = BASE_DIR / 'sent_emails'
```

**Почему файловый backend:** в разработке письма (например, сброса пароля)
сохраняются в файлы, а не отправляются реально. Это удобно для отладки и
проверяется тестами [`test_emails.py`](../../tests/test_emails.py).

---

## Аутентификация

```python
LOGIN_URL = '/auth/login/'
LOGIN_REDIRECT_URL = '/'
```

- **`LOGIN_URL`** — куда перенаправляет `@login_required` и `LoginRequiredMixin`.
- **`LOGIN_REDIRECT_URL`** — куда попадает пользователь после входа.

---

## Кэширование

```python
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'blogicum-cache',
    }
}
```

**Почему `LocMemCache`:** локальный кэш в памяти процесса — подходит для
разработки и тестов; в продакшне заменяется на Redis/Memcached.

---

## Логирование

```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {'verbose': {'format': '{levelname} {asctime} {name} {message}', 'style': '{'}},
    'handlers': {'console': {'class': 'logging.StreamHandler', 'formatter': 'verbose'}},
    'loggers': {
        'django': {'handlers': ['console'], 'level': 'INFO'},
        'blog': {'handlers': ['console'], 'level': 'DEBUG'},
    },
}
```

- **Формат `verbose`** — уровень, время, имя логгера, сообщение.
- **Отдельный логгер `blog`** с уровнем `DEBUG` — для собственных сообщений
  приложения; `django` — на уровне `INFO`.

**Почему так:** раздельные уровни позволяют отлаживать свой код подробно, не
заваливая консоль отладочным выводом фреймворка.

## Что читать дальше

- [Обзор архитектуры](../architecture/overview.md) — как настройки влияют на
  систему.
- [ADR-0010](../adr/0010-caching-logging-settings.md) — обоснование кэша и
  логирования.
