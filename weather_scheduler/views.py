from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from datetime import datetime, timedelta
from .models import Activity, WeatherPreference, WeatherForecast, ScheduledActivity, UserProfile
from .services import WeatherService, create_default_activities
import json

def home(request):
    """Home page with overview of the service"""
    if request.user.is_authenticated:
        return redirect('weather_scheduler:dashboard')
    
    return render(request, 'weather_scheduler/home.html')

def signup(request):
    """User registration view"""
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            # Create user profile
            UserProfile.objects.create(user=user)
            
            # Create default activities if they don't exist
            create_default_activities()
            
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('weather_scheduler:dashboard')
    else:
        form = UserCreationForm()
    
    return render(request, 'registration/signup.html', {'form': form})

@login_required
def dashboard(request):
    """Main dashboard showing weather recommendations and scheduled activities"""
    # Get or create user profile
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    # Get scheduled activities for the next 7 days
    end_date = timezone.now().date() + timedelta(days=7)
    scheduled_activities = ScheduledActivity.objects.filter(
        user=request.user,
        scheduled_date__lte=end_date,
        scheduled_date__gte=timezone.now().date()
    ).select_related('activity', 'weather_forecast').order_by('scheduled_date')
    
    # Get weather recommendations
    weather_service = WeatherService()
    recommendations = weather_service.find_optimal_days(request.user, days_ahead=7)
    
    # Get user's weather preferences
    preferences = WeatherPreference.objects.filter(user=request.user).select_related('activity')
    
    # Get current weather forecast
    current_forecasts = WeatherForecast.objects.filter(
        date__gte=timezone.now().date(),
        date__lte=timezone.now().date() + timedelta(days=7)
    ).order_by('date')
    
    context = {
        'profile': profile,
        'scheduled_activities': scheduled_activities,
        'recommendations': recommendations[:5],  # Top 5 recommendations
        'preferences': preferences,
        'current_forecasts': current_forecasts,
        'has_preferences': preferences.exists(),
    }
    
    return render(request, 'weather_scheduler/dashboard.html', context)

@login_required
def activity_list(request):
    """List all available activities"""
    activities = Activity.objects.all()
    user_preferences = WeatherPreference.objects.filter(user=request.user).select_related('activity')

    context = {
        'activities': activities,
        'user_preferences': user_preferences,
        'configured_count': user_preferences.count(),
        'unconfigured_count': activities.count() - user_preferences.count(),
    }

    return render(request, 'weather_scheduler/activity_list.html', context)

@login_required
def activity_detail(request, activity_id):
    """Show details for a specific activity"""
    activity = get_object_or_404(Activity, id=activity_id)
    
    try:
        preference = WeatherPreference.objects.get(user=request.user, activity=activity)
    except WeatherPreference.DoesNotExist:
        preference = None
    
    # Get scheduled activities for this activity
    end_date = timezone.now().date() + timedelta(days=14)
    scheduled = ScheduledActivity.objects.filter(
        user=request.user,
        activity=activity,
        scheduled_date__lte=end_date,
        scheduled_date__gte=timezone.now().date()
    ).select_related('weather_forecast').order_by('scheduled_date')
    
    context = {
        'activity': activity,
        'preference': preference,
        'scheduled_activities': scheduled,
        'has_preferences': preference is not None,
    }
    
    return render(request, 'weather_scheduler/activity_detail.html', context)

