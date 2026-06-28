from http import HTTPStatus

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.db.models import Count
from django.http import Http404
from django.utils import timezone
from django.views.generic import FormView
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy

from .models import Category, Post, Comment
from .forms import PostForm, CommentForm, UserEditForm
from .utils import get_published_posts

User = get_user_model()

POSTS_PER_PAGE = 10


def _annotate_and_order_posts(queryset):
    """
    Добавляет аннотацию количества комментариев и сортирует по дате публикации.
    """
    return queryset.annotate(
        comment_count=Count('comments')).order_by('-pub_date')


def _paginate_posts(post_list, request):
    """Выполняет пагинацию списка постов."""
    paginator = Paginator(post_list, POSTS_PER_PAGE)
    page_number = request.GET.get('page')
    return paginator.get_page(page_number)


def page_not_found(request, exception):
    return render(request, 'pages/404.html', status=HTTPStatus.NOT_FOUND)


def csrf_failure(request, reason=""):
    return render(request, 'pages/403csrf.html', status=HTTPStatus.FORBIDDEN)


def server_error(request):
    return render(
        request,
        'pages/500.html',
        status=HTTPStatus.INTERNAL_SERVER_ERROR)


def profile(request, username):
    user = get_object_or_404(User, username=username)

    post_list = Post.objects.filter(author=user)
    post_list = _annotate_and_order_posts(post_list)

    page_obj = _paginate_posts(post_list, request)

    return render(request, 'blog/profile.html', {
        'profile': user,
        'page_obj': page_obj,
    })


def index(request):
    post_list = get_published_posts()
    post_list = _annotate_and_order_posts(post_list)

    page_obj = _paginate_posts(post_list, request)

    return render(
        request,
        'blog/index.html',
        {'page_obj': page_obj}
    )


def post_detail(request, post_id):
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
    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True
    )

    post_list = get_published_posts().filter(category=category)
    post_list = _annotate_and_order_posts(post_list)

    page_obj = _paginate_posts(post_list, request)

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
    form = PostForm(
        request.POST or None,
        request.FILES or None
    )

    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()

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
    post = get_object_or_404(Post, pk=post_id)

    if request.user != post.author:
        return redirect('blog:post_detail', post_id=post.id)

    if request.method == 'POST':
        post.delete()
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
    post = get_object_or_404(Post, pk=post_id)

    form = CommentForm(request.POST or None)

    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()

    return redirect('blog:post_detail', post_id=post.id)


@login_required
def edit_comment(request, post_id, comment_id):
    comment = get_object_or_404(Comment, pk=comment_id, post_id=post_id)

    if comment.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)

    form = CommentForm(request.POST or None, instance=comment)

    if form.is_valid():
        form.save()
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
    comment = get_object_or_404(Comment, pk=comment_id, post_id=post_id)

    if comment.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)

    if request.method == 'POST':
        comment.delete()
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
    form = UserEditForm(
        request.POST or None,
        instance=request.user
    )

    if request.method == 'POST' and form.is_valid():
        form.save()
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
    template_name = 'registration/registration_form.html'
    form_class = UserCreationForm
    success_url = reverse_lazy('login')

    def form_valid(self, form):
        form.save()
        return super().form_valid(form)
