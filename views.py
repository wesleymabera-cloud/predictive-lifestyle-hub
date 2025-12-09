from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Activity
from .forms import ActivityForm

@login_required
def activity_list(request):
    """Display list of user's activities"""
    activities = Activity.objects.filter(created_by=request.user, is_active=True)
    
    context = {
        'activities': activities,
        'page_title': 'My Activities'
    }
    return render(request, 'weather_scheduler/activity_list.html', context)

@login_required
def activity_add(request):
    """Add a new activity"""
    if request.method == 'POST':
        form = ActivityForm(request.POST)
        if form.is_valid():
            activity = form.save(commit=False)
            activity.created_by = request.user
            activity.save()
            messages.success(request, f'Activity "{activity.name}" has been added successfully!')
            return redirect('weather_scheduler:activity_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ActivityForm()
    
    context = {
        'form': form,
        'page_title': 'Add New Activity'
    }
    return render(request, 'weather_scheduler/activity_add.html', context)

@login_required
def activity_edit(request, pk):
    """Edit an existing activity"""
    activity = get_object_or_404(Activity, pk=pk, created_by=request.user, is_active=True)
    
    if request.method == 'POST':
        form = ActivityForm(request.POST, instance=activity)
        if form.is_valid():
            form.save()
            messages.success(request, f'Activity "{activity.name}" has been updated successfully!')
            return redirect('weather_scheduler:activity_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ActivityForm(instance=activity)
    
    context = {
        'form': form,
        'activity': activity,
        'page_title': f'Edit {activity.name}'
    }
    return render(request, 'weather_scheduler/activity_edit.html', context)

@login_required
@require_POST
def activity_delete(request, pk):
    """Delete an activity (soft delete)"""
    activity = get_object_or_404(Activity, pk=pk, created_by=request.user, is_active=True)
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        # AJAX request for modal deletion
        activity.delete()  # This performs soft delete
        return JsonResponse({
            'success': True,
            'message': f'Activity "{activity.name}" has been deleted successfully.'
        })
    else:
        # Regular form submission
        activity.delete()  # This performs soft delete
        messages.success(request, f'Activity "{activity.name}" has been deleted successfully.')
        return redirect('weather_scheduler:activity_list')

@login_required
def activity_detail(request, pk):
    """View activity details"""
    activity = get_object_or_404(Activity, pk=pk, created_by=request.user, is_active=True)
    
    context = {
        'activity': activity,
        'page_title': activity.name
    }
    return render(request, 'weather_scheduler/activity_detail.html', context)