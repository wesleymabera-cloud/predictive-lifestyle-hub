from django.urls import path
from . import views

app_name = 'weather_scheduler'

urlpatterns = [
    # Activity management URLs
    path('', views.activity_list, name='activity_list'),
    path('add/', views.activity_add, name='activity_add'),
    path('edit/<int:pk>/', views.activity_edit, name='activity_edit'),
    path('detail/<int:pk>/', views.activity_detail, name='activity_detail'),
    path('delete/<int:pk>/', views.activity_delete, name='activity_delete'),
    
    # Additional URLs can be added here for scheduling, weather integration, etc.
]