@login_required
def preferences(request):
    """Manage weather preferences for activities"""
    if request.method == 'POST':
        activity_id = request.POST.get('activity_id')
        activity = get_object_or_404(Activity, id=activity_id)
        
        # Get or create preference
        preference, created = WeatherPreference.objects.get_or_create(
            user=request.user,
            activity=activity,
            defaults={
                'temp_min': 15,
                'temp_max': 25,
                'wind_min': 0,
                'wind_max': 20,
                'humidity_min': 30,
                'humidity_max': 70,
                'priority': 5,
            }
        )
        
        # Update preferences
        preference.temp_min = int(request.POST.get('temp_min', 15))
        preference.temp_max = int(request.POST.get('temp_max', 25))
        preference.wind_min = int(request.POST.get('wind_min', 0))
        preference.wind_max = int(request.POST.get('wind_max', 20))
        preference.humidity_min = int(request.POST.get('humidity_min', 30))
        preference.humidity_max = int(request.POST.get('humidity_max', 70))
        preference.priority = int(request.POST.get('priority', 5))
        
        # Handle weather conditions
        preferred_conditions = request.POST.getlist('preferred_conditions')
        avoided_conditions = request.POST.getlist('avoided_conditions')
        
        preference.preferred_conditions = preferred_conditions
        preference.avoided_conditions = avoided_conditions
        preference.save()
        
        messages.success(request, f'Preferences updated for {activity.name}!')
        return redirect('weather_scheduler:preferences')
    
    # Get existing preferences
    preferences = WeatherPreference.objects.filter(user=request.user).select_related('activity')
    activities = Activity.objects.all()
    
    # Weather condition options
    weather_conditions = [
        'clear', 'clouds', 'rain', 'snow', 'thunderstorm', 
        'drizzle', 'mist', 'fog', 'haze'
    ]
    
    context = {
        'preferences': preferences,
        'activities': activities,
        'weather_conditions': weather_conditions,
    }
    
    return render(request, 'weather_scheduler/preferences.html', context)

@login_required
def set_preferences(request, activity_id):
    """Set preferences for a specific activity"""
    activity = get_object_or_404(Activity, id=activity_id)
    
    if request.method == 'POST':
        preference, created = WeatherPreference.objects.get_or_create(
            user=request.user,
            activity=activity,
            defaults={
                'temp_min': 15,
                'temp_max': 25,
                'wind_min': 0,
                'wind_max': 20,
                'humidity_min': 30,
                'humidity_max': 70,
                'priority': 5,
            }
        )
        
        # Update all fields
        preference.temp_min = int(request.POST.get('temp_min', 15))
        preference.temp_max = int(request.POST.get('temp_max', 25))
        preference.wind_min = int(request.POST.get('wind_min', 0))
        preference.wind_max = int(request.POST.get('wind_max', 20))
        preference.humidity_min = int(request.POST.get('humidity_min', 30))
        preference.humidity_max = int(request.POST.get('humidity_max', 70))
        preference.priority = int(request.POST.get('priority', 5))
        
        preference.save()
        
        messages.success(request, f'Preferences set for {activity.name}!')
        return redirect('weather_scheduler:preferences')
    
    preference, created = WeatherPreference.objects.get_or_create(
        user=request.user,
        activity=activity,
        defaults={
            'temp_min': 15,
            'temp_max': 25,
            'wind_min': 0,
            'wind_max': 20,
            'humidity_min': 30,
            'humidity_max': 70,
            'priority': 5,
        }
    )
    
    return render(request, 'weather_scheduler/set_preferences.html', {
        'activity': activity,
        'preference': preference,
    })

@login_required
def schedule_view(request):
    """View scheduled activities"""
    end_date = timezone.now().date() + timedelta(days=14)
    scheduled_activities = ScheduledActivity.objects.filter(
        user=request.user,
        scheduled_date__lte=end_date,
        scheduled_date__gte=timezone.now().date()
    ).select_related('activity', 'weather_forecast').order_by('scheduled_date')

    # Calculate statistics
    confirmed_count = scheduled_activities.filter(is_confirmed=True).count()
    total_match_score = sum(activity.match_score for activity in scheduled_activities)
    avg_match_score = total_match_score / len(scheduled_activities) if scheduled_activities else 0

    return render(request, 'weather_scheduler/schedule.html', {
        'scheduled_activities': scheduled_activities,
        'confirmed_count': confirmed_count,
        'avg_match_score': avg_match_score,
    })

