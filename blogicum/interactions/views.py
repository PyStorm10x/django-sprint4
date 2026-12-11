"""Представления приложения interactions."""
from django.apps import apps
from django.contrib.auth.decorators import login_required
from django.contrib.contenttypes.models import ContentType
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.views.generic import ListView

from blog.utils import annotate_and_order_posts, get_published_posts

from .models import Reaction, Tag

REACTION_TARGETS = {
    'post': ('blog', 'Post'),
    'comment': ('blog', 'Comment'),
}


class TagListView(ListView):
    """Список опубликованных постов с заданным тегом (CBV)."""

    template_name = 'interactions/tag_list.html'
    context_object_name = 'post_list'
    paginate_by = 10

    def get_queryset(self):
        """Возвращает опубликованные посты, помеченные заданным тегом."""
        self.tag = get_object_or_404(Tag, slug=self.kwargs['slug'])
        return annotate_and_order_posts(
            get_published_posts().filter(tags=self.tag)
        )

    def get_context_data(self, **kwargs):
        """Добавляет найденный тег в контекст шаблона."""
        context = super().get_context_data(**kwargs)
        context['tag'] = self.tag
        return context


@login_required
def toggle_reaction(request, content_type, object_id):
    """Ставит или снимает реакцию пользователя на объект."""
    if request.method != 'POST':
        raise Http404
    target = REACTION_TARGETS.get(content_type)
    if target is None:
        raise Http404

    model = apps.get_model(*target)
    obj = get_object_or_404(model, pk=object_id)

    obj_type = ContentType.objects.get_for_model(obj)
    reaction = Reaction.objects.filter(
        user=request.user,
        content_type=obj_type,
        object_id=obj.pk,
        kind=Reaction.LIKE,
    ).first()

    if reaction:
        reaction.delete()
    else:
        Reaction.objects.create(
            user=request.user,
            content_type=obj_type,
            object_id=obj.pk,
            kind=Reaction.LIKE,
        )

    if content_type == 'comment':
        return redirect('blog:post_detail', post_id=obj.post_id)
    return redirect('blog:post_detail', post_id=obj.pk)
