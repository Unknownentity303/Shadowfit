from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile_view, name='profile'),
    path('workout-plan/', views.workout_plan, name='workout_plan'),
    path('workout/complete/<int:workout_id>/', views.complete_workout, name='complete_workout'),
    path('workout-history/', views.workout_history, name='workout_history'),
    path('progress/', views.progress_tracker, name='progress'),
    path('protein/log/', views.log_protein, name='log_protein'),
]