@login_required
def auto_schedule(request):
    """Automatically schedule activities based on weather"""
    weather_service = WeatherService()
    
    # First update weather data
    profile = UserProfile.objects.get(user=request.user)
    forecast_data = weather_service.get_forecast_by_city(profile.city)
    if forecast_data:
        weather_service.process_forecast_data(forecast_data)
    
    # Then schedule optimal activities
    scheduled = weather_service.schedule_optimal_activities(request.user)
    
    if scheduled:
        messages.success(request, f'Successfully scheduled {len(scheduled)} activities!')
    else:
        messages.info(request, 'No optimal weather conditions found for your activities in the next 7 days.')
    
    return redirect('weather_scheduler:schedule')

@login_required
def confirm_schedule(request, schedule_id):
    """Confirm a scheduled activity"""
    schedule = get_object_or_404(ScheduledActivity, id=schedule_id, user=request.user)
    schedule.is_confirmed = True
    schedule.save()
    
    messages.success(request, f'{schedule.activity.name} confirmed for {schedule.scheduled_date}!')
    return redirect('weather_scheduler:schedule')

@login_required
def weather_forecast(request):
    """Display weather forecast"""
    profile = UserProfile.objects.get(user=request.user)

    # Get forecasts for next 7 days
    end_date = timezone.now().date() + timedelta(days=7)
    forecasts = WeatherForecast.objects.filter(
        date__gte=timezone.now().date(),
        date__lte=end_date
    ).order_by('date')

    # Prepare weather data for JavaScript
    weather_data = {
        'labels': [forecast.date.strftime('%m %d') for forecast in forecasts],
        'temperature': [forecast.temperature for forecast in forecasts],
        'wind_speed': [forecast.wind_speed for forecast in forecasts],
        'humidity': [forecast.humidity for forecast in forecasts],
    }

    return render(request, 'weather_scheduler/weather.html', {
        'forecasts': forecasts,
        'profile': profile,
        'weather_data': weather_data,
    })

@login_required
def update_weather(request):
    """Update weather data from API"""
    weather_service = WeatherService()
    profile = UserProfile.objects.get(user=request.user)
    
    forecast_data = weather_service.get_forecast_by_city(profile.city)
    if forecast_data:
        weather_service.process_forecast_data(forecast_data)
        messages.success(request, 'Weather data updated successfully!')
    else:
        messages.error(request, 'Failed to update weather data. Please check your city settings.')
    
    return redirect('weather_scheduler:weather_forecast')

@login_required
def profile(request):
    """Manage user profile"""
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        profile.city = request.POST.get('city', profile.city)
        profile.country = request.POST.get('country', profile.country)
        profile.email_notifications = request.POST.get('email_notifications', False) == 'on'
        profile.notification_days_ahead = int(request.POST.get('notification_days_ahead', 3))
        profile.preferred_time_start = request.POST.get('preferred_time_start', '09:00')
        profile.preferred_time_end = request.POST.get('preferred_time_end', '17:00')
        profile.save()
        
        messages.success(request, 'Profile updated successfully!')
        return redirect('weather_scheduler:profile')
    
    return render(request, 'weather_scheduler/profile.html', {'profile': profile})

# API Views
@login_required
def api_weather(request, city):
    """API endpoint to get weather data for a city"""
    weather_service = WeatherService()
    forecast_data = weather_service.get_forecast_by_city(city)
    
    if forecast_data:
        return JsonResponse({'success': True, 'data': forecast_data})
    else:
        return JsonResponse({'success': False, 'error': 'Failed to fetch weather data'})

@login_required
def api_recommendations(request):
    """API endpoint to get weather recommendations"""
    weather_service = WeatherService()
    recommendations = weather_service.find_optimal_days(request.user, days_ahead=7)
    
    # Convert to serializable format
    data = []
    for rec in recommendations:
        data.append({
            'activity': rec['activity'].name,
            'date': rec['date'].isoformat(),
            'temperature': rec['forecast'].temperature,
            'condition': rec['forecast'].condition,
            'match_score': rec['match_score'],
        })
    
    return JsonResponse({'success': True, 'recommendations': data})