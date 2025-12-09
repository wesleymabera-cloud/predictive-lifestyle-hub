from django.contrib import admin
from django.utils.html import format_html
from .models import Activity

@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = [
        'name', 
        'created_by', 
        'created_at', 
        'updated_at', 
        'is_active',
        'weather_preferences',
        'icon_preview'
    ]
    list_filter = [
        'is_active', 
        'created_at', 
        'updated_at',
        'created_by'
    ]
    search_fields = [
        'name', 
        'description', 
        'created_by__username'
    ]
    readonly_fields = [
        'created_at', 
        'updated_at', 
        'created_by'
    ]
    list_editable = ['is_active']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'icon', 'is_active')
        }),
        ('Weather Preferences', {
            'fields': (
                'preferred_temp_min', 
                'preferred_temp_max', 
                'preferred_weather'
            ),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': (
                'created_by', 
                'created_at', 
                'updated_at'
            ),
            'classes': ('collapse',)
        }),
    )
    
    def icon_preview(self, obj):
        if obj.icon:
            return format_html(
                '<i class="{}" style="font-size: 1.2rem; color: #667eea;"></i>', 
                obj.icon
            )
        return format_html('<i class="fas fa-star" style="font-size: 1.2rem; color: #667eea;"></i>')
    icon_preview.short_description = 'Icon'
    
    def weather_preferences(self, obj):
        preferences = []
        if obj.preferred_temp_min or obj.preferred_temp_max:
            if obj.preferred_temp_min and obj.preferred_temp_max:
                preferences.append(f"{obj.preferred_temp_min}°C-{obj.preferred_temp_max}°C")
            elif obj.preferred_temp_min:
                preferences.append(f"Min: {obj.preferred_temp_min}°C")
            else:
                preferences.append(f"Max: {obj.preferred_temp_max}°C")
        
        if obj.preferred_weather:
            preferences.append(obj.preferred_weather)
        
        return ', '.join(preferences) if preferences else 'Not set'
    weather_preferences.short_description = 'Weather Preferences'
    
    def save_model(self, request, obj, form, change):
        if not change:  # If creating a new object
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        # Regular users can only see their own activities
        return qs.filter(created_by=request.user)
    
    def get_readonly_fields(self, request, obj=None):
        readonly_fields = list(self.readonly_fields)
        if not request.user.is_superuser:
            readonly_fields.append('created_by')
        return readonly_fields