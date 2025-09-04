from django.urls import path
from . import views

urlpatterns = [
    path('csrf/', views.get_csrf_token, name='csrf_token'),
    path('test-auth/', views.test_auth, name='test_auth'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.get_user_profile, name='profile'),
    path('friend-request/', views.send_friend_request, name='send_friend_request'),
    path('friend-requests/', views.get_friend_requests, name='get_friend_requests'),
    path('friend-request/<int:request_id>/respond/', views.respond_friend_request, name='respond_friend_request'),
    path('friends/', views.get_friends, name='get_friends'),
    path('messages/<int:friend_id>/', views.get_messages, name='get_messages'),
    path('send-message/', views.send_message, name='send_message'),

]
