from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from .models import Activity
from .forms import ActivityForm

class ActivityModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.activity = Activity.objects.create(
            name='Test Activity',
            description='Test Description',
            icon='fas fa-running',
            created_by=self.user,
            preferred_temp_min=10,
            preferred_temp_max=25,
            preferred_weather='sunny'
        )
    
    def test_activity_creation(self):
        """Test that activity can be created successfully"""
        self.assertEqual(self.activity.name, 'Test Activity')
        self.assertEqual(self.activity.created_by, self.user)
        self.assertTrue(self.activity.is_active)
        self.assertEqual(str(self.activity), 'Test Activity')
    
    def test_activity_soft_delete(self):
        """Test that activity is soft deleted"""
        activity_id = self.activity.id
        self.activity.delete()
        
        # Activity should still exist but be inactive
        self.assertTrue(Activity.objects.filter(id=activity_id).exists())
        self.activity.refresh_from_db()
        self.assertFalse(self.activity.is_active)
    
    def test_activity_ordering(self):
        """Test that activities are ordered by creation date (newest first)"""
        old_activity = Activity.objects.create(
            name='Old Activity',
            created_by=self.user
        )
        old_activity.created_at = timezone.now() - timezone.timedelta(days=1)
        old_activity.save()
        
        activities = Activity.objects.filter(is_active=True)
        self.assertEqual(activities.first(), self.activity)
        self.assertEqual(activities.last(), old_activity)

class ActivityFormTest(TestCase):
    def test_valid_form(self):
        """Test that form is valid with correct data"""
        form_data = {
            'name': 'Test Activity',
            'description': 'Test Description',
            'icon': 'fas fa-running',
            'preferred_temp_min': 10,
            'preferred_temp_max': 25,
            'preferred_weather': 'sunny'
        }
        form = ActivityForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_invalid_form_no_name(self):
        """Test that form is invalid without name"""
        form_data = {
            'description': 'Test Description',
        }
        form = ActivityForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('name', form.errors)
    
    def test_form_fields(self):
        """Test that form has expected fields"""
        form = ActivityForm()
        expected_fields = [
            'name', 'description', 'icon', 
            'preferred_temp_min', 'preferred_temp_max', 'preferred_weather'
        ]
        self.assertEqual(set(form.fields.keys()), set(expected_fields))

class ActivityViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.activity = Activity.objects.create(
            name='Test Activity',
            description='Test Description',
            created_by=self.user
        )
        self.client.login(username='testuser', password='testpass123')
    
    def test_activity_list_view(self):
        """Test activity list view"""
        url = reverse('weather_scheduler:activity_list')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Activity')
        self.assertTemplateUsed(response, 'weather_scheduler/activity_list.html')
    
    def test_activity_add_view_get(self):
        """Test GET request to add activity view"""
        url = reverse('weather_scheduler:activity_add')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'weather_scheduler/activity_add.html')
        self.assertIsInstance(response.context['form'], ActivityForm)
    
    def test_activity_add_view_post(self):
        """Test POST request to add activity view"""
        url = reverse('weather_scheduler:activity_add')
        data = {
            'name': 'New Activity',
            'description': 'New Description',
            'icon': 'fas fa-bicycle',
            'preferred_temp_min': 15,
            'preferred_temp_max': 30
        }
        response = self.client.post(url, data)
        
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('weather_scheduler:activity_list'))
        
        # Check that activity was created
        new_activity = Activity.objects.get(name='New Activity')
        self.assertEqual(new_activity.created_by, self.user)
        self.assertEqual(new_activity.description, 'New Description')
    
    def test_activity_edit_view_get(self):
        """Test GET request to edit activity view"""
        url = reverse('weather_scheduler:activity_edit', kwargs={'pk': self.activity.pk})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'weather_scheduler/activity_edit.html')
        self.assertEqual(response.context['activity'], self.activity)
        self.assertIsInstance(response.context['form'], ActivityForm)
    
    def test_activity_edit_view_post(self):
        """Test POST request to edit activity view"""
        url = reverse('weather_scheduler:activity_edit', kwargs={'pk': self.activity.pk})
        data = {
            'name': 'Updated Activity',
            'description': 'Updated Description',
            'icon': 'fas fa-swimming-pool'
        }
        response = self.client.post(url, data)
        
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('weather_scheduler:activity_list'))
        
        # Check that activity was updated
        self.activity.refresh_from_db()
        self.assertEqual(self.activity.name, 'Updated Activity')
        self.assertEqual(self.activity.description, 'Updated Description')
    
    def test_activity_delete_view(self):
        """Test activity deletion view"""
        url = reverse('weather_scheduler:activity_delete', kwargs={'pk': self.activity.pk})
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('weather_scheduler:activity_list'))
        
        # Check that activity was soft deleted
        self.activity.refresh_from_db()
        self.assertFalse(self.activity.is_active)
    
    def test_activity_detail_view(self):
        """Test activity detail view"""
        url = reverse('weather_scheduler:activity_detail', kwargs={'pk': self.activity.pk})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Activity')
        self.assertContains(response, 'Test Description')
        self.assertTemplateUsed(response, 'weather_scheduler/activity_detail.html')
    
    def test_login_required_views(self):
        """Test that views require login"""
        self.client.logout()
        
        views_to_test = [
            'weather_scheduler:activity_list',
            'weather_scheduler:activity_add',
        ]
        
        for view_name in views_to_test:
            url = reverse(view_name)
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)  # Redirect to login
    
    def test_user_can_only_see_own_activities(self):
        """Test that users can only see their own activities"""
        # Create another user and activity
        other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='otherpass123'
        )
        other_activity = Activity.objects.create(
            name='Other Activity',
            created_by=other_user
        )
        
        # Login as first user
        self.client.login(username='testuser', password='testpass123')
        
        # Check that only user's activities are visible
        url = reverse('weather_scheduler:activity_list')
        response = self.client.get(url)
        
        self.assertContains(response, 'Test Activity')
        self.assertNotContains(response, 'Other Activity')
    
    def test_activity_edit_non_owner(self):
        """Test that user cannot edit other user's activity"""
        other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='otherpass123'
        )
        other_activity = Activity.objects.create(
            name='Other Activity',
            created_by=other_user
        )
        
        # Try to edit other user's activity
        url = reverse('weather_scheduler:activity_edit', kwargs={'pk': other_activity.pk})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, 404)  # Not found