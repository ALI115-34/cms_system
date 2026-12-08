"""Module for models.py in the users package."""
from django.db import models
from django.contrib.auth.models import User

DEPARTMENT_CHOICES = [
    ('CS','Computer Science'),('BUS','Business'),
    ('ENG','Engineering'),('ARTS','Arts'),('SCI','Sciences'),('OTHER','Other'),
]

class UserProfile(models.Model):
    """User profile details for a student."""

    user            = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    full_name       = models.CharField(max_length=100)
    student_id      = models.CharField(max_length=20, unique=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    bio             = models.TextField(blank=True)
    department      = models.CharField(max_length=10, choices=DEPARTMENT_CHOICES)
    year_of_study   = models.IntegerField(choices=[(i,f'Year {i}') for i in range(1,5)])
    is_club_leader  = models.BooleanField(default=False)
    created_at      = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Return the user's full name."""
        return self.full_name
