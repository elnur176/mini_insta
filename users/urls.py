from django.urls import path

from .views import (
    MyProfileAPI,
    LoginAPI,
    RegisterAPI,
    UserProfileAPI,
    FollowToggleView,
    FollowingListView,
    FollowersListView,
    FollowUserView,
    UnfollowUserView,
    UserSearchView,
    UserProfileDetailView
)

urlpatterns = [
    path('profile/', MyProfileAPI.as_view(), name='my-profile'),
    path('login/', LoginAPI.as_view(), name='login'),
    path('register/', RegisterAPI.as_view(), name='register'),
    path('search/', UserSearchView.as_view(), name='user-search'),

    path('users/<str:username>/followers/', FollowersListView.as_view(), name='user-followers'),
    path('users/<str:username>/following/', FollowingListView.as_view(), name='user-following'),
    path('users/<str:username>/follow/', FollowUserView.as_view(), name='user-follow'),
    path('users/<str:username>/unfollow/', UnfollowUserView.as_view(), name='user-unfollow'),
    path('users/<str:username>/profile/', UserProfileDetailView.as_view(), name='user-profile-detail'),

    path('<str:username>/follow/', FollowToggleView.as_view(), name='follow-toggle'),
    path('<str:username>/', UserProfileAPI.as_view(), name='user-profile'),
]
