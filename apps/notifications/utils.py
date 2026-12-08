"""Module for utils.py in the notifications package."""
from apps.notifications.models import Notification

def create_notification(user, title, message, notif_type='system'): 
    # Never send event/announcement/approval notifications to staff 
    if user.is_staff and notif_type in ['event', 'announcement', 'approval']: 
        return 
    Notification.objects.create( 
        recipient=user, 
        title=title, 
        message=message, 
        notification_type=notif_type 
    ) 
    """Create notification."""

def notify_event_created(event): 
    from django.contrib.auth.models import User 
    from apps.clubs.models import Membership 

    title = f'New Event: {event.title}' 
    message = ( 
        f'"{event.title}" is happening on ' 
        f'{event.event_date.strftime("%b %d, %Y at %I:%M %p")} ' 
        f'at {event.location}. ' 
        f'Organized by {event.club.name}. Register now!' 
    ) 

    if event.is_public: 
        # Public event: notify all active non-staff students 
        recipients = User.objects.filter(is_active=True, is_staff=False) 
    else: 
        # Club event: notify only approved members of this club 
        approved_memberships = Membership.objects.filter( 
            club=event.club, 
            status='approved' 
        ).select_related('student') 
        recipients = [m.student for m in approved_memberships] 

    for user in recipients: 
        create_notification(user, title, message, 'event')
    """Notify event created."""

def notify_announcement(announcement): 
    from apps.clubs.models import Membership 
    from django.contrib.auth.models import User

    title = f'Announcement: {announcement.title}' 
    message = announcement.content[:300] 

    if announcement.club: 
        # Club announcement: only notify approved members 
        approved = Membership.objects.filter( 
            club=announcement.club, 
            status='approved' 
        ).select_related('student') 
        for m in approved: 
            create_notification(m.student, title, message, 'announcement') 
    else: 
        # Global announcement (club=None): notify all non-staff students 
        for user in User.objects.filter(is_active=True, is_staff=False): 
            create_notification(user, title, message, 'announcement')
    """Notify announcement."""
