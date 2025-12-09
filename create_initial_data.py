import os
import django
from django.conf import settings

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lifestyle_hub.settings')
django.setup()

from weather_scheduler.models import Activity, UserProfile, User
from weather_scheduler.services import create_default_activities

# Create default activities
print("Creating default activities...")
create_default_activities()

# Create a sample user if it doesn't exist
try:
    user = User.objects.create_user('demo', 'demo@example.com', 'demo123')
    print("Created demo user")
except:
    user = User.objects.get(username='demo')
    print("Demo user already exists")

# Create user profile for demo user
profile, created = UserProfile.objects.get_or_create(
    user=user,
    defaults={
        'city': 'New York',
        'country': 'USA',
        'email_notifications': True,
        'notification_days_ahead': 3,
        'preferred_time_start': '09:00',
        'preferred_time_end': '17:00',
    }
)

if created:
    print("Created profile for demo user")
else:
    print("Demo user profile already exists")

print("Initial data setup complete!")
print("You can login with:")
print("Username: demo")
print("Password: demo123")