"""Представления приложения blog."""
from http import HTTPStatus

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import FormView

from .forms import CommentForm, PostForm, UserEditForm
from .models import Category, Comment, Post
from .utils import (
    annotate_and_order_posts,
    get_published_posts,
    paginate_posts,
)

User = get_user_model()


def page_not_found(request, exception):
    """Возвращает страницу ошибки 404."""
    return render(request, 'pages/404.html', status=HTTPStatus.NOT_FOUND)


def csrf_failure(request, reason=""):
    """Возвращает страницу ошибки 403 при сбое проверки CSRF."""
    return render(request, 'pages/403csrf.html', status=HTTPStatus.FORBIDDEN)


def server_error(request):
    """Возвращает страницу ошибки 500."""
    return render(
        request,
        'pages/500.html',
        status=HTTPStatus.INTERNAL_SERVER_ERROR
    )


def profile(request, username):
    """Показывает профиль пользователя и список его публикаций."""
    user = get_object_or_404(User, username=username)

    post_list = Post.objects.filter(author=user)
    post_list = annotate_and_order_posts(post_list)

    page_obj = paginate_posts(post_list, request)

    return render(request, 'blog/profile.html', {
        'profile': user,
        'page_obj': page_obj,
    })


def index(request):
    """Показывает ленту опубликованных публикаций."""
    post_list = get_published_posts()
    post_list = annotate_and_order_posts(post_list)

    page_obj = paginate_posts(post_list, request)

    return render(
        request,
        'blog/index.html',
        {'page_obj': page_obj}
    )


def post_detail(request, post_id):
    """Показывает публикацию и её комментарии.

    Публикация видна всем, если она опубликована, дата публикации
    наступила и категория опубликована; автор видит её в любом случае.
    """
    post = get_object_or_404(Post, pk=post_id)

    is_visible = (
        post.is_published
        and post.pub_date <= timezone.now()
        and post.category.is_published
    )

    if not is_visible and request.user != post.author:
        raise Http404()

    comments = post.comments.select_related('author').order_by('created_at')

    return render(
        request,
        'blog/detail.html',
        {
            'post': post,
            'comments': comments,
            'form': CommentForm(),
        }
    )


def category_posts(request, category_slug):
    """Показывает опубликованные публикации выбранной категории."""
    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True
    )

    post_list = get_published_posts().filter(category=category)
    post_list = annotate_and_order_posts(post_list)

    page_obj = paginate_posts(post_list, request)

    return render(
        request,
        'blog/category.html',
        {
            'category': category,
            'page_obj': page_obj,
        }
    )


@login_required
def create_post(request):
    """Создаёт публикацию от имени текущего пользователя."""
    form = PostForm(
        request.POST or None,
        request.FILES or None
    )

    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()

        messages.success(request, 'Публикация создана.')
        return redirect(
            'blog:profile',
            username=request.user.username
        )

    return render(
        request,
        'blog/create.html',
        {
            'form': form,
        }
    )


@login_required
def edit_post(request, post_id):
    """Редактирует публикацию; доступно только её автору."""
    post = get_object_or_404(Post, pk=post_id)

    if request.user != post.author:
        return redirect('blog:post_detail', post_id=post.id)

    form = PostForm(
        request.POST or None,
        request.FILES or None,
        instance=post
    )

    if form.is_valid():
        form.save()
        messages.success(request, 'Публикация обновлена.')
        return redirect('blog:post_detail', post_id=post.id)

    return render(
        request,
        'blog/create.html',
        {
            'form': form,
            'is_edit': True,
            'post': post,
        }
    )


@login_required
def delete_post(request, post_id):
    """Удаляет публикацию после подтверждения; доступно автору."""
    post = get_object_or_404(Post, pk=post_id)

    if request.user != post.author:
        return redirect('blog:post_detail', post_id=post.id)

    if request.method == 'POST':
        post.delete()
        messages.success(request, 'Публикация удалена.')
        return redirect('blog:profile', username=request.user.username)

    return render(
        request,
        'blog/detail.html',
        {
            'post': post,
            'is_delete': True,
        }
    )


@login_required
def add_comment(request, post_id):
    """Добавляет комментарий к публикации от имени пользователя."""
    post = get_object_or_404(Post, pk=post_id)

    form = CommentForm(request.POST or None)

    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
        messages.success(request, 'Комментарий добавлен.')

    return redirect('blog:post_detail', post_id=post.id)


@login_required
def edit_comment(request, post_id, comment_id):
    """Редактирует комментарий; доступно только его автору."""
    comment = get_object_or_404(Comment, pk=comment_id, post_id=post_id)

    if comment.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)

    form = CommentForm(request.POST or None, instance=comment)

    if form.is_valid():
        form.save()
        messages.success(request, 'Комментарий обновлён.')
        return redirect('blog:post_detail', post_id=post_id)

    return render(
        request,
        'blog/comment.html',
        {
            'form': form,
            'comment': comment,
        }
    )


@login_required
def delete_comment(request, post_id, comment_id):
    """Удаляет комментарий после подтверждения; доступно автору."""
    comment = get_object_or_404(Comment, pk=comment_id, post_id=post_id)

    if comment.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)

    if request.method == 'POST':
        comment.delete()
        messages.success(request, 'Комментарий удалён.')
        return redirect('blog:post_detail', post_id=post_id)

    return render(
        request,
        'blog/comment.html',
        {
            'comment': comment,
            'is_delete': True,
        }
    )


@login_required
def edit_profile(request):
    """Редактирует профиль текущего пользователя."""
    form = UserEditForm(
        request.POST or None,
        instance=request.user
    )

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Профиль обновлён.')
        return redirect(
            'blog:profile',
            username=request.user.username
        )

    return render(
        request,
        'blog/user.html',
        {
            'form': form,
        }
    )


class RegistrationView(FormView):
    """Регистрирует нового пользователя через форму создания."""

    template_name = 'registration/registration_form.html'
    form_class = UserCreationForm
    success_url = reverse_lazy('login')

    def form_valid(self, form):
        """Сохраняет пользователя и выполняет редирект на вход."""
        form.save()
        return super().form_valid(form)
