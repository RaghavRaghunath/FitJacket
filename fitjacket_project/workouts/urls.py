from django.urls import path
from . import views

app_name = 'workouts'  # This line is CRUCIAL for namespace

urlpatterns = [
    path('', views.workout_dashboard, name='workout_dashboard'),
    path('create/', views.create_template, name='create_template'),
    path('edit/<int:template_id>/', views.edit_template, name='edit_template'),
    path('log/', views.log_workout, name='log_workout'),
    path('active/<int:template_id>/', views.active_workout, name='active_workout'),
    path('detail/<int:workout_id>/', views.workout_detail, name='workout_detail'),
    path("api/exercises/", views.exercise_suggestions,name="exercise_suggestions"),
]