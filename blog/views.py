from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.shortcuts import get_object_or_404
from .models import Post, Comment, Category
from .serializers import PostSerializer, CommentSerializer, CategorySerializer, RegisterSerializer
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.conf import settings
from django.urls import reverse
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

class RegisterAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token = default_token_generator.make_token(user)
        uid = user.pk
        activation_link = request.build_absolute_uri(
            reverse('activate', kwargs={'uid': uid, 'token': token})
        )
        send_mail(
            'Подтверждение регистрации',
            f'Перейдите по ссылке для активации: {activation_link}',
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=False,
        )
        return Response({'detail': 'Письмо с подтверждением отправлено на email.'}, status=status.HTTP_201_CREATED)


class ActivateAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, uid, token):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        try:
            user = User.objects.get(pk=uid)
        except User.DoesNotExist:
            return Response({'detail': 'Пользователь не найден.'}, status=status.HTTP_404_NOT_FOUND)
        if user.is_active:
            return Response({'detail': 'Пользователь уже активирован.'}, status=status.HTTP_400_BAD_REQUEST)
        if default_token_generator.check_token(user, token):
            user.is_active = True
            user.save()
            # Можно сразу выдать JWT токен после активации
            refresh = RefreshToken.for_user(user)
            return Response({
                'detail': 'Аккаунт активирован.',
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            })
        return Response({'detail': 'Ссылка недействительна или устарела.'}, status=status.HTTP_400_BAD_REQUEST)
class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

from .permissions import IsOwnerOrReadOnly

class PostViewSet(viewsets.ModelViewSet):
    @action(detail=False, methods=['get'], url_path='popular')
    def popular(self, request):
        from django.core.cache import cache
        cache_key = 'popular_posts'
        posts = cache.get(cache_key)
        if not posts:
            qs = Post.objects.filter(is_published=True).annotate(num_comments=models.Count('comments')).order_by('-num_comments', '-created_at')[:10]
            posts = PostSerializer(qs, many=True).data
            cache.set(cache_key, posts, timeout=60*5)  # 5 минут
        return Response(posts)

    queryset = Post.objects.all()
    serializer_class = PostSerializer
    permission_classes = [IsOwnerOrReadOnly]
    filterset_fields = ['author', 'categories', 'is_published']
    search_fields = ['title', 'body', 'author__username', 'categories__name']
    ordering_fields = ['created_at', 'updated_at', 'title']

    def get_queryset(self):
        if self.request.user.is_authenticated:
            return Post.objects.all()
        return Post.objects.filter(is_published=True)


    def perform_create(self, serializer):
        categories = self.request.data.get('category_ids', [])
        post = serializer.save(author=self.request.user)
        if categories:
            post.categories.set(categories)


    def perform_update(self, serializer):
        categories = self.request.data.get('category_ids', [])
        post = serializer.save(author=self.request.user)
        if categories is not None:
            post.categories.set(categories)

    @action(detail=True, methods=['get', 'post'], url_path='comments')
    def comments(self, request, pk=None):
        post = self.get_object()
        if request.method == 'GET':
            comments = post.comments.all()
            serializer = CommentSerializer(comments, many=True)
            return Response(serializer.data)
        elif request.method == 'POST':
            serializer = CommentSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save(author=request.user, post=post)
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [IsOwnerOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def get_queryset(self):
        return Comment.objects.all()
