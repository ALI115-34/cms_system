"""Module for models.py in the clubs package."""
from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
import uuid

CATEGORY_CHOICES = [
    ('Technical','Technical'),('Sports','Sports'),('Cultural','Cultural'),
    ('Social','Social'),('Academic','Academic'),('Other','Other'),
]

class Club(models.Model):
    """Club class."""

    name              = models.CharField(max_length=200, unique=True)
    slug              = models.SlugField(unique=True, blank=True)
    description       = models.TextField()
    short_description = models.CharField(max_length=300)
    logo              = models.ImageField(upload_to='clubs/logos/', blank=True, null=True)
    banner_image      = models.ImageField(upload_to='clubs/banners/', blank=True, null=True)
    category          = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    leader            = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='led_clubs')
    is_active         = models.BooleanField(default=True)
    max_members       = models.IntegerField(default=50)
    created_at        = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        """Save the club and generate a unique slug if missing."""
        if not self.slug:
            base = slugify(self.name)
            self.slug = base if not Club.objects.filter(slug=base).exists() else f'{base}-{uuid.uuid4().hex[:6]}'
        super().save(*args, **kwargs)

    def member_count(self):
        """Return approved member count."""
        return self.memberships.filter(status='approved').count()

    def __str__(self):
        """Return club name."""
        return self.name


class Membership(models.Model):
    """Membership class."""

    STATUS = [('pending','Pending'),('approved','Approved'),('rejected','Rejected')]
    ROLE   = [('member','Member'),('leader','Leader')]
    student   = models.ForeignKey(User, on_delete=models.CASCADE, related_name='memberships')
    club      = models.ForeignKey(Club, on_delete=models.CASCADE, related_name='memberships')
    status    = models.CharField(max_length=10, choices=STATUS, default='pending')
    role      = models.CharField(max_length=10, choices=ROLE, default='member')
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'club')

    def __str__(self):
        """Return membership display string."""
        return f'{self.student} - {self.club} ({self.status})'
