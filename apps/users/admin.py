"""Module for admin.py in the users package."""
from django.contrib import admin
from .models import UserProfile

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'user', 'student_id', 'department', 'year_of_study', 'is_club_leader')
    list_filter = ('department', 'year_of_study', 'is_club_leader')
    search_fields = ('full_name', 'student_id', 'user__email', 'user__username')
    """UserProfileAdmin class."""
