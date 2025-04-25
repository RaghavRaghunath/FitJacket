# accounts/urls.py
from django.urls import path, include
from . import views

urlpatterns = [
    path('signup/', views.signup_view, name='signup'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('security-question/', views.security_question, name='security_question'),
    path('reset-password/', views.reset_password, name='reset_password'),
    path('profile/', views.edit_profile, name='profile'),
    path('chat/', views.chat_with_llm, name='chat_with_llm'),

    # SOCIAL
    path('social/', views.social_view, name='social'),
    path('add-friend/<int:user_id>/', views.add_friend, name='add_friend'),
    path('friends/', views.friends_list, name='friends_list'),
    path('send-request/<int:user_id>/', views.send_friend_request, name='send_friend_request'),
    path('cancel-request/<int:request_id>/', views.cancel_friend_request, name='cancel_friend_request'),
    path('accept-request/<int:request_id>/', views.accept_friend_request, name='accept_friend_request'),
    path('delete-request/<int:request_id>/', views.delete_friend_request, name='delete_friend_request'),
    path('unfriend/<int:user_id>/', views.unfriend_user, name='unfriend_user'),
    
    # NOTIFICATIONS
    path('notifications/', views.get_notifications, name='get_notifications'),
    path('notifications/mark-read/<int:notification_id>/', views.mark_notification_read, name='mark_notification_read'),
    path('notifications/mark-all-read/', views.mark_all_notifications_read, name='mark_all_notifications_read'),
    path('nudge-friend/<int:user_id>/', views.nudge_friend, name='nudge_friend'),
    path('clear-nudge-session/', views.clear_nudge_session, name='clear_nudge_session'),
    
    path('workouts/', include('workouts.urls')),
]