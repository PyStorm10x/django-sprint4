"""Модели приложения blog: категории, локации, публикации и комментарии."""
from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()

MAX_LENGTH = 256
STR_LENGTH = 15


class PublishedModel(models.Model):
    """Абстрактная модель с полями публикации и даты создания.

    Наследуется сущностями, которые можно публиковать и снимать с
    публикации. Собственной таблицы не создаёт.
    """

    is_published = models.BooleanField(
        'Опубликовано',
        default=True,
        help_text='Снимите галочку, чтобы скрыть публикацию.',
    )
    created_at = models.DateTimeField(
        'Добавлено',
        auto_now_add=True,
    )

    class Meta:
        abstract = True


class Category(PublishedModel):
    """Категория (рубрика), к которой относится публикация."""

    title = models.CharField(
        'Заголовок',
        max_length=MAX_LENGTH,
    )
    description = models.TextField(
        'Описание',
    )
    slug = models.SlugField(
        'Идентификатор',
        unique=True,
        help_text=(
            'Идентификатор страницы для URL; '
            'разрешены символы латиницы, цифры, '
            'дефис и подчёркивание.'
        ),
    )

    class Meta:
        verbose_name = 'категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        """Возвращает заголовок категории, обрезанный до STR_LENGTH."""
        return self.title[:STR_LENGTH]


class Location(PublishedModel):
    """Место, к которому привязана публикация."""

    name = models.CharField(
        'Название места',
        max_length=MAX_LENGTH,
    )

    class Meta:
        verbose_name = 'местоположение'
        verbose_name_plural = 'Местоположения'

    def __str__(self):
        """Возвращает название места, обрезанное до STR_LENGTH."""
        return self.name[:STR_LENGTH]


class Post(PublishedModel):
    """Публикация (запись) блога."""

    title = models.CharField(
        'Заголовок',
        max_length=MAX_LENGTH,
    )
    text = models.TextField(
        'Текст',
    )
    pub_date = models.DateTimeField(
        'Дата и время публикации',
        help_text=(
            'Если установить дату и время в будущем — '
            'можно делать отложенные публикации.'
        ),
    )
    author = models.ForeignKey(
        User,
        verbose_name='Автор публикации',
        on_delete=models.CASCADE,
        related_name='posts',
    )
    location = models.ForeignKey(
        Location,
        verbose_name='Местоположение',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='posts',
    )
    category = models.ForeignKey(
        Category,
        verbose_name='Категория',
        on_delete=models.SET_NULL,
        null=True,
        related_name='posts',
    )
    image = models.ImageField(
        'Изображение',
        upload_to='posts_images',
        blank=True,
    )

    class Meta:
        verbose_name = 'публикация'
        verbose_name_plural = 'Публикации'
        ordering = ('-pub_date',)

    def __str__(self):
        """Возвращает заголовок публикации, обрезанный до STR_LENGTH."""
        return self.title[:STR_LENGTH]


class Comment(models.Model):
    """Комментарий пользователя к публикации."""

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Публикация',
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Автор',
    )
    text = models.TextField(
        'Текст комментария',
    )
    created_at = models.DateTimeField(
        'Дата публикации',
        auto_now_add=True,
    )

    class Meta:
        verbose_name = 'комментарий'
        verbose_name_plural = 'Комментарии'
        ordering = ('created_at',)

    def __str__(self):
        """Возвращает текст комментария, обрезанный до STR_LENGTH."""
        return self.text[:STR_LENGTH]
