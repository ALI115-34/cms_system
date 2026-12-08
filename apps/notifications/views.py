"""Module for views.py in the notifications package."""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Notification, Announcement, NOTIF_TYPE
from apps.clubs.models import Club, Membership
from .utils import create_notification

@login_required
def notification_list(request):
    notif_type = request.GET.get('type', '')
    notifications = request.user.notifications.all()
    
    if notif_type:
        notifications = notifications.filter(notification_type=notif_type)
        
    context = {
        'notifications': notifications,
        'notif_types': NOTIF_TYPE,
        'current_type': notif_type
    }
    return render(request, 'notifications/notifications.html', context)
    """Notification list."""

@login_required
def notification_count(request):
    count = request.user.notifications.filter(is_read=False).count()
    return JsonResponse({'unread_count': count})
    """Notification count."""

@login_required
def mark_all_read(request):
    if request.method == 'POST':
        request.user.notifications.filter(is_read=False).update(is_read=True)
        messages.success(request, 'All notifications marked as read.')
    return redirect('notification_list')
    """Mark all read."""

@login_required
def mark_notification_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, recipient=request.user)
    notification.is_read = True
    notification.save()
    return redirect('notification_list')
    """Mark notification read."""

@login_required
def delete_notification(request, pk): 
    notification = get_object_or_404(Notification, pk=pk, recipient=request.user) 
    if request.method == 'POST': 
        notification.delete() 
        messages.success(request, 'Notification deleted.') 
    return redirect('/notifications/') 
    """Delete notification."""

@login_required 
def delete_all_notifications(request): 
    if request.method == 'POST': 
        request.user.notifications.all().delete() 
        messages.success(request, 'All notifications cleared.') 
    return redirect('/notifications/') 
    """Delete all notifications."""

@login_required
def contact_admin(request): 
    if request.user.is_staff: 
        messages.info(request, 'You are an administrator.') 
        return redirect('/admin-panel/') 

    if request.method == 'POST': 
        subject = request.POST.get('subject', 'Student Query') 
        message_text = request.POST.get('message', '') 
        if message_text.strip(): 
            from django.contrib.auth.models import User 
            from apps.notifications.utils import create_notification 
            try: 
                profile = request.user.profile 
                sender_name = profile.full_name 
            except: 
                sender_name = request.user.email 
            for admin in User.objects.filter(is_staff=True): 
                create_notification( 
                    admin, 
                    f'Student Message: {subject}', 
                    f'From: {sender_name} ({request.user.email})\n\n{message_text}', 
                    'system' 
                ) 
            messages.success(request, 'Your message has been sent to the admin.') 
        else: 
            messages.error(request, 'Message cannot be empty.') 
        return redirect('/notifications/contact/') 
    return render(request, 'notifications/contact_admin.html') 
    """Contact admin."""

@login_required
def notification_detail(request, pk):
    notification = get_object_or_404(Notification, pk=pk, recipient=request.user)
    notification.is_read = True
    notification.save()
    return render(request, 'notifications/notification_detail.html', {'notification': notification})
    """Notification detail."""

@login_required
def create_announcement(request):
    try:
        is_leader = request.user.profile.is_club_leader
    except:
        is_leader = False
    if not is_leader and not request.user.is_staff:
        messages.error(request, 'Permission denied.')
        return redirect('/dashboard/')
        
    club = None
    if request.user.is_staff:
        clubs = Club.objects.filter(is_active=True)
    else:
        club = get_object_or_404(Club, leader=request.user)
        clubs = [club]

    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        target_club_id = request.POST.get('club')
        
        if target_club_id:
            target_club = get_object_or_404(Club, id=target_club_id)
        else:
            target_club = None

        announcement = Announcement.objects.create(
            club=target_club,
            title=title,
            content=content,
            created_by=request.user
        )
        
        from apps.notifications.utils import notify_announcement
        notify_announcement(announcement)
        
        messages.success(request, 'Announcement created and members notified.')
        return redirect('dashboard')

    return render(request, 'notifications/create_announcement.html', {'clubs': clubs, 'club': club})
    """Create announcement."""
