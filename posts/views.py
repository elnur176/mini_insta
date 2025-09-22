from rest_framework import generics, permissions, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Post, Comment
from .serializers import PostSerializer, CommentSerializer

class PostListCreateView(generics.ListCreateAPIView):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

class PostDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_update(self, serializer):
        if self.request.user != self.get_object().author:
            raise PermissionDenied("Вы не можете редактировать чужой пост.")
        serializer.save()

    def perform_destroy(self, instance):
        if self.request.user != instance.author:
            raise PermissionDenied("Вы не можете удалить чужой пост.")
        instance.delete()


class LikePostView(APIView):
    """Лайк/анлайк поста"""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        post = get_object_or_404(Post, pk=pk)
        
        if post.is_liked_by(request.user):
            post.likes.remove(request.user)
            message = "Лайк убран"
        else:
            post.likes.add(request.user)
            message = "Пост лайкнут"
        
        return Response({
            "message": message,
            "likes_count": post.likes_count,
            "is_liked": post.is_liked_by(request.user)
        }, status=status.HTTP_200_OK)


class CommentListCreateView(generics.ListCreateAPIView):
    """Список комментариев к посту и создание нового комментария"""
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        post_id = self.kwargs['post_id']
        return Comment.objects.filter(post_id=post_id)

    def perform_create(self, serializer):
        post = get_object_or_404(Post, pk=self.kwargs['post_id'])
        serializer.save(author=self.request.user, post=post)


class CommentDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Детали, редактирование и удаление комментария"""
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        return Comment.objects.filter(post_id=self.kwargs['post_id'])

    def perform_update(self, serializer):
        if self.request.user != self.get_object().author:
            raise PermissionDenied("Вы не можете редактировать чужой комментарий.")
        serializer.save()

    def perform_destroy(self, instance):
        if self.request.user != instance.author:
            raise PermissionDenied("Вы не можете удалить чужой комментарий.")
        instance.delete()


class FeedView(generics.ListAPIView):
    """Лента новостей с постами от подписок"""
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Получаем пользователей, на которых подписан текущий пользователь
        following_users = self.request.user.profile.following.values_list('user', flat=True)
        # Добавляем посты от самого пользователя
        following_users = list(following_users) + [self.request.user.id]
        
        return Post.objects.filter(author_id__in=following_users).select_related('author').prefetch_related('likes', 'comments')