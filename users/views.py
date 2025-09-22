from rest_framework.authtoken.models import Token
from rest_framework import generics

from django.contrib.auth import authenticate
from rest_framework.exceptions import PermissionDenied
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from django.shortcuts import get_object_or_404
from django.db.models import Q
from .models import Profile, User
from .serializers import UserSerializer, RegisterSerializers, ProfileSerializer
from django.shortcuts import render


class FollowersListView(APIView):

    def get(self, request, username):
        user = get_object_or_404(User, username=username)
        profile = get_object_or_404(Profile, user=user)
        followers = profile.followers.all()
        users = [p.user for p in followers]  # Получаем User из Profile
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class FollowingListView(APIView):
    """
    Список пользователей, на которых подписан пользователь
    """
    def get(self, request, username):
        user = get_object_or_404(User, username=username)
        profile = get_object_or_404(Profile, user=user)
        following = profile.following.all()
        users = [p.user for p in following]
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class FollowUserView(APIView):
    """
    Подписаться на пользователя
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, username):
        target_user = get_object_or_404(User, username=username)
        if request.user == target_user:
            return Response({"error": "Нельзя подписаться на себя."}, status=status.HTTP_400_BAD_REQUEST)

        target_profile = get_object_or_404(Profile, user=target_user)
        current_profile = get_object_or_404(Profile, user=request.user)

        if target_profile in current_profile.following.all():
            return Response({"detail": "Вы уже подписаны."}, status=status.HTTP_400_BAD_REQUEST)

        current_profile.following.add(target_profile)
        return Response({"detail": f"Вы подписались на {username}."}, status=status.HTTP_200_OK)


class UnfollowUserView(APIView):
    """
    Отписаться от пользователя
    """
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, username):
        target_user = get_object_or_404(User, username=username)
        if request.user == target_user:
            return Response({"error": "Нельзя отписаться от себя."}, status=status.HTTP_400_BAD_REQUEST)

        target_profile = get_object_or_404(Profile, user=target_user)
        current_profile = get_object_or_404(Profile, user=request.user)

        if target_profile not in current_profile.following.all():
            return Response({"detail": "Вы не подписаны на этого пользователя."}, status=status.HTTP_400_BAD_REQUEST)

        current_profile.following.remove(target_profile)
        return Response({"detail": f"Вы отписались от {username}."}, status=status.HTTP_200_OK)


class MyProfileAPI(APIView):
    """
    Получение профиля текущего пользователя
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        profile = get_object_or_404(Profile, user=request.user)
        serializer = UserSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)


class RegisterAPI(APIView):
    """
    Регистрация нового пользователя
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializers(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            # Создаем токен (если используешь токены)
            token, created = Token.objects.get_or_create(user=user)
            return Response({
                "user": UserSerializer(user).data,
                "token": token.key
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginAPI(APIView):
    """
    Вход пользователя
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        user = authenticate(request, username=email, password=password)
        if user is not None:
            token, created = Token.objects.get_or_create(user=user)
            return Response({
                "user": UserSerializer(user).data,
                "token": token.key
            }, status=status.HTTP_200_OK)
        return Response({"error": "Неверные учетные данные"}, status=status.HTTP_400_BAD_REQUEST)


class UserProfileAPI(APIView):
    """
    Просмотр профиля другого пользователя по username
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request, username):
        user = get_object_or_404(User, username=username)
        serializer = UserSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)


class FollowToggleView(APIView):
    """
    Переключатель подписки: подписаться или отписаться
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, username):
        target_user = get_object_or_404(User, username=username)
        if request.user == target_user:
            return Response({"error": "Нельзя подписаться на себя."}, status=status.HTTP_400_BAD_REQUEST)

        target_profile = get_object_or_404(Profile, user=target_user)
        current_profile = get_object_or_404(Profile, user=request.user)

        if target_profile in current_profile.following.all():
            current_profile.following.remove(target_profile)
            return Response({"detail": f"Вы отписались от {username}."}, status=status.HTTP_200_OK)
        else:
            current_profile.following.add(target_profile)
            return Response({"detail": f"Вы подписались на {username}."}, status=status.HTTP_200_OK)

    def profile_view(request):
        return render(request, 'profile.html')


class UserSearchView(generics.ListAPIView):
    """Поиск пользователей по username, first_name, last_name"""
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        query = self.request.query_params.get('q', '')
        if query:
            return User.objects.filter(
                Q(username__icontains=query) |
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query)
            ).exclude(id=self.request.user.id)
        return User.objects.none()


class UserProfileDetailView(generics.RetrieveAPIView):
    """Детальная информация о профиле пользователя"""
    serializer_class = ProfileSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'user__username'

    def get_queryset(self):
        return Profile.objects.select_related('user').prefetch_related('followers', 'following')