from django.shortcuts import render, get_object_or_404, redirect
from .models import Post, Comment
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status, viewsets, permissions
from .serializers import PostSerializer, CommentSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import permission_classes
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter



def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')  # Django default login URL
    else:
        form = UserCreationForm()

    return render(request, 'signup.html', {'form': form})

def home(request):

    query = request.GET.get('q')  # ?q=django

    posts = Post.objects.all().order_by('-created_at')

    if query:
        posts = posts.filter(title__icontains=query) | posts.filter(content__icontains=query)
    
    paginator = Paginator(posts, 5)  # 5 posts per page

    page_number = request.GET.get('page')  # ?page=2

    page_obj = paginator.get_page(page_number)

    return render(request, 'home.html', {
        'page_obj': page_obj
    })

def post_detail(request, id):
    post = get_object_or_404(Post, id=id)
    comments = post.comments.all().order_by('-created_at')

    return render(request, 'post_detail.html', {
        'post': post,
        'comments': comments
    })

@login_required
def create_post(request):
    if request.method == "POST":
        title = request.POST.get('title')
        content = request.POST.get('content')
        # author = request.POST.get('author')

        Post.objects.create(
            title=title,
            content=content,
            author=request.user 
        )
        return redirect('home')

    return render(request, 'create_post.html')

@login_required
def update_post(request, id):
    post = get_object_or_404(Post, id=id)

    if post.author != request.user:
        return redirect('home')

    if request.method == "POST":
        post.title = request.POST.get('title')
        post.content = request.POST.get('content')
        post.author = request.user
        post.save()
        return redirect('post_detail', id=post.id)

    return render(request, 'update_post.html', {'post': post})

@login_required
def delete_post(request, id):
    post = get_object_or_404(Post, id=id)

    if post.author != request.user:
        return redirect('home')
    
    post.delete()
    return redirect('home')

@login_required
def add_comment(request, id):
    post = get_object_or_404(Post, id=id)

    if request.method == "POST":
        content = request.POST.get('content')

        Comment.objects.create(
            post=post,
            user=request.user,
            content=content
        )

    return redirect('post_detail', id=post.id)


@login_required
def edit_comment(request, id):
    comment = get_object_or_404(Comment, id=id)

    # Only owner can edit
    if comment.user != request.user:
        return redirect('home')

    if request.method == "POST":
        content = request.POST.get('content')

        # Basic validation
        if not content or not content.strip():
            error = "Comment cannot be empty"
            return render(request, 'edit_comment.html', {
                'comment': comment,
                'error': error
            })

        comment.content = content
        comment.save()

        return redirect('post_detail', id=comment.post.id)

    return render(request, 'edit_comment.html', {'comment': comment})


@login_required
def delete_comment(request, id):
    comment = get_object_or_404(Comment, id=id)

    if comment.user != request.user:
        return redirect('home')

    if request.method == "POST":
        post_id = comment.post.id
        comment.delete()
        return redirect('post_detail', id=post_id)

    return render(request, 'delete_comment.html', {'comment': comment})


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def post_list_create(request):

    if request.method == 'GET':
        posts = Post.objects.all().order_by('-created_at')
        serializer = PostSerializer(posts, many=True)
        return Response(serializer.data)

    if request.method == 'POST':
        serializer = PostSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(author=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

from django.shortcuts import get_object_or_404

@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def post_detail_api(request, id):

    post = get_object_or_404(Post, id=id)

    if request.method == 'GET':
        serializer = PostSerializer(post)
        return Response(serializer.data)

    if request.method == 'PUT':
        serializer = PostSerializer(post, data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors)

    if request.method == 'DELETE':
        post.delete()
        return Response({"message": "Deleted successfully"})
    

class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all().order_by('-created_at')
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ['title', 'content']
    def perform_create(self, serializer):
        serializer.save(author=self.request.user)



