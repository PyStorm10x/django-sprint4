"""Модели приложения interactions: теги, реакции, профили."""
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models

from blog.models import Post

User = get_user_model()


class Tag(models.Model):
    """Тег, связывающий публикации (демонстрация M2M)."""

    title = models.CharField('Название', max_length=64, unique=True)
    slug = models.SlugField('Идентификатор', max_length=64, unique=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    posts = models.ManyToManyField(
        Post,
        related_name='tags',
        blank=True,
        verbose_name='Публикации',
    )

    class Meta:
        verbose_name = 'тег'
        verbose_name_plural = 'Теги'
        ordering = ('title',)

    def __str__(self):
        """Возвращает название тега."""
        return self.title


class ReactionQuerySet(models.QuerySet):
    """QuerySet с выборкой реакций по произвольному объекту."""

    def for_object(self, obj):
        """Возвращает реакции, привязанные к конкретному объекту."""
        return self.filter(
            content_type=ContentType.objects.get_for_model(obj),
            object_id=obj.pk,
        )


class Reaction(models.Model):
    """Реакция на любой объект (демонстрация contenttypes)."""

    LIKE = 'like'
    DISLIKE = 'dislike'
    KIND_CHOICES = (
        (LIKE, 'Нравится'),
        (DISLIKE, 'Не нравится'),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reactions',
        verbose_name='Пользователь',
    )
    kind = models.CharField(
        'Тип реакции',
        max_length=10,
        choices=KIND_CHOICES,
        default=LIKE,
    )
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        verbose_name='Тип объекта',
    )
    object_id = models.PositiveIntegerField('ID объекта')
    content_object = GenericForeignKey('content_type', 'object_id')
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    objects = ReactionQuerySet.as_manager()

    class Meta:
        verbose_name = 'реакция'
        verbose_name_plural = 'Реакции'
        ordering = ('-created_at',)
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'content_type', 'object_id', 'kind'),
                name='unique_user_reaction_per_object',
            ),
        ]

    def __str__(self):
        """Возвращает описание реакции: пользователь, объект, тип."""
        return f'{self.user} → {self.content_object} ({self.kind})'


class Profile(models.Model):
    """Дополнительные данные пользователя (OneToOne + signal)."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name='Пользователь',
    )
    bio = models.TextField('О себе', blank=True)
    website = models.URLField('Сайт', blank=True)
    avatar = models.ImageField(
        'Аватар',
        upload_to='avatars',
        blank=True,
    )

    class Meta:
        verbose_name = 'профиль'
        verbose_name_plural = 'Профили'

    def __str__(self):
        """Возвращает описание профиля."""
        return f'Профиль {self.user}'
