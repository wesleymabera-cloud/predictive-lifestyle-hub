# Predictive Lifestyle Hub - Weather Scheduler

A comprehensive Django application for managing activities with weather-optimized scheduling. This system allows users to create, edit, and track their activities while setting weather preferences for optimal planning.

## Features

### 🏃‍♂️ Activity Management
- **Create Activities**: Add custom activities with names, descriptions, and icons
- **Edit Activities**: Update activity details and weather preferences
- **Delete Activities**: Soft delete functionality with confirmation
- **View Details**: Comprehensive activity information display
- **Search & Filter**: Find activities quickly with search functionality

### 🌤️ Weather Integration
- **Temperature Preferences**: Set preferred min/max temperature ranges
- **Weather Conditions**: Specify preferred weather (sunny, cloudy, rainy, etc.)
- **Optimization**: Future-ready for weather API integration

### 🎨 User Experience
- **Modern UI**: Beautiful gradient-based design with Bootstrap 5
- **Responsive Design**: Works perfectly on all devices
- **Live Preview**: See changes in real-time as you edit
- **Icon Selection**: Quick icon picker with FontAwesome integration
- **Keyboard Shortcuts**: Productivity-enhancing shortcuts

### 📊 Dashboard & Analytics
- **Activity Statistics**: Track total activities and recent additions
- **Timeline View**: Visual history of activity changes
- **Grid/List Views**: Flexible viewing options

## Installation

### Prerequisites
- Python 3.8+
- Django 4.0+
- PostgreSQL or SQLite (for development)

### Setup Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd predictive-lifestyle-hub
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install django
   pip install crispy-bootstrap5  # For better form styling (optional)
   ```

4. **Configure Django settings**
   
   Add `'weather_scheduler'` to your `INSTALLED_APPS` in `settings.py`:
   ```python
   INSTALLED_APPS = [
       'django.contrib.admin',
       'django.contrib.auth',
       'django.contrib.contenttypes',
       'django.contrib.sessions',
       'django.contrib.messages',
       'django.contrib.staticfiles',
       'weather_scheduler',
   ]
   ```

5. **Include URL patterns**
   
   In your main `urls.py`:
   ```python
   from django.contrib import admin
   from django.urls import path, include

   urlpatterns = [
       path('admin/', admin.site.urls),
       path('', include('weather_scheduler.urls')),
       # Add authentication URLs if needed
       path('accounts/', include('django.contrib.auth.urls')),
   ]
   ```

6. **Run migrations**
   ```bash
   python manage.py makemigrations weather_scheduler
   python manage.py migrate
   ```

7. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

8. **Run development server**
   ```bash
   python manage.py runserver
   ```

9. **Access the application**
   - Main application: `http://127.0.0.1:8000/`
   - Admin interface: `http://127.0.0.1:8000/admin/`

## Usage

### Basic Workflow

1. **Add Activity**: Navigate to "Add Activity" to create new activities
2. **Set Preferences**: Configure weather preferences for each activity
3. **Manage Activities**: View, edit, or delete activities from the list
4. **Track Changes**: Monitor activity history and updates

### Adding Activities

1. Click "Add New Activity" button
2. Fill in the basic information:
   - Activity Name (required)
   - Description (optional)
   - Icon (select from grid or enter FontAwesome class)
3. Configure weather preferences (optional):
   - Preferred temperature range
   - Preferred weather conditions
4. See live preview as you type
5. Click "Save Activity"

### Managing Activities

From the activity list, you can:
- **Search**: Use the search box to filter activities
- **Edit**: Click the edit icon or "Edit" button
- **Delete**: Click the delete icon with confirmation
- **View Details**: Click "View Details" for comprehensive information

### Keyboard Shortcuts

- `Ctrl/Cmd + K`: Focus search box
- `E`: Edit current activity (on detail page)
- `D`: Delete current activity (on detail page)
- `Escape`: Go back to activity list

## File Structure

```
weather_scheduler/
├── models.py              # Database models
├── views.py               # View logic
├── forms.py               # Form definitions
├── urls.py                # URL patterns
├── admin.py               # Admin configuration
├── apps.py                # App configuration
├── tests.py               # Test cases
├── templates/
│   ├── base.html          # Base template
│   └── weather_scheduler/
│       ├── activity_add.html      # Add activity form
│       ├── activity_edit.html     # Edit activity form
│       ├── activity_list.html     # Activity list view
│       └── activity_detail.html   # Activity details
└── README.md              # This file
```

## Models

### Activity
The main model representing user activities:

- `name`: Activity name (required)
- `description`: Detailed description (optional)
- `icon`: FontAwesome icon class
- `created_by`: User who created the activity
- `preferred_temp_min`: Minimum temperature preference
- `preferred_temp_max`: Maximum temperature preference
- `preferred_weather`: Weather condition preferences
- `is_active`: Soft delete flag

## API Endpoints

- `GET /`: Activity list view
- `GET /add/`: Add new activity form
- `POST /add/`: Create new activity
- `GET /edit/<id>/`: Edit activity form
- `POST /edit/<id>/`: Update activity
- `GET /detail/<id>/`: Activity details
- `POST /delete/<id>/`: Delete activity (soft delete)

## Testing

Run the test suite:

```bash
python manage.py test weather_scheduler
```

The test suite covers:
- Model functionality
- Form validation
- View behavior
- User permissions
- Authentication requirements

## Customization

### Adding New Fields

1. Update the `Activity` model in `models.py`
2. Create and run migrations
3. Update the `ActivityForm` in `forms.py`
4. Modify templates to display new fields
5. Update views as needed

### Custom Styling

The application uses Bootstrap 5 with custom CSS defined in `base.html`. Key variables:

- `--primary-gradient`: Main gradient color scheme
- `--secondary-gradient`: Secondary accent colors
- `--success-gradient`: Success state colors

### Weather API Integration

To integrate with weather APIs:

1. Add API configuration to settings
2. Create weather service functions
3. Update views to fetch weather data
4. Enhance templates with weather information

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For support and questions:
- Create an issue in the repository
- Check the documentation
- Review the test cases for usage examples

## Future Enhancements

- Weather API integration
- Activity scheduling
- Calendar integration
- Mobile app
- Data analytics dashboard
- Social sharing features
- Activity recommendations
- Weather notifications
- Export/import functionality