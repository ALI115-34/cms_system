"""Module for views.py in the dashboard package."""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from apps.clubs.models import Club, Membership
from apps.events.models import Event, EventRegistration

def dashboard_view(request):
    if not request.user.is_authenticated:
        # Get real data for home page
        total_clubs = Club.objects.filter(is_active=True).count()
        total_students = User.objects.count()
        total_events = Event.objects.count()
        
        featured_clubs = Club.objects.filter(is_active=True).order_by('-created_at')[:3]
        
        now = timezone.now()
        upcoming_events = Event.objects.filter(event_date__gte=now).order_by('event_date')[:3]
        
        context = {
            'total_clubs': total_clubs,
            'total_students': total_students,
            'total_events': total_events,
            'featured_clubs': featured_clubs,
            'upcoming_events': upcoming_events,
        }
        return render(request, 'home.html', context)
    
    if request.user.is_staff:
        return redirect('admin_dashboard')
        
    try:
        profile = request.user.profile
    except:
        from apps.users.views import get_or_create_profile
        profile = get_or_create_profile(request.user)
        
    if profile.is_club_leader:
        return redirect('leader_dashboard')
        
    return redirect('student_dashboard')
    """Dashboard view."""

@login_required
def student_dashboard(request):
    if request.user.is_staff:
        return redirect('/admin-panel/')
        
    try:
        profile = request.user.profile
    except:
        from apps.users.views import get_or_create_profile
        profile = get_or_create_profile(request.user)
        
    from apps.clubs.models import Club, Membership
    from apps.events.models import Event, EventRegistration
    from django.utils import timezone
    
    # Clubs the student has joined (approved) 
    my_memberships = Membership.objects.filter( 
        student=request.user, status='approved' 
    ).select_related('club') 
    my_clubs = [m.club for m in my_memberships] 
    
    # Events from clubs the student belongs to + public events 
    club_events = Event.objects.filter( 
        club__in=my_clubs, 
        event_date__gt=timezone.now(), 
        is_open=True 
    ).order_by('event_date') 
    
    public_events = Event.objects.filter( 
        is_public=True, 
        event_date__gt=timezone.now(), 
        is_open=True 
    ).order_by('event_date') 
    
    # Combine and deduplicate 
    all_upcoming = (club_events | public_events).distinct()[:5] 
    
    # Events this student has registered for 
    registered_events = EventRegistration.objects.filter( 
        student=request.user, 
        event__event_date__gt=timezone.now() 
    ).select_related('event', 'event__club')[:3] 
    
    # Pending join requests 
    pending_requests = Membership.objects.filter( 
        student=request.user, status='pending' 
    ).select_related('club') 
    
    context = { 
        'profile': profile,
        'my_clubs': my_clubs, 
        'my_clubs_count': len(my_clubs), 
        'all_upcoming': all_upcoming, 
        'registered_events': registered_events, 
        'pending_requests': pending_requests, 
        'events_attended': EventRegistration.objects.filter(student=request.user, attended=True).count(), 
        'unread_notifications': request.user.notifications.filter(is_read=False).count(), 
    } 
    return render(request, 'dashboard/student_dashboard.html', context)
    """Student dashboard."""

@login_required
def leader_dashboard(request):
    try:
        profile = request.user.profile
    except:
        from apps.users.views import get_or_create_profile
        profile = get_or_create_profile(request.user)

    if not profile.is_club_leader and not request.user.is_staff:
        messages.error(request, 'You do not have leader access.')
        return redirect('/dashboard/')

    club = Club.objects.filter(leader=request.user).first()
    if not club:
        messages.warning(request, 'You are not assigned as leader of any club. Contact admin.')
        return redirect('/dashboard/')

    pending = Membership.objects.filter(club=club, status='pending').select_related('student', 'student__profile')
    approved_members = Membership.objects.filter(club=club, status='approved').select_related('student', 'student__profile')
    club_events = Event.objects.filter(club=club).order_by('-created_at')

    context = {
        'club': club,
        'pending_requests': pending,
        'approved_members': approved_members,
        'club_events': club_events,
        'members_count': approved_members.count(),
        'pending_count': pending.count(),
    }
    return render(request, 'dashboard/leader_dashboard.html', context)
    """Leader dashboard."""

