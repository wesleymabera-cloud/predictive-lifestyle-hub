from django import forms
from .models import Activity

class ActivityForm(forms.ModelForm):
    """Form for creating and editing activities"""
    
    class Meta:
        model = Activity
        fields = ['name', 'description', 'icon', 'preferred_temp_min', 'preferred_temp_max', 'preferred_weather']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Morning Jog, Beach Volleyball',
                'required': True
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Optional: Provide additional details about the activity'
            }),
            'icon': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'fas fa-running'
            }),
            'preferred_temp_min': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Min temperature (°C)'
            }),
            'preferred_temp_max': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Max temperature (°C)'
            }),
            'preferred_weather': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., sunny, cloudy, rainy'
            })
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['name'].label = 'Activity Name *'
        self.fields['description'].label = 'Description'
        self.fields['icon'].label = 'Icon (FontAwesome class)'
        self.fields['preferred_temp_min'].label = 'Preferred Minimum Temperature (°C)'
        self.fields['preferred_temp_max'].label = 'Preferred Maximum Temperature (°C)'
        self.fields['preferred_weather'].label = 'Preferred Weather Conditions'
        
        # Add help text
        self.fields['name'].help_text = 'Enter a descriptive name for your activity (e.g., "Morning Jog", "Beach Volleyball")'
        self.fields['description'].help_text = 'Optional: Provide additional details about the activity'
        self.fields['icon'].help_text = 'Optional: Enter a FontAwesome icon class (e.g., "fas fa-running", "fas fa-swimming-pool")'
        self.fields['preferred_temp_min'].help_text = 'Minimum temperature preference for this activity'
        self.fields['preferred_temp_max'].help_text = 'Maximum temperature preference for this activity'
        self.fields['preferred_weather'].help_text = 'Preferred weather conditions (e.g., sunny, cloudy, rainy)'