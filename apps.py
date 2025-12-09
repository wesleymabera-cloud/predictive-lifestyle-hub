from django.apps import AppConfig

class WeatherSchedulerConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'weather_scheduler'
    verbose_name = 'Weather Scheduler'
    
    def ready(self):
        # Import signal handlers if needed in the future
        pass