@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        return redirect('dashboard')
        
    from apps.clubs.models import Membership
    from apps.notifications.models import Notification
    import datetime
    
    now = timezone.now()
    this_month = now.month
    this_year = now.year
    
    student_messages = request.user.notifications.filter( 
        notification_type='system' 
    ).order_by('-created_at')[:10] 

    context = {
        'total_users': User.objects.count(),
        'total_clubs': Club.objects.count(),
        'active_clubs_count': Club.objects.filter(is_active=True).count(),
        'total_events': Event.objects.count(),
        'events_this_month': Event.objects.filter(event_date__month=this_month, event_date__year=this_year).count(),
        'total_registrations': EventRegistration.objects.count(),
        'total_notifications_sent': Notification.objects.count(),
        'pending_requests': Membership.objects.filter(status='pending').count(),
        'recent_users': User.objects.order_by('-date_joined')[:5],
        'recent_clubs': Club.objects.order_by('-created_at')[:5],
        'pending_memberships_count': Membership.objects.filter(status='pending').count(), 
        'pending_memberships': Membership.objects.filter(status='pending').select_related('student','club','student__profile')[:10],
        'student_messages': student_messages,
    }
    return render(request, 'dashboard/admin_dashboard.html', context)
    """Admin dashboard."""

@login_required
def admin_users(request):
    if not request.user.is_staff:
        return redirect('dashboard')
        
    query = request.GET.get('q', '')
    users = User.objects.all().select_related('profile').order_by('-date_joined')
    
    if query:
        users = users.filter(
            Q(username__icontains=query) | 
            Q(email__icontains=query) | 
            Q(profile__full_name__icontains=query)
        )
        
    return render(request, 'dashboard/admin_users.html', {'users': users, 'query': query})
    """Admin users."""

@login_required
def promote_leader(request, pk):
    if not request.user.is_staff:
        return redirect('dashboard')
        
    user = get_object_or_404(User, pk=pk)
    user.profile.is_club_leader = True
    user.profile.save()
    messages.success(request, f'{user.profile.full_name} has been promoted to Club Leader.')
    return redirect('/admin-panel/users/')
    """Promote leader."""

@login_required
def deactivate_user(request, pk):
    if not request.user.is_staff:
        return redirect('/dashboard/')
    user = get_object_or_404(User, pk=pk)
    user.is_active = not user.is_active
    user.save()
    status = 'activated' if user.is_active else 'deactivated'
    messages.success(request, f'User {user.email} has been {status}.')
    return redirect('/admin-panel/users/')
    """Deactivate user."""

@login_required
def delete_user(request, pk):
    if not request.user.is_staff:
        return redirect('/dashboard/')
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        user.delete()
        messages.success(request, 'User deleted successfully.')
    return redirect('/admin-panel/users/')
    """Delete user."""

@login_required
def admin_notify_user(request, pk):
    if not request.user.is_staff:
        return redirect('/dashboard/')
    target_user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        from apps.notifications.utils import create_notification
        create_notification(
            target_user,
            request.POST.get('title', 'Message from Admin'),
            request.POST.get('message', ''),
            'system'
        )
        messages.success(request, f'Notification sent to {target_user.email}.')
        return redirect('/admin-panel/users/')
    return render(request, 'dashboard/notify_user.html', {'target_user': target_user})
    """Admin notify user."""

@login_required
def admin_edit_club(request, pk): 
    if not request.user.is_staff: 
        return redirect('/dashboard/') 
    from apps.clubs.models import Club 
    club = get_object_or_404(Club, pk=pk) 
    if request.method == 'POST': 
        club.name = request.POST.get('name', club.name).strip() 
        club.short_description = request.POST.get('short_description', club.short_description)[:300] 
        club.description = request.POST.get('description', club.description) 
        club.category = request.POST.get('category', club.category) 
        club.max_members = int(request.POST.get('max_members', club.max_members)) 
        club.is_active = request.POST.get('is_active') == 'on' 
        club.save() 
        messages.success(request, f'Club "{club.name}" updated successfully.') 
        return redirect('/admin-panel/clubs/') 
    return render(request, 'dashboard/admin_edit_club.html', { 
        'club': club, 
        'categories': ['Technical', 'Sports', 'Cultural', 'Social', 'Academic', 'Other'] 
    }) 
    """Admin edit club."""

