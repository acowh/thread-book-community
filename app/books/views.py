from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import (
    require_http_methods,
    require_safe,
    require_POST,
)
from django.contrib.auth.decorators import login_required

from accounts.models import Category
from .models import Book, Thread, Comment
from .forms import ThreadForm, CommentForm
from .utils import (
    generate_image_with_openai,
)
from django.urls import reverse
from .recommend import get_similar_book_ids

# Index 페이지
@require_safe
def index(request):
    books = Book.objects.all()
    categories = Category.objects.all()
    context = {
        'books': books,
        'categories': categories,
    }
    return render(request, 'books/index.html', context)

# 장르별 필터링
@require_safe
def filter_category(request):
    category_name = request.GET.get('category', '')

    books = Book.objects.all()
    if category_name:
        books = books.filter(category__name=category_name)
    data = [
        {
            'id': book.pk,
            'title': book.title,
            'description': book.description,
            'cover': book.cover,
        }
        for book in books
    ]
    return JsonResponse({'books':data})

@require_safe
def detail(request, book_pk):
    book = get_object_or_404(Book, pk=book_pk)

    recommended_ids = get_similar_book_ids(book.pk)
    recommended = Book.objects.in_bulk(recommended_ids)
    recommended_books = [recommended[pk] for pk in recommended_ids if pk in recommended]

    context = {
        "book": book,
        "recommended_books": recommended_books,
    }
    return render(request, "books/detail.html", context)

@login_required
@require_http_methods(["GET", "POST"])
def thread_create(request, book_pk):
    book = Book.objects.get(pk=book_pk)
    if request.method == "POST":
        form = ThreadForm(request.POST, request.FILES)
        if form.is_valid():
            thread = form.save(commit=False)
            thread.book = book
            thread.user = request.user
            thread.save()

            generated_image_path = generate_image_with_openai(thread.title, thread.content, book.title, book.author)
            if generated_image_path:
                thread.cover_img = generated_image_path
                thread.save()
                
            return redirect("books:thread_detail", book.pk, thread.pk)
    else:
        form = ThreadForm()
    context = {
        "form": form,
        "book": book,
    }
    return render(request, "books/thread_create.html", context)


@login_required
@require_safe
def thread_detail(request, book_pk, thread_pk):
    book = Book.objects.get(pk=book_pk)
    thread = Thread.objects.get(pk=thread_pk)
    comment_form = CommentForm()
    context = {
        "book" : book,
        "thread": thread,
        "comment_form" : comment_form,
    }
    return render(request, "books/thread_detail.html", context)



@login_required
@require_http_methods(["GET", "POST"])
def thread_update(request, book_pk, thread_pk):
    book = Book.objects.get(pk=book_pk)
    thread = Thread.objects.get(pk=thread_pk)
    comment_form = CommentForm(request.POST)
    if thread.user == request.user:
        if request.method == "POST":
            form = ThreadForm(request.POST, request.FILES, instance=thread)
            if form.is_valid():
                form.save()  
                return redirect('books:thread_detail', book_pk=book.pk, thread_pk=thread.pk)
        else:
            form = ThreadForm(instance=thread)
    else :
        return redirect('books:index') 
    context = {
        "form": form,
        "book": book,
        "comment_form" : comment_form,
    }
    return render(request, "books/thread_update.html", context)


@login_required
@require_POST
def thread_delete(request, book_pk, thread_pk):
    thread = Thread.objects.get(pk=thread_pk)
    if thread.user == request.user:
        thread.delete()
    return redirect("books:detail", book_pk)


# 쓰레드 좋아요 비동기 처리
@require_POST
def likes(request, book_pk, thread_pk):
    if not request.user.is_authenticated:
        return JsonResponse({'error':'로그인이 필요합니다.'}, status = 401)
    thread = get_object_or_404(Thread, pk=thread_pk)

    if thread.likes.filter(pk=request.user.pk).exists():
        thread.likes.remove(request.user)
        if_liked = False
    else:
        thread.likes.add(request.user)
        is_liked = True
    return JsonResponse({
        'is_liked':is_liked,
        'likes_count':thread.likes.count(),
    })

# 쓰레드 댓글 비동기 처리
@require_POST
def create_comment(request, book_pk, thread_pk):
    if not request.user.is_authenticated:
        return JsonResponse({'error':'로그인이 필요합니다.'}, status=401)

    thread = get_object_or_404(Thread, pk=thread_pk)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.thread = thread
        comment.user = request.user
        comment.save()
        return JsonResponse({
            'comment_id' : comment.pk,
            'content' : comment.content,
            'username' : comment.user.username,
            'profile_url' : reverse('accounts:profile', args=[comment.user.username]),
            'delete_url' : reverse('books:delete_comment', args=[book_pk, comment.pk]),
        })
    return JsonResponse({'errors':form.errors}, status=400)

@require_POST
def delete_comment(request, book_pk, comment_pk):
    if not request.user.is_authenticated:
        return JsonResponse({'error':'로그인이 필요합니다.'}, status=401)
    comment = get_object_or_404(Comment, pk=comment_pk)
    if comment.user != request.user:
        return JsonResponse({'error':'본인 댓글만 삭제할 수 있습니다.'}, status = 403)
    
    comment.delete()
    return JsonResponse({'comment_id':comment_pk})