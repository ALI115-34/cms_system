"""Module for views.py in the events package."""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Event, EventRegistration
from .forms import EventForm
from apps.clubs.models import Club
from apps.notifications.utils import create_notification
import calendar
from datetime import date

# Helper decorator for club leader check
def club_leader_required(view_func):
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if not hasattr(request.user, 'profile') or not request.user.profile.is_club_leader:
            messages.error(request, 'Access denied. You must be a club leader.')
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
        """Wrapped view."""
    return _wrapped_view
    """Club leader required."""

@login_required 
def event_register(request, slug): 
    event = get_object_or_404(Event, slug=slug) 

    # Check access: public events are open to all, club events require membership 
    if not event.is_public: 
        from apps.clubs.models import Membership 
        is_member = Membership.objects.filter( 
            student=request.user, 
            club=event.club, 
            status='approved' 
        ).exists() 
        if not is_member and not request.user.is_staff: 
            messages.error(request, f'You must be an approved member of {event.club.name} to register for this event.') 
            return redirect('event_detail', slug=slug) 

    # Check if event is open
    if not event.is_open:
        messages.error(request, "This event is closed for registration.")
        return redirect('event_detail', slug=slug)
        
    # Check if student is already registered
    if EventRegistration.objects.filter(student=request.user, event=event).exists():
        messages.warning(request, "You are already registered for this event.")
        return redirect('event_detail', slug=slug)
        
    # Check if event is full
    if event.is_full():
        messages.error(request, "This event is already full.")
        return redirect('event_detail', slug=slug)
        
    # Create registration
    EventRegistration.objects.create(student=request.user, event=event)
    messages.success(request, f"Successfully registered for {event.title}!")
    return redirect('event_detail', slug=slug)
    """Event register."""

def event_list(request): 
    now = timezone.now() 
    if request.user.is_authenticated and not request.user.is_staff: 
        from apps.clubs.models import Membership 
        my_clubs = Membership.objects.filter( 
            student=request.user, status='approved' 
        ).values_list('club', flat=True) 
        # Show public events + events from clubs they belong to 
        from django.db.models import Q 
        events = Event.objects.filter( 
            Q(is_public=True) | Q(club__in=my_clubs) 
        ).filter(is_open=True).order_by('event_date') 
    else: 
        # Guests and admin see all public events only 
        events = Event.objects.filter(is_public=True, is_open=True).order_by('event_date') 

    upcoming = events.filter(event_date__gt=now) 
    past = events.filter(event_date__lte=now) 
    
    context = {
        'upcoming_events': upcoming,
        'past_events': past,
    }
    return render(request, 'events/event_list.html', context)
    """Event list."""

def event_detail(request, slug):
    event = get_object_or_404(Event, slug=slug)
    
    is_registered = False
    is_member = False
    if request.user.is_authenticated:
        is_registered = EventRegistration.objects.filter(student=request.user, event=event).exists()
        
        if not request.user.is_staff:
            from apps.clubs.models import Membership
            is_member = Membership.objects.filter(
                student=request.user, club=event.club, status='approved'
            ).exists()
        else:
            is_member = True # Staff has access to everything

    # Calculate registration percentage
    registration_percent = 0
    if event.max_participants > 0:
        registration_percent = (event.registered_count() / event.max_participants) * 100

    context = {
        'event': event,
        'is_registered': is_registered,
        'is_member': is_member,
        'registration_percent': registration_percent,
    }
    return render(request, 'events/event_detail.html', context)
    """Event detail."""

@club_leader_required
def create_event(request):
    club = get_object_or_404(Club, leader=request.user)
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            event = form.save(commit=False)
            event.club = club
            event.created_by = request.user
            event.is_public = False # Leaders cannot create public events
            event.save()
            
            from apps.notifications.utils import notify_event_created 
            notify_event_created(event) 
                
            messages.success(request, f'Event "{event.title}" created successfully!')
            return redirect('leader_dashboard')
    else:
        form = EventForm()
    
    return render(request, 'dashboard/event_form.html', {
        'form': form,
        'title': 'Create New Event'
    })
    """Create event."""

@club_leader_required
def edit_event(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if event.club.leader != request.user:
        messages.error(request, "You are not the leader of this club.")
        return redirect('dashboard')
        
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, f'Event "{event.title}" updated successfully!')
            return redirect('leader_dashboard')
    else:
        form = EventForm(instance=event)
    
    return render(request, 'dashboard/event_form.html', {
        'form': form,
        'title': f'Edit Event: {event.title}',
        'event': event
    })
    """Edit event."""

@club_leader_required
def event_attendance(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if event.club.leader != request.user:
        messages.error(request, "You are not the leader of this club.")
        return redirect('dashboard')
        
    registrations = event.registrations.all().select_related('student__profile')
    
    if request.method == 'POST':
        attended_ids = request.POST.getlist('attended')
        # Reset all attendance for this event first
        registrations.update(attended=False)
        # Mark selected ones as attended
        registrations.filter(id__in=attended_ids).update(attended=True)
        messages.success(request, 'Attendance updated successfully!')
        return redirect('leader_dashboard')
        
    return render(request, 'dashboard/attendance.html', {
        'event': event,
        'registrations': registrations
    })
    """Event attendance."""