@login_required 
def admin_edit_event(request, pk): 
    if not request.user.is_staff: 
        return redirect('/dashboard/') 
    from apps.events.models import Event 
    from django.utils.dateparse import parse_datetime 
    from django.utils import timezone 
    event = get_object_or_404(Event, pk=pk) 
    if request.method == 'POST': 
        event.title = request.POST.get('title', event.title).strip() 
        event.description = request.POST.get('description', event.description) 
        event.location = request.POST.get('location', event.location) 
        event.max_participants = int(request.POST.get('max_participants', event.max_participants)) 
        event.is_open = request.POST.get('is_open') == 'on' 
        event.is_public = request.POST.get('is_public') == 'on'
        date_str = request.POST.get('event_date', '') 
        if date_str: 
            parsed = parse_datetime(date_str) 
            if parsed: 
                event.event_date = timezone.make_aware(parsed) if timezone.is_naive(parsed) else parsed 
        event.save() 

        from apps.notifications.utils import notify_event_created 
        notify_event_created(event) 

        messages.success(request, f'Event "{event.title}" updated successfully.') 
        return redirect('/admin-panel/events/') 
    return render(request, 'dashboard/admin_edit_event.html', {'event': event}) 
    """Admin edit event."""

@login_required
def admin_approve_membership(request, pk):
    if not request.user.is_staff:
        return redirect('/dashboard/')
    from apps.clubs.models import Membership
    membership = get_object_or_404(Membership, pk=pk)
    membership.status = 'approved'
    membership.save()
    from apps.notifications.utils import create_notification
    create_notification(
        membership.student, 
        'Membership Approved', 
        f'Your request to join {membership.club.name} has been approved! Welcome to the club.', 
        'approval'
    )
    messages.success(request, f'{membership.student.profile.full_name} approved for {membership.club.name}.')
    return redirect('/admin-panel/clubs/')
    """Admin approve membership."""

@login_required
def admin_reject_membership(request, pk):
    if not request.user.is_staff:
        return redirect('/dashboard/')
    from apps.clubs.models import Membership
    membership = get_object_or_404(Membership, pk=pk)
    membership.status = 'rejected'
    membership.save()
    from apps.notifications.utils import create_notification
    create_notification(
        membership.student, 
        'Membership Update', 
        f'Your request to join {membership.club.name} was not approved this time.', 
        'approval'
    )
    messages.info(request, 'Membership request rejected.')
    return redirect('/admin-panel/clubs/')
    """Admin reject membership."""

@login_required
def admin_create_club(request):
    if not request.user.is_staff:
        return redirect('/dashboard/')
    if request.method == 'POST':
        try:
            from apps.clubs.models import Club
            name = request.POST.get('name', '').strip()
            if not name:
                messages.error(request, 'Club name is required.')
                return redirect('/admin-panel/clubs/create/')
            if Club.objects.filter(name=name).exists():
                messages.error(request, f'A club named "{name}" already exists.')
                return redirect('/admin-panel/clubs/create/')
            Club.objects.create(
                name=name,
                description=request.POST.get('description', ''),
                short_description=request.POST.get('short_description', '')[:300],
                category=request.POST.get('category', 'Other'),
                leader=request.user,
                max_members=int(request.POST.get('max_members', 50)),
                is_active=True,
            )
            messages.success(request, f'Club "{name}" created successfully!')
        except Exception as e:
            messages.error(request, f'Error creating club: {str(e)}')
        return redirect('/admin-panel/clubs/')
    return render(request, 'dashboard/admin_club_form.html', {
        'categories': ['Technical', 'Sports', 'Cultural', 'Social', 'Academic', 'Other']
    })
    """Admin create club."""

@login_required
def admin_create_event(request):
    if not request.user.is_staff:
        return redirect('/dashboard/')
    clubs = Club.objects.filter(is_active=True)
    if request.method == 'POST':
        from apps.events.models import Event
        from django.utils.dateparse import parse_datetime
        from django.utils import timezone
        
        event_date_str = request.POST.get('event_date', '')
        try:
            event_date = parse_datetime(event_date_str)
            if event_date is None:
                raise ValueError('Invalid date')
            if timezone.is_naive(event_date):
                event_date = timezone.make_aware(event_date)
        except (ValueError, TypeError):
            messages.error(request, 'Invalid event date format. Please use the date picker.')
            return redirect('/admin-panel/events/create/')

        club = get_object_or_404(Club, pk=request.POST.get('club'))
        event = Event.objects.create(
            title=request.POST.get('title'),
            club=club,
            description=request.POST.get('description'),
            event_date=event_date,
            location=request.POST.get('location'),
            max_participants=int(request.POST.get('max_participants', 100)),
            is_open=True,
            is_public=request.POST.get('is_public') == 'on',
            created_by=request.user,
        )
        
        from apps.notifications.utils import notify_event_created 
        notify_event_created(event) 
            
        messages.success(request, 'Event created successfully.')
        return redirect('/admin-panel/events/')
    return render(request, 'dashboard/admin_event_form.html', {'clubs': clubs})
    """Admin create event."""

