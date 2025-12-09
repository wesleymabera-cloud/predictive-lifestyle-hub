from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import User

class Activity(models.Model):
    """Custom activity model for weather-optimized scheduling"""
    name = models.CharField(max_length=100, help_text="Enter a descriptive name for your activity")
    description = models.TextField(max_length=500, blank=True, help_text="Optional: Provide additional details about the activity")
    icon = models.CharField(max_length=50, blank=True, default="fas fa-star", help_text="FontAwesome icon class")
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    # Weather preferences (optional, for future enhancement)
    preferred_temp_min = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(-50), MaxValueValidator(60)])
    preferred_temp_max = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(-50), MaxValueValidator(60)])
    preferred_weather = models.CharField(max_length=100, blank=True, help_text="e.g., sunny, cloudy, rainy")
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Activities"
    
    def __str__(self):
        return self.name
    
    def delete(self, *args, **kwargs):
        """Soft delete by setting is_active to False"""
        self.is_active = False
        self.save()