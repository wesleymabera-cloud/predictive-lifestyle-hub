import requests
import json
from datetime import datetime, timedelta
from django.conf import settings
from django.utils import timezone
from .models import WeatherForecast, Activity, WeatherPreference, ScheduledActivity
from django.contrib.auth.models import User
import math

class WeatherService:
    """Service for handling weather data and intelligent scheduling"""
    
    def __init__(self):
        self.api_key = settings.WEATHER_API_KEY
        self.base_url = 'http://api.openweathermap.org/data/2.5'
    
    def get_forecast_by_city(self, city, country_code='US'):
        """Fetch 7-day weather forecast for a city"""
        try:
            url = f"{self.base_url}/forecast"
            params = {
                'q': f"{city},{country_code}",
                'appid': self.api_key,
                'units': 'metric',
                'cnt': 56  # 7 days * 8 forecasts per day (every 3 hours)
            }
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json()
            
        except requests.RequestException as e:
            print(f"Weather API error: {e}")
            return None
    
    def process_forecast_data(self, forecast_data):
        """Process raw forecast data and save to database"""
        if not forecast_data:
            return False
        
        daily_forecasts = {}
        
        for item in forecast_data['list']:
            date = datetime.fromtimestamp(item['dt']).date()
            
            if date not in daily_forecasts:
                daily_forecasts[date] = {
                    'temps': [],
                    'wind_speeds': [],
                    'humidity': [],
                    'conditions': []
                }
            
            daily_forecasts[date]['temps'].append(item['main']['temp'])
            daily_forecasts[date]['wind_speeds'].append(item['wind']['speed'] * 3.6)  # Convert to km/h
            daily_forecasts[date]['humidity'].append(item['main']['humidity'])
            daily_forecasts[date]['conditions'].append(item['weather'][0]['main'].lower())
        
        # Save daily averages
        for date, data in daily_forecasts.items():
            avg_temp = round(sum(data['temps']) / len(data['temps']))
            avg_wind = round(sum(data['wind_speeds']) / len(data['wind_speeds']))
            avg_humidity = round(sum(data['humidity']) / len(data['humidity']))
            
            # Get most common condition
            most_common_condition = max(set(data['conditions']), key=data['conditions'].count)
            
            forecast, created = WeatherForecast.objects.update_or_create(
                date=date,
                defaults={
                    'temperature': avg_temp,
                    'wind_speed': avg_wind,
                    'humidity': avg_humidity,
                    'condition': most_common_condition,
                    'description': f"{most_common_condition} with {avg_temp}°C",
                    'icon_code': '01d',
                    'hourly_data': data
                }
            )
        
        return True
    
    def calculate_match_score(self, forecast, preferences):
        """Calculate how well weather matches user preferences (0-100)"""
        score = 100
        
        # Temperature score
        if forecast.temperature < preferences.temp_min:
            score -= (preferences.temp_min - forecast.temperature) * 3
        elif forecast.temperature > preferences.temp_max:
            score -= (forecast.temperature - preferences.temp_max) * 3
        
        # Wind speed score
        if forecast.wind_speed > preferences.wind_max:
            score -= (forecast.wind_speed - preferences.wind_max) * 2
        
        # Humidity score
        if forecast.humidity < preferences.humidity_min:
            score -= (preferences.humidity_min - forecast.humidity) * 0.5
        elif forecast.humidity > preferences.humidity_max:
            score -= (forecast.humidity - preferences.humidity_max) * 0.5
        
        # Weather conditions score
        if forecast.condition in preferences.avoided_conditions:
            score -= 50
        elif forecast.condition in preferences.preferred_conditions:
            score += 10
        
        return max(0, min(100, round(score)))
    
    def find_optimal_days(self, user, days_ahead=7):
        """Find optimal days for user's activities based on weather preferences"""
        preferences = WeatherPreference.objects.filter(user=user).select_related('activity')
        
        if not preferences:
            return []
        
        # Get forecasts for the next N days
        end_date = timezone.now().date() + timedelta(days=days_ahead)
        forecasts = WeatherForecast.objects.filter(
            date__lte=end_date,
            date__gte=timezone.now().date()
        ).order_by('date')
        
        recommendations = []
        
        for forecast in forecasts:
            for pref in preferences:
                score = self.calculate_match_score(forecast, pref)
                
                # Only recommend if score is decent
                if score >= 60:
                    # Check if already scheduled
                    existing = ScheduledActivity.objects.filter(
                        user=user,
                        activity=pref.activity,
                        scheduled_date=forecast.date
                    ).first()
                    
                    if not existing:
                        recommendation = {
                            'activity': pref.activity,
                            'date': forecast.date,
                            'forecast': forecast,
                            'match_score': score,
                            'priority': pref.priority
                        }
                        recommendations.append(recommendation)
        
        # Sort by priority * match_score
        recommendations.sort(key=lambda x: x['priority'] * x['match_score'], reverse=True)
        
        return recommendations
    
    def schedule_optimal_activities(self, user):
        """Automatically schedule the best activities for the user"""
        recommendations = self.find_optimal_days(user)
        
        if not recommendations:
            return []
        
        scheduled = []
        
        for rec in recommendations:
            # Check if user already has something scheduled that day
            existing_count = ScheduledActivity.objects.filter(
                user=user,
                scheduled_date=rec['date']
            ).count()
            
            # Limit to 1 activity per day initially
            if existing_count == 0:
                scheduled_activity = ScheduledActivity.objects.create(
                    user=user,
                    activity=rec['activity'],
                    scheduled_date=rec['date'],
                    weather_forecast=rec['forecast'],
                    match_score=rec['match_score']
                )
                scheduled.append(scheduled_activity)
        
        return scheduled

def create_default_activities():
    """Create default activities for new users"""
    activities = [
        {'name': 'Running', 'description': 'Outdoor running or jogging', 'icon': '🏃'},
        {'name': 'Cycling', 'description': 'Bike riding outdoor', 'icon': '🚴'},
        {'name': 'Gardening', 'description': 'Working in the garden', 'icon': '🌱'},
        {'name': 'Hiking', 'description': 'Walking in nature or trails', 'icon': '🥾'},
        {'name': 'Picnic', 'description': 'Outdoor meal with family/friends', 'icon': '🧺'},
        {'name': 'Photography', 'description': 'Outdoor photography sessions', 'icon': '📸'},
        {'name': 'Fishing', 'description': 'Catching fish outdoors', 'icon': '🎣'},
        {'name': 'Barbecue', 'description': 'Grilling food outdoors', 'icon': '🔥'},
        {'name': 'Sports', 'description': 'Playing outdoor sports', 'icon': '⚽'},
        {'name': 'Walking', 'description': 'Casual outdoor walks', 'icon': '🚶'},
    ]
    
    for activity_data in activities:
        activity, created = Activity.objects.get_or_create(
            name=activity_data['name'],
            defaults=activity_data
        )
        if created:
            print(f"Created activity: {activity.name}")