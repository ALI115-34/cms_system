"""Module for admin.py in the clubs package."""
from django.contrib import admin
from .models import Club, Membership

@admin.register(Club)
class ClubAdmin(admin.ModelAdmin):
    """ClubAdmin class."""
    list_display = ('name', 'category', 'leader', 'is_active', 'member_count')
    list_filter = ('category', 'is_active')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    """ClubAdmin class."""

@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    """MembershipAdmin class."""
    list_display = ('student', 'club', 'status', 'role', 'joined_at')
    list_filter = ('status', 'role', 'club')
    search_fields = ('student__username', 'student__email', 'club__name')
    """MembershipAdmin class."""