@login_required
def admin_delete_club(request, pk):
    if not request.user.is_staff:
        return redirect('/dashboard/')
    club = get_object_or_404(Club, pk=pk)
    if request.method == 'POST':
        club.delete()
        messages.success(request, 'Club deleted.')
    return redirect('/admin-panel/clubs/')
    """Admin delete club."""

@login_required
def admin_delete_event(request, pk):
    if not request.user.is_staff:
        return redirect('/dashboard/')
    event = get_object_or_404(Event, pk=pk)
    if request.method == 'POST':
        event.delete()
        messages.success(request, 'Event deleted.')
    return redirect('/admin-panel/events/')
    """Admin delete event."""

@login_required
def admin_toggle_club(request, pk):
    if not request.user.is_staff:
        return redirect('/dashboard/')
    club = get_object_or_404(Club, pk=pk)
    club.is_active = not club.is_active
    club.save()
    messages.success(request, f'Club {"activated" if club.is_active else "deactivated"}.')
    return redirect('/admin-panel/clubs/')
    """Admin toggle club."""

@login_required
def admin_toggle_event(request, pk):
    if not request.user.is_staff:
        return redirect('/dashboard/')
    from apps.events.models import Event
    event = get_object_or_404(Event, pk=pk)
    event.is_open = not event.is_open
    event.save()
    status = 'opened' if event.is_open else 'closed'
    messages.success(request, f'Event "{event.title}" registration {status}.')
    return redirect('/admin-panel/events/')
    """Admin toggle event."""

@login_required
def admin_mark_attended(request, event_pk, registration_pk):
    if not request.user.is_staff:
        return redirect('/dashboard/')
    from apps.events.models import EventRegistration
    reg = get_object_or_404(EventRegistration, pk=registration_pk)
    reg.attended = not reg.attended
    reg.save()
    messages.success(request, 'Attendance updated.')
    return redirect('/admin-panel/events/')
    """Admin mark attended."""

@login_required
def admin_send_event_notification(request, pk):
    if not request.user.is_staff:
        return redirect('/dashboard/')
    from apps.events.models import Event
    from django.contrib.auth.models import User
    from apps.notifications.utils import create_notification
    event = get_object_or_404(Event, pk=pk)
    count = 0
    for user in User.objects.filter(is_active=True):
        create_notification(
            user, 
            f'Reminder: {event.title}', 
            f'Don\'t forget! "{event.title}" is happening on {event.event_date.strftime("%b %d, %Y")} at {event.location}. Register now at UniHive.', 
            'event'
        )
        count += 1
    messages.success(request, f'Event reminder sent to {count} users.')
    return redirect('/admin-panel/events/')
    """Admin send event notification."""

@login_required
def admin_events_view(request):
    if not request.user.is_staff:
        return redirect('/dashboard/')
    from apps.events.models import Event, EventRegistration
    events = Event.objects.all().select_related('club').order_by('-created_at')
    # Attach registration list to each event 
    for event in events:
        event.registration_list = EventRegistration.objects.filter(event=event).select_related('student', 'student__profile')
    return render(request, 'dashboard/admin_events.html', {'events': events})
    """Admin events view."""

@login_required
def send_global_notification(request):
    if not request.user.is_staff:
        return redirect('/dashboard/')
    if request.method == 'POST':
        title = request.POST.get('title')
        message = request.POST.get('message')
        from django.contrib.auth.models import User
        from apps.notifications.utils import create_notification
        for user in User.objects.filter(is_active=True):
            create_notification(user, title, message, 'system')
        messages.success(request, f'Notification sent to all users.')
        return redirect('/admin-panel/')
    return render(request, 'dashboard/send_notification.html')
    """Send global notification."""

@login_required
def admin_clubs(request):
    if not request.user.is_staff:
        return redirect('/dashboard/')
    from apps.clubs.models import Club, Membership
    clubs = Club.objects.all().order_by('-created_at')
    pending_memberships = Membership.objects.filter(status='pending').select_related('student', 'club', 'student__profile')
    return render(request, 'dashboard/admin_clubs.html', {
        'clubs': clubs,
        'pending_memberships': pending_memberships,
    })
    """Admin clubs."""

# Error views
def custom_404(request, exception):
    return render(request, 'errors/404.html', status=404)
    """Custom 404."""

def custom_500(request):
    return render(request, 'errors/500.html', status=500)
    """Custom 500."""
