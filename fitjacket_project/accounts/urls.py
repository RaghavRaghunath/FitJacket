# accounts/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('signup/', views.signup_view, name='signup'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('security-question/', views.security_question, name='security_question'),
    path('reset-password/', views.reset_password, name='reset_password'),
    path('profile/', views.edit_profile, name='profile'),
    path('chat/', views.chat_with_llm, name='chat_with_llm'),
]