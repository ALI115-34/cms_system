"""Module for models.py in the notifications package."""
from django.db import models
from django.contrib.auth.models import User
from apps.clubs.models import Club

NOTIF_TYPE = [('event','Event'),('announcement','Announcement'),
              ('approval','Approval'),('system','System')]

class Notification(models.Model):
    """Notification sent to a user."""

    recipient         = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title             = models.CharField(max_length=200)
    message           = models.TextField()
    notification_type = models.CharField(max_length=20, choices=NOTIF_TYPE, default='system')
    is_read           = models.BooleanField(default=False)
    created_at        = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        """Return a display string for the notification."""
        return f'{self.recipient} - {self.title}'


class Announcement(models.Model):
    """Announcement posted by a club or system."""

    club       = models.ForeignKey(Club, on_delete=models.CASCADE, null=True, blank=True, related_name='announcements')
    title      = models.CharField(max_length=200)
    content    = models.TextField()
    posted_by  = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    is_pinned  = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_pinned', '-created_at']

    def __str__(self):
        """Return the announcement title."""
        return self.title
