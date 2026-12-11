"""Формы приложения blog."""
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserChangeForm

from .models import Comment, Post


User = get_user_model()


class PostForm(forms.ModelForm):
    """Форма создания и редактирования публикации.

    Поля ``author``, ``created_at`` и ``is_published`` исключены:
    автор проставляется на сервере, а служебные поля недоступны
    пользователю.
    """

    class Meta:
        model = Post
        exclude = (
            'author',
            'created_at',
            'is_published',
        )


class CommentForm(forms.ModelForm):
    """Форма создания и редактирования комментария.

    Пользователю доступно только поле ``text``; привязки к публикации
    и автору задаются в представлении.
    """

    class Meta:
        model = Comment
        fields = ('text',)


class UserEditForm(UserChangeForm):
    """Форма редактирования профиля пользователя."""

    class Meta(UserChangeForm.Meta):
        model = User
        fields = (
            'first_name',
            'last_name',
            'username',
            'email',
        )
