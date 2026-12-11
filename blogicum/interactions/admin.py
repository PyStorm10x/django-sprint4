"""Регистрация моделей приложения interactions в админке."""
from django.contrib import admin

from .models import Profile, Reaction, Tag


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    """Админка тегов."""

    list_display = ('title', 'slug', 'created_at')
    search_fields = ('title',)
    list_filter = ('created_at',)
    filter_horizontal = ('posts',)


@admin.register(Reaction)
class ReactionAdmin(admin.ModelAdmin):
    """Админка реакций."""

    list_display = (
        'user',
        'kind',
        'content_type',
        'object_id',
        'created_at',
    )
    list_filter = ('kind', 'content_type', 'created_at')
    search_fields = ('user__username',)
    date_hierarchy = 'created_at'
    autocomplete_fields = ('user',)
    readonly_fields = ('created_at',)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    """Админка профилей."""

    list_display = ('user', 'website')
    search_fields = ('user__username',)
