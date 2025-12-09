from django.db import models
from django.contrib.auth.models import User
import json

class Activity(models.Model):
    """Different outdoor activities users can schedule"""
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='🏃')
    
    def __str__(self):
        return self.name

class WeatherPreference(models.Model):
    """User's ideal weather conditions for specific activities"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE)
    
    # Temperature preferences (in Celsius)
    temp_min = models.IntegerField(default=15)
    temp_max = models.IntegerField(default=25)
    
    # Wind speed preferences (in km/h)
    wind_min = models.IntegerField(default=0)
    wind_max = models.IntegerField(default=20)
    
    # Humidity preferences (in percentage)
    humidity_min = models.IntegerField(default=30)
    humidity_max = models.IntegerField(default=70)
    
    # Weather conditions
    preferred_conditions = models.JSONField(default=list)  # ['clear', 'partly_cloudy', etc.]
    avoided_conditions = models.JSONField(default=list)    # ['rain', 'storm', etc.]
    
    # Priority for this activity
    priority = models.IntegerField(default=5, help_text="1-10, higher is more important")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['user', 'activity']
    
    def __str__(self):
        return f"{self.user.username} - {self.activity.name} preferences"

class WeatherForecast(models.Model):
    """Stored weather forecast data"""
    date = models.DateField()
    temperature = models.IntegerField(help_text="Average temperature in Celsius")
    wind_speed = models.IntegerField(help_text="Wind speed in km/h")
    humidity = models.IntegerField(help_text="Humidity percentage")
    condition = models.CharField(max_length=50)
    description = models.CharField(max_length=200)
    icon_code = models.CharField(max_length=10)
    
    # Hourly data as JSON
    hourly_data = models.JSONField(default=dict)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['date']
    
    def __str__(self):
        return f"{self.date} - {self.condition} {self.temperature}°C"

class ScheduledActivity(models.Model):
    """Activities scheduled based on weather predictions"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE)
    scheduled_date = models.DateField()
    
    # Match score (how well the weather matches preferences)
    match_score = models.IntegerField(help_text="0-100, higher is better match")
    
    # Weather conditions for this scheduled activity
    weather_forecast = models.ForeignKey(WeatherForecast, on_delete=models.CASCADE)
    
    # Status
    is_confirmed = models.BooleanField(default=False)
    is_completed = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'activity', 'scheduled_date']
    
    def __str__(self):
        return f"{self.user.username} - {self.activity.name} on {self.scheduled_date}"

class UserProfile(models.Model):
    """Extended user profile with location and settings"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    city = models.CharField(max_length=100, default='New York')
    country = models.CharField(max_length=100, default='USA')
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    # Notification preferences
    email_notifications = models.BooleanField(default=True)
    notification_days_ahead = models.IntegerField(default=3, help_text="Days in advance to notify")
    
    # Time preferences
    preferred_time_start = models.TimeField(default='09:00')
    preferred_time_end = models.TimeField(default='17:00')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} Profile"