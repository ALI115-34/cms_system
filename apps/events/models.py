"""Module for models.py in the events package."""
from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
from apps.clubs.models import Club
import uuid

class Event(models.Model):
    """Event model representing a club event."""

    title            = models.CharField(max_length=200)
    slug             = models.SlugField(unique=True, blank=True)
    club             = models.ForeignKey(Club, on_delete=models.CASCADE, related_name='events')
    description      = models.TextField()
    event_date       = models.DateTimeField()
    location         = models.CharField(max_length=200)
    poster           = models.ImageField(upload_to='events/', blank=True, null=True)
    max_participants = models.IntegerField(default=100)
    is_open          = models.BooleanField(default=True)
    is_public        = models.BooleanField(default=False, help_text='If true, all students are notified. If false, only club members are notified.')
    created_by       = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at       = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        """Save the event and generate a unique slug if needed."""
        if not self.slug:
            base = slugify(self.title)
            self.slug = base if not Event.objects.filter(slug=base).exists() else f'{base}-{uuid.uuid4().hex[:6]}'
        super().save(*args, **kwargs)

    def registered_count(self):
        """Return the number of registered participants."""
        return self.registrations.count()

    def spots_left(self):
        """Return how many remaining participant spots are available."""
        return self.max_participants - self.registered_count()

    def is_full(self):
        """Return whether the event has reached capacity."""
        return self.registered_count() >= self.max_participants

    def __str__(self):
        """Return a string representation of the event."""
        return self.title


class EventRegistration(models.Model):
    """Registration for a user attending an event."""

    student       = models.ForeignKey(User, on_delete=models.CASCADE)
    event         = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='registrations')
    registered_at = models.DateTimeField(auto_now_add=True)
    attended      = models.BooleanField(default=False)

    class Meta:
        unique_together = ('student', 'event')

    def __str__(self):
        """Return a string representation of the registration."""
        return f'{self.student} - {self.event}'
