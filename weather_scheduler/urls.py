from django.urls import path
from . import views

app_name = 'weather_scheduler'

urlpatterns = [
    # Main pages
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Activity management
    path('activities/', views.activity_list, name='activity_list'),
    path('activities/<int:activity_id>/', views.activity_detail, name='activity_detail'),
    path('preferences/', views.preferences, name='preferences'),
    path('preferences/set/<int:activity_id>/', views.set_preferences, name='set_preferences'),
    
    # Scheduling
    path('schedule/', views.schedule_view, name='schedule'),
    path('schedule/auto/', views.auto_schedule, name='auto_schedule'),
    path('schedule/confirm/<int:schedule_id>/', views.confirm_schedule, name='confirm_schedule'),
    
    # Weather
    path('weather/', views.weather_forecast, name='weather_forecast'),
    path('weather/update/', views.update_weather, name='update_weather'),
    
    # User profile
    path('profile/', views.profile, name='profile'),
    
    # API endpoints
    path('api/weather/<str:city>/', views.api_weather, name='api_weather'),
    path('api/recommendations/', views.api_recommendations, name='api_recommendations'),
]