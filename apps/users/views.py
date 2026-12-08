"""Module for views.py in the users package."""
from django.contrib.auth import login
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.db import transaction
from django.contrib.auth.decorators import login_required
from .models import UserProfile, DEPARTMENT_CHOICES

def get_or_create_profile(user):
    profile, created = UserProfile.objects.get_or_create(
        user=user,
        defaults={
            'full_name': user.get_full_name() or user.email.split('@')[0],
            'student_id': f'ADMIN-{user.pk}',
            'department': 'CS',
            'year_of_study': 1,
        }
    )
    return profile
    """Get or create profile."""

from .forms import RegisterForm
from apps.clubs.models import Membership
from apps.events.models import EventRegistration
from apps.notifications.models import Announcement

def register_view(request):
    if request.user.is_authenticated:
        return redirect('/dashboard/')
        
    if request.method == 'POST':
        form = RegisterForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                with transaction.atomic():
                    email = form.cleaned_data['email']
                    # Use email as username for allauth compatibility
                    user = User.objects.create_user(
                        username=email,
                        email=email,
                        password=form.cleaned_data['password']
                    )
                    
                    UserProfile.objects.update_or_create(
                        user=user,
                        defaults={
                            'full_name': form.cleaned_data['full_name'],
                            'student_id': form.cleaned_data['student_id'],
                            'department': form.cleaned_data['department'],
                            'year_of_study': form.cleaned_data['year_of_study'],
                            'profile_picture': form.cleaned_data.get('profile_picture'),
                        }
                    )
                    login(request, user, backend='django.contrib.auth.backends.ModelBackend')
                    messages.success(request, 'Welcome! Your account was created.')
                    return redirect('/dashboard/')
            except Exception as e:
                messages.error(request, f'An error occurred: {e}')
    else:
        form = RegisterForm()
    
    return render(request, 'users/register.html', {'form': form})
    """Register view."""

from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.get_or_create(
            user=instance,
            defaults={
                'full_name': instance.get_full_name() or (instance.email.split('@')[0] if instance.email else f'User{instance.pk}'),
                'student_id': f'USER-{instance.pk}',
                'department': 'CS',
                'year_of_study': 1,
            }
        )
    """Create user profile."""

@login_required
def profile_view(request):
    profile, created = UserProfile.objects.get_or_create(
        user=request.user,
        defaults={
            'full_name': request.user.get_full_name() or request.user.email.split('@')[0],
            'student_id': f'USER-{request.user.pk}',
            'department': 'CS',
            'year_of_study': 1,
        }
    )
    if request.method == 'POST':
        profile.full_name = request.POST.get('full_name')
        profile.bio = request.POST.get('bio')
        profile.department = request.POST.get('department')
        profile.year_of_study = request.POST.get('year_of_study')
        
        if 'profile_picture' in request.FILES:
            profile.profile_picture = request.FILES['profile_picture']
            
        profile.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('profile_view')
        
    # Activity Tabs Data
    my_memberships = Membership.objects.filter(student=request.user).select_related('club')
    my_events = EventRegistration.objects.filter(student=request.user).select_related('event', 'event__club')
    
    # Announcements from joined clubs
    joined_club_ids = my_memberships.filter(status='approved').values_list('club_id', flat=True)
    announcements = Announcement.objects.filter(club_id__in=joined_club_ids).select_related('club', 'posted_by__profile')
    
    context = {
        'profile': profile,
        'my_memberships': my_memberships,
        'my_events': my_events,
        'announcements': announcements,
        'departments': DEPARTMENT_CHOICES,
        'years': range(1, 5),
    }
    return render(request, 'users/profile.html', context)
    """Profile view."""
