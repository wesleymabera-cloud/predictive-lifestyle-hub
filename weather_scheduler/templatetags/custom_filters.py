from django import template

register = template.Library()

@register.filter
def mapattribute(objects, attribute):
    """
    Extract a specific attribute from a list of objects.
    Usage: {{ objects|mapattribute:'attribute_name' }}
    """
    if not objects:
        return []
    return [getattr(obj, attribute) for obj in objects]

@register.filter
def subtract(value, arg):
    """
    Subtract the arg from the value.
    Usage: {{ value|subtract:arg }}
    """
    try:
        return float(value) - float(arg)
    except (ValueError, TypeError):
        return value

@register.filter
def get_weather_icon(condition):
    """
    Return the appropriate FontAwesome icon for a weather condition.
    Usage: {{ condition|get_weather_icon }}
    """
    icons = {
        'clear': 'sun',
        'clouds': 'cloud',
        'rain': 'cloud-rain',
        'snow': 'snowflake',
        'thunderstorm': 'bolt',
        'drizzle': 'cloud-rain',
        'mist': 'cloud',
        'fog': 'cloud',
        'haze': 'cloud',
    }
    return icons.get(condition.lower(), 'cloud')

@register.filter
def get_min_temp(forecasts):
    """
    Get the minimum temperature from a list of forecasts.
    Usage: {{ forecasts|get_min_temp }}
    """
    if not forecasts:
        return 0
    return min(f.temperature for f in forecasts)

@register.filter
def get_max_temp(forecasts):
    """
    Get the maximum temperature from a list of forecasts.
    Usage: {{ forecasts|get_max_temp }}
    """
    if not forecasts:
        return 0
    return max(f.temperature for f in forecasts)

@register.filter
def get_min_wind(forecasts):
    """
    Get the minimum wind speed from a list of forecasts.
    Usage: {{ forecasts|get_min_wind }}
    """
    if not forecasts:
        return 0
    return min(f.wind_speed for f in forecasts)

@register.filter
def get_max_wind(forecasts):
    """
    Get the maximum wind speed from a list of forecasts.
    Usage: {{ forecasts|get_max_wind }}
    """
    if not forecasts:
        return 0
    return max(f.wind_speed for f in forecasts)

@register.filter
def get_min_humidity(forecasts):
    """
    Get the minimum humidity from a list of forecasts.
    Usage: {{ forecasts|get_min_humidity }}
    """
    if not forecasts:
        return 0
    return min(f.humidity for f in forecasts)

@register.filter
def get_max_humidity(forecasts):
    """
    Get the maximum humidity from a list of forecasts.
    Usage: {{ forecasts|get_max_humidity }}
    """
    if not forecasts:
        return 0
    return max(f.humidity for f in forecasts)

@register.filter
def get_best_day(forecasts):
    """
    Get the forecast with the best conditions (temperature between 18-24°C, low wind, no rain).
    Usage: {{ forecasts|get_best_day }}
    """
    if not forecasts:
        return None

    best_forecast = None
    best_score = -1

    for forecast in forecasts:
        score = 0
        # Temperature score (max 50 points)
        if 18 <= forecast.temperature <= 24:
            score += 50
        elif 15 <= forecast.temperature <= 27:
            score += 30
        elif 10 <= forecast.temperature <= 30:
            score += 10

        # Wind score (max 30 points)
        if forecast.wind_speed <= 10:
            score += 30
        elif forecast.wind_speed <= 20:
            score += 20
        elif forecast.wind_speed <= 30:
            score += 10

        # Condition score (max 20 points)
        if forecast.condition.lower() in ['clear', 'clouds']:
            score += 20
        elif forecast.condition.lower() == 'mist':
            score += 10

        if score > best_score:
            best_score = score
            best_forecast = forecast

    return best_forecast
